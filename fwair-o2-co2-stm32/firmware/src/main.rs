#![no_std]
#![no_main]

//! STM32C071 card firmware: reads the STCC4 and reports CO2 over USB, keeps
//! logging to the last 32 kB of flash, and runs the local alarm (RGB LED and
//! piezo buzzer) so the card still warns while the laptop sleeps.

use core::cell::UnsafeCell;
use core::fmt::{self, Write};

use panic_halt as _;

use embassy_executor::Spawner;
use embassy_stm32::adc::{Adc, Resolution, SampleTime};
use embassy_stm32::flash::Flash;
use embassy_stm32::gpio::{Level, Output, OutputType, Speed};
use embassy_stm32::i2c::{Config as I2cConfig, I2c};
use embassy_stm32::time::Hertz;
use embassy_stm32::timer::low_level::CountingMode;
use embassy_stm32::timer::simple_pwm::{PwmPin, SimplePwm};
use embassy_stm32::timer::Channel;
use embassy_stm32::usb::{self, Driver};
use embassy_stm32::{bind_interrupts, peripherals};
use embassy_time::{Duration, Instant, Timer};
use embassy_usb::class::cdc_acm::{CdcAcmClass, State as CdcState};
use embassy_usb::{Builder, UsbDevice};
use embedded_hal::i2c::I2c as _;

use airlog::{
    beep, co2, colour, decode, offset, record, sequence, Alarm, Rgb, PAGE, SLOTS,
};

const STCC4: u8 = 0x64;
const START_CONTINUOUS: [u8; 2] = [0x21, 0x8b];
const READ_MEASUREMENT: [u8; 2] = [0xec, 0x05];
/// Log one record a minute, so 32 kB holds about 34 hours.
const LOG_INTERVAL_MS: u64 = 60_000;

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

/// Return the next free log sequence number by scanning the log once.
fn last_sequence(flash: &mut Flash<'_, embassy_stm32::flash::Blocking>) -> u32 {
    let mut last = 0u32;
    let mut buffer = [0u8; 16];
    for slot in 0..SLOTS {
        if flash.blocking_read(offset(slot), &mut buffer).is_ok() {
            if let Some(seq) = sequence(&buffer) {
                if seq >= last {
                    last = seq;
                }
            }
        }
    }
    last
}

#[embassy_executor::main]
async fn main(spawner: Spawner) {
    let p = embassy_stm32::init(Default::default());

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
    let (mut sender, _receiver) = cdc.split();
    spawner.spawn(usb_task(builder.build()).unwrap());

    // STCC4 on I2C1 (PB6 SCL, PB7 SDA), 400 kHz.
    let mut i2c_config = I2cConfig::default();
    i2c_config.frequency = Hertz(400_000);
    let mut i2c = I2c::new_blocking(p.I2C1, p.PB6, p.PB7, i2c_config);
    let mut started = i2c.write(STCC4, &START_CONTINUOUS).is_ok();

    // O2 cell through the TLV2333 front end on PA0.
    let mut adc = Adc::new(p.ADC1, Resolution::BITS12);
    let mut o2_pin = p.PA0;

    // Piezo buzzer on PA6 (TIM3 channel 1), 6 kHz square wave.
    let mut pwm = SimplePwm::new(
        p.TIM3,
        Some(PwmPin::new(p.PA6, OutputType::PushPull)),
        None,
        None,
        None,
        Hertz(6_000),
        CountingMode::EdgeAlignedUp,
    );
    let mut tone = pwm.channel(Channel::Ch1);
    tone.set_duty_cycle_fraction(1, 2);
    tone.disable();

    // RGB LED, common anode: a low pin sinks current and lights the colour.
    let mut red = Output::new(p.PB3, Level::High, Speed::Low);
    let mut green = Output::new(p.PB4, Level::High, Speed::Low);
    let mut blue = Output::new(p.PB5, Level::High, Speed::Low);

    let mut flash = Flash::new_blocking(p.FLASH);
    let mut seq = last_sequence(&mut flash);
    let mut line = Line::new();
    let mut alarm = Alarm::default();
    let mut level = Rgb::IDLE;
    let mut words: Option<[u16; 4]> = None;
    let mut adc_value: u16 = 0;

    let mut tick = embassy_time::Ticker::now_and_every(Duration::from_millis(1));
    let mut millis: u64 = 0;
    let mut step: u32 = 0;
    let mut sounding = false;
    let mut next_read = Instant::now();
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
            adc_value = adc.blocking_read(&mut o2_pin, SampleTime::CYCLES92_5);

            let ppm = words.and_then(|w| co2(&w));
            alarm.update(ppm);
            level = colour(ppm);

            if sender.dtr() {
                line.clear();
                match ppm {
                    Some(ppm) => {
                        let _ = write!(line, "{millis},{ppm},{adc_value}");
                    }
                    None => {
                        let _ = write!(line, "{millis},,{adc_value}");
                    }
                }
                let size = usize::from(sender.max_packet_size());
                if size > 0 {
                    for chunk in line.as_bytes().chunks(size) {
                        if sender.write_packet(chunk).await.is_err() {
                            break;
                        }
                    }
                    if line.as_bytes().len() % size == 0 {
                        let _ = sender.write_packet(&[]).await;
                    }
                }
            }
        }

        if Instant::now() >= next_log {
            next_log = Instant::now() + Duration::from_millis(LOG_INTERVAL_MS);
            seq = seq.wrapping_add(1);
            let at = offset(seq);
            if at % PAGE == 0 {
                let _ = flash.blocking_erase(at, at + PAGE);
            }
            let _ = flash.blocking_write(at, &record(seq, words, adc_value));
        }
    }
}
