#![no_std]
#![no_main]

//! STM32U585CIU6 / STM32U575CIU6 O2 + CO2 + 915 MHz LoRa Expansion Card firmware.
//!
//! - Crystal-less USB OTG FS CDC-ACM (HSI48 + CRS) on PA11/PA12
//! - STCC4 CO2 + SHT40 Temp/RH on I2C1 (PB6/PB7)
//! - ES1-O2-25-01 via TLV2333 on 14-bit ADC1 (PA3)
//! - Semtech SX1262 915 MHz +22 dBm LoRa on SPI1 (PA4..PA7) + PB0 (BUSY), PB1 (DIO1), PB2 (NRESET)
//! - Side-view RGB LED D2 (common anode on 5 V VBUS, open-drain on 5 V-tolerant PB3/PB4/PB5)
//! - 2 MB Flash ring log (top 64 KB) + 2-page O2 calibration store + clean `(dfu)` ROM entry

use core::cell::UnsafeCell;
use core::fmt::{self, Write};
use core::mem::MaybeUninit;

use panic_halt as _;

use embassy_executor::Spawner;
use embassy_futures::select::{select, Either};
use embassy_stm32::adc::{Adc, Resolution, SampleTime};
use embassy_stm32::flash::Flash;
use embassy_stm32::gpio::{Input, Level, Output, OutputOpenDrain, Pull, Speed};
use embassy_stm32::i2c::{Config as I2cConfig, I2c};
use embassy_stm32::rcc::Hsi48Config;
use embassy_stm32::spi::{Config as SpiConfig, Spi};
use embassy_stm32::time::Hertz;
use embassy_stm32::usb::{self, Driver};
use embassy_stm32::{bind_interrupts, peripherals};
use embassy_sync::blocking_mutex::raw::CriticalSectionRawMutex;
use embassy_sync::channel::Channel as Queue;
use embassy_time::{Duration, Instant, Timer};
use embassy_usb::class::cdc_acm::{CdcAcmClass, Receiver, Sender, State as CdcState};
use embassy_usb::{Builder, UsbDevice};
use embedded_hal::i2c::I2c as _;

use airlog_lora::{
    calibrated, co2, decode, led_colour, next_sequence, oxygen, record, sequence, stored_gain,
    sx1262_rf_freq, temperature, Alarm, CalError, Calibration, Command, LineReader, Reading, Reply,
    Rgb, Ring, TelemetryPacket, CAL, FLAG_ALARM_HIGH, FLAG_CO2_VALID, FLAG_O2_VALID, GAIN_ONE,
    LINE_MAX, LOG, LORA_FREQ_DEFAULT_HZ, PAGE,
};

const STCC4: u8 = 0x64;
const START_CONTINUOUS: [u8; 2] = [0x21, 0x8b];
const READ_MEASUREMENT: [u8; 2] = [0xec, 0x05];
const LOG_INTERVAL_MS: u64 = 60_000;
const LORA_TX_INTERVAL_MS: u64 = 60_000;
const ADC_AVG_SAMPLES: u32 = 16;
const I2C_RETRY_LIMIT: u8 = 5;
const O2_WARM_UP: Duration = Duration::from_secs(15 * 60);

/// STM32U575/U585 system memory (ROM USB DFU bootloader) base address (AN2606).
const SYSTEM_MEMORY: u32 = 0x0BF9_0000;
const DFU_MAGIC: [u32; 2] = [0x4446_5535, !0x4446_5535];

#[link_section = ".uninit.DFU_FLAG"]
static mut DFU_FLAG: MaybeUninit<[u32; 2]> = MaybeUninit::uninit();

/// Enter the STM32U575/U585 ROM USB DFU bootloader cleanly on reset before
/// any peripheral is initialized. Leaves global interrupts ENABLED (PRIMASK=0)
/// because the STM32 USB DFU ROM bootloader relies on USB interrupts.
fn maybe_bootload_dfu() {
    unsafe {
        let ptr = core::ptr::addr_of_mut!(DFU_FLAG) as *mut [u32; 2];
        if core::ptr::read_volatile(ptr) == DFU_MAGIC {
            core::ptr::write_volatile(ptr, [0, 0]);
            // Wait ~100 ms at reset MSIS 4 MHz so host sees a clean USB disconnect.
            cortex_m::asm::delay(400_000);
            // Set VTOR to system memory so ROM bootloader vectors are active.
            let scb = &*cortex_m::peripheral::SCB::PTR;
            scb.vtor.write(SYSTEM_MEMORY);
            cortex_m::asm::dsb();
            cortex_m::asm::isb();
            // Ensure PRIMASK = 0 (interrupts enabled) for ROM USB DFU IRQ handling.
            cortex_m::interrupt::enable();
            cortex_m::asm::bootload(SYSTEM_MEMORY as *const u32);
        }
    }
}

fn enter_dfu() -> ! {
    cortex_m::interrupt::disable();
    unsafe {
        let ptr = core::ptr::addr_of_mut!(DFU_FLAG) as *mut [u32; 2];
        core::ptr::write_volatile(ptr, DFU_MAGIC);
    }
    cortex_m::asm::dsb();
    cortex_m::peripheral::SCB::sys_reset();
}

static COMMANDS: Queue<CriticalSectionRawMutex, Command, 4> = Queue::new();

struct Cell<T> {
    inner: UnsafeCell<T>,
}
unsafe impl<T> Sync for Cell<T> {}
impl<T> Cell<T> {
    const fn new(value: T) -> Self {
        Self {
            inner: UnsafeCell::new(value),
        }
    }
    fn take(&'static self) -> &'static mut T {
        unsafe { &mut *self.inner.get() }
    }
}

static EP_OUT_BUF: Cell<[u8; 256]> = Cell::new([0; 256]);
static CONFIG_DESCRIPTOR: Cell<[u8; 256]> = Cell::new([0; 256]);
static BOS_DESCRIPTOR: Cell<[u8; 256]> = Cell::new([0; 256]);
static MSOS_DESCRIPTOR: Cell<[u8; 256]> = Cell::new([0; 256]);
static CONTROL_BUFFER: Cell<[u8; 64]> = Cell::new([0; 64]);
static CDC_STATE: Cell<CdcState> = Cell::new(CdcState::new());

bind_interrupts!(struct Irqs {
    OTG_FS => usb::InterruptHandler<peripherals::USB_OTG_FS>;
});

#[embassy_executor::task]
async fn usb_task(mut usb: UsbDevice<'static, Driver<'static, peripherals::USB_OTG_FS>>) {
    usb.run().await;
}

#[embassy_executor::task]
async fn usb_rx_task(mut receiver: Receiver<'static, Driver<'static, peripherals::USB_OTG_FS>>) {
    let mut buf = [0u8; 64];
    loop {
        receiver.wait_connection().await;
        let mut reader = LineReader::default();
        while let Ok(size) = receiver.read_packet(&mut buf).await {
            for command in buf[..size].iter().filter_map(|&b| reader.push(b)) {
                let _ = COMMANDS.try_send(command);
            }
        }
    }
}

async fn send(sender: &mut Sender<'static, Driver<'static, peripherals::USB_OTG_FS>>, bytes: &[u8]) {
    let size = usize::from(sender.max_packet_size());
    let timeout = Duration::from_millis(20);
    for chunk in bytes.chunks(size) {
        match select(sender.write_packet(chunk), Timer::after(timeout)).await {
            Either::First(Ok(())) => {}
            _ => return,
        }
    }
    if bytes.len() % size == 0 {
        let _ = select(sender.write_packet(&[]), Timer::after(timeout)).await;
    }
}

struct Line {
    bytes: [u8; LINE_MAX],
    len: usize,
}
impl Line {
    fn new() -> Self {
        Self {
            bytes: [0; LINE_MAX],
            len: 0,
        }
    }
    fn clear(&mut self) {
        self.len = 0;
    }
    fn as_bytes(&self) -> &[u8] {
        &self.bytes[..self.len]
    }
}
impl Write for Line {
    fn write_str(&mut self, text: &str) -> fmt::Result {
        let bytes = text.as_bytes();
        if self.len + bytes.len() > self.bytes.len() {
            return Err(fmt::Error);
        }
        self.bytes[self.len..self.len + bytes.len()].copy_from_slice(bytes);
        self.len += bytes.len();
        Ok(())
    }
}

/// Minimal blocking Semtech SX1262 driver over SPI1 for 915 MHz +22 dBm LoRa TX.
struct Sx1262<'a> {
    spi: Spi<'a, embassy_stm32::mode::Blocking, embassy_stm32::spi::mode::Master>,
    nss: Output<'a>,
    busy: Input<'a>,
    nreset: Output<'a>,
}

impl<'a> Sx1262<'a> {
    async fn wait_busy(&self) {
        let deadline = Instant::now() + Duration::from_millis(50);
        while self.busy.is_high() && Instant::now() < deadline {
            Timer::after(Duration::from_micros(200)).await;
        }
    }

    async fn cmd(&mut self, bytes: &[u8]) {
        self.wait_busy().await;
        self.nss.set_low();
        let _ = self.spi.blocking_write(bytes);
        self.nss.set_high();
    }

    async fn init(&mut self, freq_hz: u32) {
        self.nreset.set_low();
        Timer::after(Duration::from_millis(5)).await;
        self.nreset.set_high();
        Timer::after(Duration::from_millis(10)).await;

        // SetStandby(STDBY_RC)
        self.cmd(&[0x80, 0x00]).await;
        // SetRegulatorMode(DC-DC buck with 15 uH L1)
        self.cmd(&[0x96, 0x01]).await;
        // SetDio3AsTcxoCtrl(1.8 V, 5 ms delay = 320 * 15.625 us)
        self.cmd(&[0x97, 0x02, 0x00, 0x01, 0x40]).await;
        // Calibrate all blocks after TCXO enable
        self.cmd(&[0x89, 0x7f]).await;
        // SetDio2AsRfSwitchCtrl(enable) -> drives PE4259 CTRL pin automatically
        self.cmd(&[0x9d, 0x01]).await;
        // SetPacketType(LoRa = 0x01)
        self.cmd(&[0x8a, 0x01]).await;
        // CalibrateImage(902-928 MHz = 0xE1, 0xE9)
        self.cmd(&[0x98, 0xe1, 0xe9]).await;
        self.set_frequency(freq_hz).await;
        // SetPaConfig(+22 dBm SX1262: paDutyCycle=0x04, hpMax=0x07, deviceSel=0x00, paLut=0x01)
        self.cmd(&[0x95, 0x04, 0x07, 0x00, 0x01]).await;
        // SetTxParams(+22 dBm, 200 us ramp)
        self.cmd(&[0x8e, 22, 0x04]).await;
        // SetModulationParams(SF11=0x0B, BW250=0x05, CR4/5=0x01, LDRO=0x01)
        self.cmd(&[0x8b, 0x0b, 0x05, 0x01, 0x01]).await;
        // SetPacketParams(preamble=8, explicit header=0, len=16, CRC on=1, standard IQ=0)
        self.cmd(&[0x8c, 0x00, 0x08, 0x00, 16, 0x01, 0x00]).await;
        // SetBufferBaseAddress(tx=0, rx=128)
        self.cmd(&[0x8f, 0x00, 0x80]).await;
        // SetDioIrqParams(TxDone on DIO1)
        self.cmd(&[0x08, 0x00, 0x01, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00])
            .await;
    }

    async fn set_frequency(&mut self, freq_hz: u32) {
        if let Some(reg) = sx1262_rf_freq(freq_hz) {
            let b = reg.to_be_bytes();
            self.cmd(&[0x86, b[0], b[1], b[2], b[3]]).await;
        }
    }

    async fn transmit(&mut self, payload: &[u8; 16]) {
        // ClearIrqStatus
        self.cmd(&[0x02, 0xff, 0xff]).await;
        // WriteBuffer(offset=0, payload)
        let mut buf = [0u8; 18];
        buf[0] = 0x0e;
        buf[1] = 0x00;
        buf[2..].copy_from_slice(payload);
        self.cmd(&buf).await;
        // SetTx(timeout = 2 s -> 128000 * 15.625 us = 0x01F400)
        self.cmd(&[0x83, 0x01, 0xf4, 0x00]).await;
    }
}

fn last_sequence(flash: &mut Flash<'_, embassy_stm32::flash::Blocking>, ring: Ring) -> Option<u32> {
    let mut last: Option<u32> = None;
    let mut buffer = [0u8; 16];
    for slot in 0..ring.slots {
        if flash.blocking_read(ring.offset(slot), &mut buffer).is_ok() {
            if let Some(seq) = sequence(&buffer) {
                if last.is_none_or(|prev| seq.wrapping_sub(prev) < (u32::MAX / 2)) {
                    last = Some(seq);
                }
            }
        }
    }
    last
}

fn write_record(
    flash: &mut Flash<'_, embassy_stm32::flash::Blocking>,
    ring: Ring,
    last: &mut Option<u32>,
    words: Option<[u16; 4]>,
    adc_value: u16,
) -> bool {
    let mut seq = next_sequence(*last);
    let mut existing = [0u8; 16];
    for _ in 0..ring.slots {
        let at = ring.offset(seq);
        if at % PAGE == 0 {
            if flash.blocking_erase(at, at + PAGE).is_err() {
                return false;
            }
            break;
        }
        if flash.blocking_read(at, &mut existing).is_ok() && existing.iter().all(|&b| b == 0xff) {
            break;
        }
        seq = seq.wrapping_add(1);
    }
    let written = flash
        .blocking_write(ring.offset(seq), &record(seq, words, adc_value))
        .is_ok();
    if written {
        *last = Some(seq);
    }
    written
}

#[embassy_executor::main]
async fn main(spawner: Spawner) {
    maybe_bootload_dfu();

    let mut chip_config = embassy_stm32::Config::default();
    chip_config.rcc.hsi48 = Some(Hsi48Config {
        sync_from_usb: true,
    });
    let p = embassy_stm32::init(chip_config);

    // Crystal-less USB OTG FS CDC-ACM on PA11/PA12
    let mut usb_cfg = usb::Config::default();
    usb_cfg.vbus_detection = false;
    let driver = Driver::new_fs(
        p.USB_OTG_FS,
        Irqs,
        p.PA12,
        p.PA11,
        EP_OUT_BUF.take(),
        usb_cfg,
    );
    let mut config = embassy_usb::Config::new(0x1209, 0x0002);
    config.manufacturer = Some("fwair");
    config.product = Some("O2/CO2/LoRa card");
    config.serial_number = Some("u585-0001");
    config.max_power = 200; // allow +22 dBm LoRa TX peaks (~150 mA total)
    config.max_packet_size_0 = 64;
    let mut builder = Builder::new(
        driver,
        config,
        CONFIG_DESCRIPTOR.take(),
        BOS_DESCRIPTOR.take(),
        MSOS_DESCRIPTOR.take(),
        CONTROL_BUFFER.take(),
    );
    let cdc = CdcAcmClass::new(&mut builder, CDC_STATE.take(), 64);
    let (mut sender, receiver) = cdc.split();
    spawner.spawn(usb_task(builder.build()).unwrap());
    spawner.spawn(usb_rx_task(receiver).unwrap());

    Timer::after(Duration::from_millis(50)).await;

    // STCC4 CO2 + SHT40 on I2C1 (PB6 SCL, PB7 SDA)
    let mut i2c_config = I2cConfig::default();
    i2c_config.frequency = Hertz(400_000);
    let mut i2c = I2c::new_blocking(p.I2C1, p.PB6, p.PB7, i2c_config);
    let mut started = i2c.write(STCC4, &START_CONTINUOUS).is_ok();
    let mut i2c_errors: u8 = 0;

    // 14-bit ADC1 on PA3 (O2_ADC)
    let mut adc_config = embassy_stm32::adc::AdcConfig::default();
    adc_config.resolution = Some(Resolution::BITS14);
    let mut adc = Adc::new_with_config(p.ADC1, adc_config);
    let mut o2_pin = p.PA3;

    // Semtech SX1262 915 MHz LoRa on SPI1 (PA5 SCK, PA6 MISO, PA7 MOSI, PA4 NSS)
    let mut spi_cfg = SpiConfig::default();
    spi_cfg.frequency = Hertz(4_000_000);
    let spi = Spi::new_blocking(p.SPI1, p.PA5, p.PA7, p.PA6, spi_cfg);
    let mut lora = Sx1262 {
        spi,
        nss: Output::new(p.PA4, Level::High, Speed::High),
        busy: Input::new(p.PB0, Pull::None),
        nreset: Output::new(p.PB2, Level::High, Speed::Low),
    };
    let _dio1 = Input::new(p.PB1, Pull::Down);
    let mut lora_freq_hz = LORA_FREQ_DEFAULT_HZ;
    let mut lora_tx_count: u32 = 0;
    lora.init(lora_freq_hz).await;

    // Side-view RGB LED D2, common anode on 5 V VBUS, open-drain on 5 V-tolerant PB3/PB4/PB5
    let mut red = OutputOpenDrain::new(p.PB5, Level::High, Speed::Low);
    let mut green = OutputOpenDrain::new(p.PB3, Level::High, Speed::Low);
    let mut blue = OutputOpenDrain::new(p.PB4, Level::High, Speed::Low);

    let mut flash = Flash::new_blocking(p.FLASH);
    let mut last_seq = last_sequence(&mut flash, LOG);
    let mut cal_seq = last_sequence(&mut flash, CAL);
    let mut gain = cal_seq
        .and_then(|seq| {
            let mut r = [0u8; 16];
            flash.blocking_read(CAL.offset(seq), &mut r).ok()?;
            stored_gain(&r)
        })
        .unwrap_or(GAIN_ONE);
    let mut calibration: Option<Calibration> = None;
    let mut line = Line::new();
    let mut alarm = Alarm::default();
    let mut level = Rgb::IDLE;
    let mut words: Option<[u16; 4]> = None;
    let mut adc_value: u16 = 0;

    let mut tick = embassy_time::Ticker::now_and_every(Duration::from_millis(1));
    let mut millis: u64 = 0;
    let mut step: u32 = 0;
    let mut next_read = Instant::now() + Duration::from_secs(1);
    let mut next_log = Instant::now() + Duration::from_millis(LOG_INTERVAL_MS);
    let mut next_tx = Instant::now() + Duration::from_millis(LORA_TX_INTERVAL_MS);

    loop {
        tick.next().await;
        millis += 1;
        step = (step + 1) % 100;

        red.set_level(if u32::from(level.r) * 100 / 255 > step {
            Level::Low
        } else {
            Level::High
        });
        green.set_level(if u32::from(level.g) * 100 / 255 > step {
            Level::Low
        } else {
            Level::High
        });
        blue.set_level(if u32::from(level.b) * 100 / 255 > step {
            Level::Low
        } else {
            Level::High
        });

        if Instant::now() >= next_read {
            next_read = Instant::now() + Duration::from_secs(1);
            if !started {
                started = i2c.write(STCC4, &START_CONTINUOUS).is_ok();
                Timer::after(Duration::from_millis(5)).await;
            }
            words = None;
            if started && i2c.write(STCC4, &READ_MEASUREMENT).is_ok() {
                Timer::after(Duration::from_millis(1)).await;
                let mut frame = [0u8; 12];
                if i2c.read(STCC4, &mut frame).is_ok() {
                    words = decode(&frame);
                }
            }
            if words.is_some() {
                i2c_errors = 0;
            } else {
                i2c_errors = i2c_errors.saturating_add(1);
                if i2c_errors >= I2C_RETRY_LIMIT {
                    started = false;
                    i2c_errors = 0;
                }
            }

            let mut acc: u32 = 0;
            for _ in 0..ADC_AVG_SAMPLES {
                acc += u32::from(adc.blocking_read(&mut o2_pin, SampleTime::CYCLES79_5));
            }
            adc_value = (acc / ADC_AVG_SAMPLES) as u16;

            let ppm = words.map(|w| co2(&w));
            alarm.update(ppm);
            level = led_colour(ppm, alarm.high);

            let mut reply: Option<Reply> = None;
            let mut new_gain: Option<u16> = None;
            let mut tx_now = Instant::now() >= next_tx;

            if let Some(run) = calibration.as_mut() {
                let o2 = words.and_then(|w| oxygen(adc_value, temperature(&w)));
                if let Some(result) = run.update(o2) {
                    calibration = None;
                    match result {
                        Ok(value) => new_gain = Some(value),
                        Err(error) => reply = Some(Reply::Error(error)),
                    }
                }
            }

            let finished = reply.is_some() || new_gain.is_some();
            let command = if finished {
                None
            } else {
                COMMANDS.try_receive().ok()
            };
            match command {
                Some(Command::Show) if calibration.is_some() => reply = Some(Reply::Running),
                Some(Command::Show) => reply = Some(Reply::Gain(gain)),
                Some(Command::Calibrate(_))
                    if Instant::now().as_ticks() < O2_WARM_UP.as_ticks() =>
                {
                    reply = Some(Reply::Error(CalError::WarmingUp))
                }
                Some(Command::Calibrate(gas)) => {
                    calibration = Some(Calibration::new(gas));
                    reply = Some(Reply::Started);
                }
                Some(Command::Reset) => {
                    calibration = None;
                    new_gain = Some(GAIN_ONE);
                }
                Some(Command::LoraStatus) => {
                    reply = Some(Reply::Lora {
                        freq_hz: lora_freq_hz,
                        tx_count: lora_tx_count,
                    });
                }
                Some(Command::LoraFreq(hz)) => {
                    lora_freq_hz = hz;
                    lora.set_frequency(lora_freq_hz).await;
                    reply = Some(Reply::Lora {
                        freq_hz: lora_freq_hz,
                        tx_count: lora_tx_count,
                    });
                }
                Some(Command::LoraTx) => {
                    tx_now = true;
                }
                Some(Command::Dfu) => {
                    red.set_level(Level::High);
                    green.set_level(Level::High);
                    blue.set_level(Level::High);
                    if sender.dtr() {
                        line.clear();
                        let _ = write!(line, "{}\r\n", Reply::Bootloader);
                        send(&mut sender, line.as_bytes()).await;
                        Timer::after(Duration::from_millis(50)).await;
                    }
                    enter_dfu();
                }
                Some(Command::Invalid) => reply = Some(Reply::Error(CalError::BadCommand)),
                None => {}
            }

            if tx_now {
                next_tx = Instant::now() + Duration::from_millis(LORA_TX_INTERVAL_MS);
                let mut flags = if alarm.high { FLAG_ALARM_HIGH } else { 0 };
                let (co2_ppm, temp_centi, o2_centi) = if let Some(w) = words {
                    flags |= FLAG_CO2_VALID;
                    let t = temperature(&w);
                    let o2 = oxygen(adc_value, t).map(|raw| {
                        flags |= FLAG_O2_VALID;
                        calibrated(raw, gain)
                    });
                    (co2(&w), t, o2.unwrap_or(0))
                } else {
                    (0, 0, 0)
                };
                lora_tx_count = lora_tx_count.wrapping_add(1);
                let pkt = TelemetryPacket {
                    seq: lora_tx_count,
                    co2_ppm,
                    o2_centi,
                    temp_centi,
                    flags,
                };
                lora.transmit(&pkt.encode()).await;
                if matches!(command, Some(Command::LoraTx)) {
                    reply = Some(Reply::LoraSent(lora_tx_count));
                }
            }

            if let Some(value) = new_gain {
                let stored = value == gain
                    || write_record(
                        &mut flash,
                        CAL,
                        &mut cal_seq,
                        Some([value, 0, 0, 0]),
                        adc_value,
                    );
                reply = Some(if stored {
                    gain = value;
                    Reply::Gain(gain)
                } else {
                    Reply::Error(CalError::FlashWrite)
                });
            }

            if sender.dtr() {
                if let Some(reply) = reply {
                    line.clear();
                    let _ = write!(line, "{reply}\r\n");
                    send(&mut sender, line.as_bytes()).await;
                }
                let reading = Reading {
                    millis,
                    words,
                    adc: adc_value,
                    gain,
                };
                line.clear();
                let _ = write!(line, "{reading}\r\n");
                send(&mut sender, line.as_bytes()).await;
            }
        }

        if Instant::now() >= next_log {
            next_log = Instant::now() + Duration::from_millis(LOG_INTERVAL_MS);
            write_record(&mut flash, LOG, &mut last_seq, words, adc_value);
        }
    }
}
