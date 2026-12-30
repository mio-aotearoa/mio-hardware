#![no_std]
#![no_main]

//! STM32C071 card firmware: reads the STCC4 and reports CO2 over USB, keeps
//! logging to the last 32 kB of flash, and runs the local alarm (RGB LED and
//! piezo buzzer) so the card still warns while the laptop sleeps.

use core::cell::UnsafeCell;
use core::fmt::{self, Write};

use panic_halt as _;

use embassy_executor::Spawner;
use embassy_futures::select::{select, Either};
use embassy_stm32::adc::{Adc, Resolution, SampleTime};
use embassy_stm32::flash::Flash;
use embassy_stm32::gpio::{Level, OutputOpenDrain, OutputType, Speed};
use embassy_stm32::i2c::{Config as I2cConfig, I2c};
use embassy_stm32::rcc::Hsi48Config;
use embassy_stm32::time::Hertz;
use embassy_stm32::timer::low_level::CountingMode;
use embassy_stm32::timer::simple_pwm::{PwmPin, SimplePwm};
use embassy_stm32::timer::Channel;
use embassy_stm32::usb::{self, Driver};
use embassy_stm32::{bind_interrupts, peripherals};
use embassy_sync::blocking_mutex::raw::CriticalSectionRawMutex;
use embassy_sync::channel::Channel as Queue;
use embassy_time::{Duration, Instant, Timer};
use embassy_usb::class::cdc_acm::{CdcAcmClass, Receiver, Sender, State as CdcState};
use embassy_usb::{Builder, UsbDevice};
use embedded_hal::i2c::I2c as _;

use airlog::{
    beep, calibrated, co2, decode, led_colour, next_sequence, oxygen, record, sequence,
    stored_gain, temperature, Alarm, CalError, Calibration, Centi, Command, LineReader, Rgb, Ring,
    CAL, GAIN_ONE, LOG, PAGE,
};

const STCC4: u8 = 0x64;
const START_CONTINUOUS: [u8; 2] = [0x21, 0x8b];
const READ_MEASUREMENT: [u8; 2] = [0xec, 0x05];
/// Log one record a minute, so 32 kB holds about 34 hours.
const LOG_INTERVAL_MS: u64 = 60_000;
/// Number of consecutive ADC conversions averaged per O2 reading.
const ADC_AVG_SAMPLES: u32 = 16;
/// Re-send START_CONTINUOUS after this many consecutive failed CO2 reads.
const I2C_RETRY_LIMIT: u8 = 5;
/// O2 cell warm-up from the datasheet; calibration is refused before this.
const O2_WARM_UP: Duration = Duration::from_secs(15 * 60);

/// Calibration commands from the USB receive task to the main loop.
static COMMANDS: Queue<CriticalSectionRawMutex, Command, 2> = Queue::new();

/// A one-shot cell for USB buffers. The card is single core and each cell is
/// taken exactly once during startup, before any interrupt uses it.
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

static CONFIG_DESCRIPTOR: Cell<[u8; 256]> = Cell::new([0; 256]);
static BOS_DESCRIPTOR: Cell<[u8; 256]> = Cell::new([0; 256]);
static MSOS_DESCRIPTOR: Cell<[u8; 256]> = Cell::new([0; 256]);
static CONTROL_BUFFER: Cell<[u8; 64]> = Cell::new([0; 64]);
static CDC_STATE: Cell<CdcState> = Cell::new(CdcState::new());

bind_interrupts!(struct Irqs {
    USB_DRD_FS => usb::InterruptHandler<peripherals::USB>;
});

#[embassy_executor::task]
async fn usb_task(mut usb: UsbDevice<'static, Driver<'static, peripherals::USB>>) {
    usb.run().await;
}

/// Read calibration commands, and drain every host-to-device CDC byte so a
/// host terminal write never stalls on a full OUT endpoint.
#[embassy_executor::task]
async fn usb_rx_task(mut receiver: Receiver<'static, Driver<'static, peripherals::USB>>) {
    let mut buf = [0u8; 64];
    loop {
        receiver.wait_connection().await;
        let mut reader = LineReader::default();
        while let Ok(size) = receiver.read_packet(&mut buf).await {
            for command in buf[..size].iter().filter_map(|&b| reader.push(b)) {
                // Drop commands sent faster than the main loop takes them.
                let _ = COMMANDS.try_send(command);
            }
        }
    }
}

/// Send one line. Never block the alarm/LED/log loop if the host sleeps or
/// stops reading while DTR stays asserted.
async fn send(sender: &mut Sender<'static, Driver<'static, peripherals::USB>>, bytes: &[u8]) {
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

/// One CSV line, formatted without an allocator.
struct Line {
    bytes: [u8; 96],
    len: usize,
}

impl Line {
    fn new() -> Self {
        Self {
            bytes: [0; 96],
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

/// Return the highest valid log sequence number found in a ring, or `None` if
/// it has no valid records yet.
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

/// Write a record to the next clean slot, erasing on page boundaries and
/// skipping any slot left dirty by an interrupted write. True on success.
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
        // Slot is non-erased (e.g. interrupted write before power loss); advance.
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
    // Enable HSI48 with USB SOF Clock Recovery System (CRS) so crystal-less
    // Full-Speed USB stays inside the +/-0.25% spec. Keep default 12 MHz
    // SYSCLK (HSI/4) to minimize MCU self-heating near the STCC4 sensor.
    let mut chip_config = embassy_stm32::Config::default();
    chip_config.rcc.hsi48 = Some(Hsi48Config {
        sync_from_usb: true,
    });
    let p = embassy_stm32::init(chip_config);

    // USB CDC-ACM, so the laptop sees a serial port.
    let driver = Driver::new(p.USB, Irqs, p.PA12, p.PA11);
    let mut config = embassy_usb::Config::new(0x1209, 0x0001);
    config.manufacturer = Some("fwair");
    config.product = Some("O2/CO2 card");
    config.serial_number = Some("c071-0001");
    config.max_power = 100;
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

    // Wait for STCC4 power-on reset (<= 10 ms per datasheet) before I2C init.
    Timer::after(Duration::from_millis(50)).await;

    // STCC4 on I2C1 (PB6 SCL, PB7 SDA), 400 kHz.
    let mut i2c_config = I2cConfig::default();
    i2c_config.frequency = Hertz(400_000);
    let mut i2c = I2c::new_blocking(p.I2C1, p.PB6, p.PB7, i2c_config);
    let mut started = i2c.write(STCC4, &START_CONTINUOUS).is_ok();
    let mut i2c_errors: u8 = 0;

    // O2 cell through the TLV2333 front end on PA0. Adc::new runs hardware
    // calibration automatically on STM32C0.
    let mut adc = Adc::new(p.ADC1, Resolution::BITS12);
    let mut o2_pin = p.PA0;

    // Piezo buzzer on PA6 (TIM3 channel 1), 4 kHz square wave (SMD9018).
    let mut pwm = SimplePwm::new(
        p.TIM3,
        Some(PwmPin::new(p.PA6, OutputType::PushPull)),
        None,
        None,
        None,
        Hertz(4_000),
        CountingMode::EdgeAlignedUp,
    );
    let mut tone = pwm.channel(Channel::Ch1);
    tone.set_duty_cycle_fraction(1, 2);
    tone.disable();

    // RGB LED, common anode on 5 V VBUS: drive 5V-tolerant PB3/PB4/PB5 as
    // open-drain so Level::High is Hi-Z (no red LED ghosting or VBUS->3V3
    // back-feeding when off) and Level::Low sinks current to light a colour.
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
    let mut sounding = false;
    let mut next_read = Instant::now() + Duration::from_secs(1);
    let mut next_log = Instant::now() + Duration::from_millis(LOG_INTERVAL_MS);

    loop {
        tick.next().await;
        millis += 1;
        step = (step + 1) % 100;

        // 100 Hz software PWM for the three LED channels.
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

        let sound = beep(alarm.high, millis);
        if sound != sounding {
            if sound {
                tone.enable();
            } else {
                tone.disable();
            }
            sounding = sound;
        }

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
                acc += u32::from(adc.blocking_read(&mut o2_pin, SampleTime::CYCLES92_5));
            }
            adc_value = (acc / ADC_AVG_SAMPLES) as u16;

            let ppm = words.map(|w| co2(&w));
            alarm.update(ppm);
            level = led_colour(ppm, alarm.high);

            let mut reply: Option<&str> = None;
            let mut new_gain: Option<u16> = None;
            if let Some(run) = calibration.as_mut() {
                let o2 = words.and_then(|w| oxygen(adc_value, temperature(&w)));
                if let Some(result) = run.update(o2) {
                    calibration = None;
                    match result {
                        Ok(value) => new_gain = Some(value),
                        Err(CalError::NoReading) => reply = Some("failed: no valid reading"),
                        Err(CalError::Unstable) => reply = Some("failed: reading not steady"),
                        Err(CalError::OutOfRange) => {
                            reply = Some("failed: cell signal out of range")
                        }
                    }
                }
            }
            // Report a finished calibration before taking the next command.
            let finished = reply.is_some() || new_gain.is_some();
            let command = if finished {
                None
            } else {
                COMMANDS.try_receive().ok()
            };
            match command {
                Some(Command::Show) if calibration.is_some() => reply = Some("running"),
                Some(Command::Show) => new_gain = Some(gain),
                Some(Command::Calibrate(_))
                    if Instant::now().as_ticks() < O2_WARM_UP.as_ticks() =>
                {
                    reply = Some("refused: wait 15 minutes after power-up")
                }
                Some(Command::Calibrate(gas)) => {
                    calibration = Some(Calibration::new(gas));
                    reply = Some("started: keep the gas steady for 30 s");
                }
                Some(Command::Reset) => {
                    calibration = None;
                    new_gain = Some(GAIN_ONE);
                }
                Some(Command::Invalid) => {
                    reply = Some("usage: cal | cal air | cal <10-25 % O2> | cal reset")
                }
                None => {}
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
                if stored {
                    gain = value;
                } else {
                    reply = Some("failed: flash write error");
                }
            }
            if sender.dtr() && (reply.is_some() || new_gain.is_some()) {
                line.clear();
                let _ = match reply {
                    Some(text) => write!(line, "# cal {text}\r\n"),
                    None => write!(
                        line,
                        "# cal gain {}.{:04}\r\n",
                        gain / 10_000,
                        gain % 10_000
                    ),
                };
                send(&mut sender, line.as_bytes()).await;
            }

            if sender.dtr() {
                line.clear();
                // millis,ppm,adc,temp_c,o2_percent; unknown fields stay empty.
                match words {
                    Some(w) => {
                        let temp = temperature(&w);
                        let _ = write!(line, "{millis},{},{adc_value},{},", co2(&w), Centi(temp));
                        if let Some(o2) = oxygen(adc_value, temp).map(|o2| calibrated(o2, gain)) {
                            let _ = write!(line, "{}", Centi(o2));
                        }
                        let _ = write!(line, "\r\n");
                    }
                    None => {
                        let _ = write!(line, "{millis},,{adc_value},,\r\n");
                    }
                }
                send(&mut sender, line.as_bytes()).await;
            }
        }

        if Instant::now() >= next_log {
            next_log = Instant::now() + Duration::from_millis(LOG_INTERVAL_MS);
            write_record(&mut flash, LOG, &mut last_seq, words, adc_value);
        }
    }
}
