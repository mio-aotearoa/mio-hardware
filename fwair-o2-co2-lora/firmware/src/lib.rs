#![no_std]

pub const LIMIT: i16 = 1500;
pub const CLEAR: i16 = 1300;
pub const WARN: i16 = 1000;

/// STM32U585/U575 has 2 MB Flash with 8 KB erase pages.
/// Top 64 KB holds 4096 16-byte log records (~68 hours at 1/min).
pub const PAGE: u32 = 8192;
pub const BASE: u32 = 2048 * 1024 - 64 * 1024;
pub const SLOTS: u32 = 4096;

/// 14-bit STM32U5 ADC1 full-scale code.
pub const ADC_MAX: i32 = 16_383;
/// At or below this 14-bit ADC code the O2 amplifier is against its bottom rail.
pub const O2_ADC_MIN: u16 = 80;

/// Default 915 MHz US/AU ISM frequency in Hz (Meshtastic US915 LongFast slot 20: 906.875 MHz,
/// default general 915 MHz channel: 915.000 MHz).
pub const LORA_FREQ_DEFAULT_HZ: u32 = 915_000_000;
pub const LORA_FREQ_MIN_HZ: u32 = 902_000_000;
pub const LORA_FREQ_MAX_HZ: u32 = 928_000_000;
/// SX1262 32 MHz TCXO reference frequency.
pub const SX1262_XTAL_HZ: u64 = 32_000_000;

#[derive(Clone, Copy)]
pub struct Ring {
    pub base: u32,
    pub slots: u32,
}

pub const LOG: Ring = Ring {
    base: BASE,
    slots: SLOTS,
};

pub const CAL: Ring = Ring {
    base: BASE - 2 * PAGE,
    slots: 2 * PAGE / 16,
};

impl Ring {
    pub fn offset(&self, seq: u32) -> u32 {
        self.base + (seq % self.slots) * 16
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Debug, Default)]
pub struct Rgb {
    pub r: u8,
    pub g: u8,
    pub b: u8,
}

impl Rgb {
    pub const OFF: Rgb = Rgb { r: 0, g: 0, b: 0 };
    pub const GREEN: Rgb = Rgb { r: 0, g: 64, b: 0 };
    pub const AMBER: Rgb = Rgb {
        r: 255,
        g: 96,
        b: 0,
    };
    pub const RED: Rgb = Rgb { r: 255, g: 0, b: 0 };
    pub const IDLE: Rgb = Rgb { r: 0, g: 0, b: 12 };
    pub const LORA_TX: Rgb = Rgb { r: 0, g: 64, b: 255 };
}

pub fn colour(ppm: Option<i16>) -> Rgb {
    match ppm {
        None => Rgb::IDLE,
        Some(x) if x >= LIMIT => Rgb::RED,
        Some(x) if x >= WARN => Rgb::AMBER,
        Some(_) => Rgb::GREEN,
    }
}

pub fn led_colour(ppm: Option<i16>, alarm_high: bool) -> Rgb {
    if alarm_high {
        Rgb::RED
    } else {
        colour(ppm)
    }
}

pub fn next_sequence(last: Option<u32>) -> u32 {
    match last {
        None => 0,
        Some(seq) => seq.wrapping_add(1),
    }
}

#[derive(Default)]
pub struct Alarm {
    pub high: bool,
    consecutive: u8,
}

impl Alarm {
    pub fn update(&mut self, ppm: Option<i16>) -> bool {
        let Some(x) = ppm else {
            self.consecutive = 0;
            return false;
        };
        if x <= CLEAR {
            self.high = false;
        }
        if x < LIMIT || self.high {
            self.consecutive = 0;
            return false;
        }
        self.consecutive += 1;
        if self.consecutive < 3 {
            return false;
        }
        self.high = true;
        true
    }
}

pub fn crc8(bytes: &[u8]) -> u8 {
    let mut c = 0xffu8;
    for b in bytes {
        c ^= *b;
        for _ in 0..8 {
            c = if c & 0x80 != 0 {
                (c << 1) ^ 0x31
            } else {
                c << 1
            };
        }
    }
    c
}

pub fn crc16(bytes: &[u8]) -> u16 {
    let mut c = 0xffffu16;
    for &b in bytes {
        c ^= u16::from(b) << 8;
        for _ in 0..8 {
            c = if c & 0x8000 != 0 {
                (c << 1) ^ 0x1021
            } else {
                c << 1
            };
        }
    }
    c
}

pub fn decode(frame: &[u8; 12]) -> Option<[u16; 4]> {
    let mut words = [0; 4];
    for (dst, w) in words.iter_mut().zip(frame.chunks_exact(3)) {
        if crc8(&w[..2]) != w[2] {
            return None;
        }
        *dst = u16::from_be_bytes([w[0], w[1]]);
    }
    Some(words)
}

pub fn co2(words: &[u16; 4]) -> i16 {
    words[0] as i16
}

pub fn temperature(words: &[u16; 4]) -> i16 {
    (-4500 + (i32::from(words[1]) * 17500 + 32767) / 65535) as i16
}

/// ES1-O2-25-01 temperature curve at -40, -30 .. +50 degC (0.01 % vol.).
const O2_CURVE: [i32; 10] = [1330, 1471, 1645, 1787, 1898, 2001, 2071, 2134, 2181, 2229];
const O2_CURVE_25C: i32 = 2103;

/// O2 in 0.01 % vol., corrected to 25 degC, from a 14-bit ADC code (0..16383)
/// and temperature in 0.01 degC. `None` when the TIA is saturated low.
pub fn oxygen(adc: u16, temp: i16) -> Option<i16> {
    if adc <= O2_ADC_MIN {
        return None;
    }
    // (ADC_MAX - 2 * adc) / (2 * ADC_MAX) * 3.3 V / 20 kOhm / 23 nA per 0.01 % vol.
    // Numerator: (16383 - 2*adc) * 33000; Denominator: 2 * 16383 * 4.6 = 150_723.6 -> 150_724
    let raw = ((ADC_MAX - 2 * i32::from(adc)) as i64 * 33_000 / 150_724) as i32;
    let t = i32::from(temp).clamp(-4000, 5000) + 4000;
    let i = ((t / 1000) as usize).min(O2_CURVE.len() - 2);
    let curve = O2_CURVE[i] + (O2_CURVE[i + 1] - O2_CURVE[i]) * (t - i as i32 * 1000) / 1000;
    Some((raw * O2_CURVE_25C / curve) as i16)
}

pub struct Centi(pub i16);

impl core::fmt::Display for Centi {
    fn fmt(&self, f: &mut core::fmt::Formatter<'_>) -> core::fmt::Result {
        let sign = if self.0 < 0 { "-" } else { "" };
        let v = self.0.unsigned_abs();
        write!(f, "{sign}{}.{:02}", v / 100, v % 100)
    }
}

pub fn record(seq: u32, words: Option<[u16; 4]>, adc: u16) -> [u8; 16] {
    let mut r = [0; 16];
    r[..4].copy_from_slice(&seq.to_le_bytes());
    for (i, v) in words
        .unwrap_or_default()
        .iter()
        .chain([adc].iter())
        .enumerate()
    {
        r[4 + 2 * i..6 + 2 * i].copy_from_slice(&v.to_le_bytes());
    }
    r[14] = if words.is_some() { 0xa5 } else { 0xa4 };
    r[15] = crc8(&r[..15]);
    r
}

pub fn sequence(r: &[u8; 16]) -> Option<u32> {
    if r[14] & 0xfe != 0xa4 || crc8(&r[..15]) != r[15] {
        return None;
    }
    Some(u32::from_le_bytes(r[..4].try_into().unwrap()))
}

pub const GAIN_ONE: u16 = 10_000;
pub const GAIN_MIN: u16 = 7_000;
pub const GAIN_MAX: u16 = 16_000;
pub const AIR: i16 = 2090;
pub const GAS_MIN: i16 = 1000;
pub const GAS_MAX: i16 = 2500;

pub fn calibrated(o2: i16, gain: u16) -> i16 {
    (i32::from(o2) * i32::from(gain) / i32::from(GAIN_ONE)) as i16
}

pub fn stored_gain(r: &[u8; 16]) -> Option<u16> {
    sequence(r)?;
    let gain = u16::from_le_bytes([r[4], r[5]]);
    (GAIN_MIN..=GAIN_MAX).contains(&gain).then_some(gain)
}

/// Convert RF frequency in Hz (902..928 MHz) to SX1262 `SetRfFrequency` 32-bit word:
/// `rf_freq = freq_hz * 2^25 / 32_000_000`.
pub fn sx1262_rf_freq(freq_hz: u32) -> Option<u32> {
    if !(LORA_FREQ_MIN_HZ..=LORA_FREQ_MAX_HZ).contains(&freq_hz) {
        return None;
    }
    let reg = ((u64::from(freq_hz) << 25) + (SX1262_XTAL_HZ / 2)) / SX1262_XTAL_HZ;
    Some(reg as u32)
}

/// Compact 16-byte LoRa telemetry payload with magic + CRC-16/CCITT.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub struct TelemetryPacket {
    pub seq: u32,
    pub co2_ppm: i16,
    pub o2_centi: i16,
    pub temp_centi: i16,
    pub flags: u8,
}

pub const PKT_MAGIC: [u8; 2] = [0x4f, 0x32]; // "O2"
pub const FLAG_CO2_VALID: u8 = 1 << 0;
pub const FLAG_O2_VALID: u8 = 1 << 1;
pub const FLAG_ALARM_HIGH: u8 = 1 << 2;

impl TelemetryPacket {
    pub fn encode(&self) -> [u8; 16] {
        let mut out = [0u8; 16];
        out[0..2].copy_from_slice(&PKT_MAGIC);
        out[2..6].copy_from_slice(&self.seq.to_le_bytes());
        out[6..8].copy_from_slice(&self.co2_ppm.to_le_bytes());
        out[8..10].copy_from_slice(&self.o2_centi.to_le_bytes());
        out[10..12].copy_from_slice(&self.temp_centi.to_le_bytes());
        out[12] = self.flags;
        out[13] = 0;
        let c = crc16(&out[..14]);
        out[14..16].copy_from_slice(&c.to_le_bytes());
        out
    }

    pub fn decode(raw: &[u8; 16]) -> Option<Self> {
        if raw[0..2] != PKT_MAGIC {
            return None;
        }
        let expected = u16::from_le_bytes([raw[14], raw[15]]);
        if crc16(&raw[..14]) != expected {
            return None;
        }
        Some(Self {
            seq: u32::from_le_bytes(raw[2..6].try_into().unwrap()),
            co2_ppm: i16::from_le_bytes([raw[6], raw[7]]),
            o2_centi: i16::from_le_bytes([raw[8], raw[9]]),
            temp_centi: i16::from_le_bytes([raw[10], raw[11]]),
            flags: raw[12],
        })
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Command {
    Show,
    Calibrate(i16),
    Reset,
    LoraStatus,
    LoraTx,
    LoraFreq(u32),
    Dfu,
    Invalid,
}

pub fn parse(line: &[u8]) -> Option<Command> {
    let text = core::str::from_utf8(line).ok()?.trim_ascii();
    let text = text.strip_prefix('(')?.trim_ascii_start();
    let end = text.find(|c: char| c.is_ascii_whitespace() || c == '(' || c == ')');
    let (head, rest) = text.split_at(end.unwrap_or(text.len()));
    if head == "dfu" {
        return rest
            .strip_suffix(')')
            .filter(|r| r.trim_ascii().is_empty())
            .map(|_| Command::Dfu);
    }
    if head == "lora" {
        let Some(rest) = rest.strip_suffix(')') else {
            return Some(Command::Invalid);
        };
        let mut parts = rest.split_ascii_whitespace();
        return Some(match (parts.next(), parts.next(), parts.next()) {
            (None, _, _) => Command::LoraStatus,
            (Some("tx"), None, _) => Command::LoraTx,
            (Some("freq"), Some(mhz), None) => parse_mhz(mhz)
                .filter(|&hz| (LORA_FREQ_MIN_HZ..=LORA_FREQ_MAX_HZ).contains(&hz))
                .map_or(Command::Invalid, Command::LoraFreq),
            _ => Command::Invalid,
        });
    }
    if head != "cal" {
        return None;
    }
    let Some(rest) = rest.strip_suffix(')') else {
        return Some(Command::Invalid);
    };
    let mut parts = rest.split_ascii_whitespace();
    let command = match parts.next() {
        None => Command::Show,
        Some("air") => Command::Calibrate(AIR),
        Some("reset") => Command::Reset,
        Some(gas) => match centi(gas) {
            Some(gas) if (GAS_MIN..=GAS_MAX).contains(&gas) => Command::Calibrate(gas),
            _ => Command::Invalid,
        },
    };
    Some(if parts.next().is_some() {
        Command::Invalid
    } else {
        command
    })
}

fn centi(text: &str) -> Option<i16> {
    let (whole, frac) = text.split_once('.').unwrap_or((text, "0"));
    let digits =
        |s: &str, max| (1..=max).contains(&s.len()) && s.bytes().all(|b| b.is_ascii_digit());
    if !digits(whole, 2) || !digits(frac, 2) {
        return None;
    }
    let scale = if frac.len() == 1 { 10 } else { 1 };
    Some(whole.parse::<i16>().ok()? * 100 + frac.parse::<i16>().ok()? * scale)
}

/// Parse a MHz string like `915`, `915.0`, or `906.875` into Hz.
fn parse_mhz(text: &str) -> Option<u32> {
    let (whole, frac) = text.split_once('.').unwrap_or((text, "0"));
    let digits =
        |s: &str, max| (1..=max).contains(&s.len()) && s.bytes().all(|b| b.is_ascii_digit());
    if !digits(whole, 3) || !digits(frac, 3) {
        return None;
    }
    let scale: u32 = match frac.len() {
        1 => 100_000,
        2 => 10_000,
        3 => 1_000,
        _ => return None,
    };
    Some(whole.parse::<u32>().ok()? * 1_000_000 + frac.parse::<u32>().ok()? * scale)
}

pub struct LineReader {
    bytes: [u8; 40],
    len: usize,
}

impl Default for LineReader {
    fn default() -> Self {
        Self {
            bytes: [0; 40],
            len: 0,
        }
    }
}

impl LineReader {
    pub fn push(&mut self, byte: u8) -> Option<Command> {
        if byte == b'\r' || byte == b'\n' {
            let command = self.bytes.get(..self.len).and_then(parse);
            self.len = 0;
            return command;
        }
        if let Some(slot) = self.bytes.get_mut(self.len) {
            *slot = byte;
        }
        self.len = (self.len + 1).min(self.bytes.len() + 1);
        None
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum CalError {
    NoReading,
    Unstable,
    OutOfRange,
    WarmingUp,
    FlashWrite,
    BadCommand,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Reply {
    Started,
    Running,
    Gain(u16),
    Lora { freq_hz: u32, tx_count: u32 },
    LoraSent(u32),
    Bootloader,
    Error(CalError),
}

impl core::fmt::Display for Reply {
    fn fmt(&self, f: &mut core::fmt::Formatter<'_>) -> core::fmt::Result {
        match self {
            Reply::Started => f.write_str("(calibration (status started))"),
            Reply::Running => f.write_str("(calibration (status running))"),
            Reply::Gain(g) => write!(f, "(calibration (gain {}.{:04}))", g / 10_000, g % 10_000),
            Reply::Lora { freq_hz, tx_count } => write!(
                f,
                "(radio (freq-mhz {}.{:03}) (tx-count {}))",
                freq_hz / 1_000_000,
                (freq_hz % 1_000_000) / 1_000,
                tx_count
            ),
            Reply::LoraSent(seq) => write!(f, "(radio (status sent) (seq {seq}))"),
            Reply::Bootloader => f.write_str("(bootloader (status entering))"),
            Reply::Error(error) => {
                let s = match error {
                    CalError::NoReading => "no-reading",
                    CalError::Unstable => "not-steady",
                    CalError::OutOfRange => "out-of-range",
                    CalError::WarmingUp => "warming-up",
                    CalError::FlashWrite => "flash-write",
                    CalError::BadCommand => "bad-command",
                };
                write!(f, "(calibration (error {s}))")
            }
        }
    }
}

pub struct Reading {
    pub millis: u64,
    pub words: Option<[u16; 4]>,
    pub adc: u16,
    pub gain: u16,
}

impl core::fmt::Display for Reading {
    fn fmt(&self, f: &mut core::fmt::Formatter<'_>) -> core::fmt::Result {
        write!(f, "(reading (ms {})", self.millis)?;
        if let Some(words) = &self.words {
            write!(f, " (co2-ppm {})", co2(words))?;
        }
        write!(f, " (o2-adc {})", self.adc)?;
        if let Some(words) = &self.words {
            let temp = temperature(words);
            write!(f, " (temp-c {})", Centi(temp))?;
            if let Some(o2) = oxygen(self.adc, temp) {
                write!(f, " (o2-percent {})", Centi(calibrated(o2, self.gain)))?;
            }
        }
        f.write_str(")")
    }
}

pub const LINE_MAX: usize = 128;

pub struct Calibration {
    gas: i16,
    sum: i32,
    count: u8,
    tries: u8,
    min: i16,
    max: i16,
}

impl Calibration {
    pub const SAMPLES: u8 = 30;
    pub const TRIES: u8 = 60;
    pub const SPREAD: i16 = 50;

    pub fn new(gas: i16) -> Self {
        Self {
            gas,
            sum: 0,
            count: 0,
            tries: 0,
            min: i16::MAX,
            max: i16::MIN,
        }
    }

    pub fn update(&mut self, o2: Option<i16>) -> Option<Result<u16, CalError>> {
        self.tries += 1;
        if let Some(o2) = o2 {
            self.sum += i32::from(o2);
            self.count += 1;
            self.min = self.min.min(o2);
            self.max = self.max.max(o2);
        }
        if self.count < Self::SAMPLES {
            return (self.tries >= Self::TRIES).then_some(Err(CalError::NoReading));
        }
        if i32::from(self.max) - i32::from(self.min) > i32::from(Self::SPREAD) {
            return Some(Err(CalError::Unstable));
        }
        if self.sum <= 0 {
            return Some(Err(CalError::OutOfRange));
        }
        let gain = i32::from(self.gas) * i32::from(GAIN_ONE) * i32::from(self.count) / self.sum;
        Some(match u16::try_from(gain) {
            Ok(gain) if (GAIN_MIN..=GAIN_MAX).contains(&gain) => Ok(gain),
            _ => Err(CalError::OutOfRange),
        })
    }
}

#[cfg(test)]
mod tests {
    extern crate std;
    use super::*;
    use std::string::ToString;

    fn code14(na: f64) -> u16 {
        ((1.65 - na * 1e-9 * 20e3) / 3.3 * (ADC_MAX as f64)).round() as u16
    }

    #[test]
    fn oxygen_14bit_scale() {
        for percent in [0.0, 5.0, 10.0, 20.9, 25.0] {
            let o2 = oxygen(code14(percent * 1e4 * 0.23), 2500).unwrap();
            assert!((f64::from(o2) - percent * 100.0).abs() <= 2.0, "{percent} {o2}");
        }
        assert_eq!(oxygen(O2_ADC_MIN, 2500), None);
    }

    #[test]
    fn sx1262_freq_register() {
        assert_eq!(sx1262_rf_freq(915_000_000), Some(0x3930_0000));
        assert_eq!(sx1262_rf_freq(906_875_000), Some(0x38AE_0000));
        assert_eq!(sx1262_rf_freq(868_000_000), None);
        assert_eq!(sx1262_rf_freq(929_000_000), None);
    }

    #[test]
    fn lora_packet_roundtrip() {
        let p = TelemetryPacket {
            seq: 42,
            co2_ppm: 612,
            o2_centi: 2092,
            temp_centi: 2450,
            flags: FLAG_CO2_VALID | FLAG_O2_VALID,
        };
        let mut raw = p.encode();
        assert_eq!(TelemetryPacket::decode(&raw), Some(p));
        raw[7] ^= 0x01;
        assert_eq!(TelemetryPacket::decode(&raw), None);
    }

    #[test]
    fn lora_and_cal_commands() {
        let mut r = LineReader::default();
        let mut feed = |s: &str| {
            s.bytes()
                .filter_map(|b| r.push(b))
                .collect::<std::vec::Vec<_>>()
        };
        assert_eq!(
            feed("(lora)\n(lora tx)\n(lora freq 906.875)\n(cal air)\n(dfu)\n"),
            [
                Command::LoraStatus,
                Command::LoraTx,
                Command::LoraFreq(906_875_000),
                Command::Calibrate(AIR),
                Command::Dfu,
            ]
        );
        assert_eq!(feed("(lora freq 868.0)\n"), [Command::Invalid]);
        // Radio replies never re-trigger commands if echoed
        let rep = Reply::Lora {
            freq_hz: 906_875_000,
            tx_count: 3,
        }
        .to_string();
        assert_eq!(rep, "(radio (freq-mhz 906.875) (tx-count 3))");
        assert_eq!(parse(rep.as_bytes()), None);
    }

    #[test]
    fn flash_ring_bounds() {
        assert_eq!(CAL.offset(0) % PAGE, 0);
        assert_eq!(CAL.offset(CAL.slots - 1) + 16, LOG.base);
        assert_eq!(LOG.offset(SLOTS - 1) + 16, 2048 * 1024);
    }
}
