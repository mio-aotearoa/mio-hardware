#![no_std]
#![no_main]

mod parser;

use core::fmt::{self, Write};

use embassy_executor::Spawner;
use embassy_rp::bind_interrupts;
use embassy_rp::peripherals::{DMA_CH0, DMA_CH1, UART0, USB};
use embassy_rp::uart::{self, Uart};
use embassy_rp::usb::{self, Driver};
use embassy_usb::Builder;
use embassy_usb::UsbDevice;
use embassy_usb::class::cdc_acm::{self, CdcAcmClass};
use panic_halt as _;
use static_cell::StaticCell;

use crate::parser::{Parser, Reading};

bind_interrupts!(struct Irqs {
    USBCTRL_IRQ => usb::InterruptHandler<USB>;
    UART0_IRQ => uart::InterruptHandler<UART0>;
    DMA_IRQ_0 => embassy_rp::dma::InterruptHandler<DMA_CH0>, embassy_rp::dma::InterruptHandler<DMA_CH1>;
});

static CONFIG_DESCRIPTOR: StaticCell<[u8; 256]> = StaticCell::new();
static BOS_DESCRIPTOR: StaticCell<[u8; 256]> = StaticCell::new();
static MSOS_DESCRIPTOR: StaticCell<[u8; 256]> = StaticCell::new();
static CONTROL_BUFFER: StaticCell<[u8; 64]> = StaticCell::new();
static CDC_STATE: StaticCell<cdc_acm::State> = StaticCell::new();

#[embassy_executor::task]
async fn usb_task(mut usb: UsbDevice<'static, Driver<'static, USB>>) {
    usb.run().await;
}

struct LineBuffer {
    bytes: [u8; 256],
    length: usize,
}

impl LineBuffer {
    const fn new() -> Self {
        Self {
            bytes: [0; 256],
            length: 0,
        }
    }

    fn as_bytes(&self) -> &[u8] {
        &self.bytes[..self.length]
    }
}

impl Write for LineBuffer {
    fn write_str(&mut self, text: &str) -> fmt::Result {
        let bytes = text.as_bytes();
        if self.length + bytes.len() > self.bytes.len() {
            return Err(fmt::Error);
        }
        self.bytes[self.length..self.length + bytes.len()].copy_from_slice(bytes);
        self.length += bytes.len();
        Ok(())
    }
}

fn format_reading(
    line: &mut LineBuffer,
    sequence: u32,
    valid_frames: u32,
    checksum_errors: u32,
    uart_errors: u32,
    usb_write_errors: u32,
    reading: &Reading,
) -> fmt::Result {
    line.length = 0;
    write!(
        line,
        "{{\"sequence\":{},\"valid_frames\":{},\"checksum_errors\":{},\"uart_errors\":{},\"usb_write_errors\":{},\"tvoc_ug_m3\":{},\"hcho_ug_m3\":{},\"eco2_ppm\":{},\"temperature_c_x10\":{},\"humidity_percent_x10\":{}}}\r\n",
        sequence,
        valid_frames,
        checksum_errors,
        uart_errors,
        usb_write_errors,
        reading.tvoc_ug_m3,
        reading.hcho_ug_m3,
        reading.eco2_ppm,
        reading.temperature_tenths_c,
        reading.humidity_tenths_percent
    )
}

#[embassy_executor::main]
async fn main(spawner: Spawner) {
    let peripherals = embassy_rp::init(embassy_rp::config::Config::default());

    let mut uart_config = uart::Config::default();
    uart_config.baudrate = 9600;
    let mut sensor_uart = Uart::new(
        peripherals.UART0,
        peripherals.PIN_0,
        peripherals.PIN_1,
        Irqs,
        peripherals.DMA_CH0,
        peripherals.DMA_CH1,
        uart_config,
    );

    let driver = Driver::new(peripherals.USB, Irqs);
    let mut usb_config = embassy_usb::Config::new(0x1209, 0x0001);
    usb_config.manufacturer = Some("fwair");
    usb_config.product = Some("fwair 21VOC");
    usb_config.max_power = 100;

    let mut builder = Builder::new(
        driver,
        usb_config,
        CONFIG_DESCRIPTOR.init([0; 256]),
        BOS_DESCRIPTOR.init([0; 256]),
        MSOS_DESCRIPTOR.init([0; 256]),
        CONTROL_BUFFER.init([0; 64]),
    );

    let cdc = CdcAcmClass::new(&mut builder, CDC_STATE.init(cdc_acm::State::new()), 64);
    let (mut sender, _receiver) = cdc.split();
    let usb_device = builder.build();
    spawner.spawn(usb_task(usb_device).unwrap());

    let mut parser = Parser::new();
    let mut line = LineBuffer::new();
    let mut sequence: u32 = 0;
    let mut uart_errors: u32 = 0;
    let mut usb_write_errors: u32 = 0;
    let mut byte = [0u8; 1];

    loop {
        if sensor_uart.read(&mut byte).await.is_err() {
            uart_errors = uart_errors.wrapping_add(1);
            continue;
        }

        let Some(reading) = parser.push(byte[0]) else {
            continue;
        };

        sequence = sequence.wrapping_add(1);
        if sender.dtr()
            && format_reading(
                &mut line,
                sequence,
                parser.valid_frames,
                parser.invalid_frames,
                uart_errors,
                usb_write_errors,
                &reading,
            )
            .is_ok()
        {
            let packet_size = sender.max_packet_size() as usize;
            if packet_size == 0 {
                continue;
            }
            for chunk in line.as_bytes().chunks(packet_size) {
                if sender.write_packet(chunk).await.is_err() {
                    usb_write_errors = usb_write_errors.wrapping_add(1);
                }
            }
            if line.as_bytes().len() % packet_size == 0 {
                if sender.write_packet(&[]).await.is_err() {
                    usb_write_errors = usb_write_errors.wrapping_add(1);
                }
            }
        }
    }
}
