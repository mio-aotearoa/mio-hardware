#![no_std]

pub const LIMIT: i16 = 1500;
pub const CLEAR: i16 = 1300;
pub const WARN: i16 = 1000;
pub const BASE: u32 = 96 * 1024;
pub const PAGE: u32 = 2048;
pub const SLOTS: u32 = 2048;

/// A ring of 16-byte records in flash. A page is erased only when the ring
/// reaches its first slot, so the newest older record always survives.
#[derive(Clone, Copy)]
pub struct Ring {
    pub base: u32,
    pub slots: u32,
}

/// The measurement log, in the last 32 kB of flash.
pub const LOG: Ring = Ring {
    base: BASE,
    slots: SLOTS,
};
/// O2 calibrations, in the two pages below the log.
pub const CAL: Ring = Ring {
    base: BASE - 2 * PAGE,
    slots: 2 * PAGE / 16,
};

impl Ring {
    pub fn offset(&self, seq: u32) -> u32 {
        self.base + (seq % self.slots) * 16
    }
}

/// One colour of the RGB LED, 0 = off and 255 = full brightness.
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
    /// Dim blue marks "no reading yet" without looking like an alarm.
    pub const IDLE: Rgb = Rgb { r: 0, g: 0, b: 12 };
}

/// LED colour for a CO2 reading. `None` means no valid reading yet.
pub fn colour(ppm: Option<i16>) -> Rgb {
    match ppm {
        None => Rgb::IDLE,
        Some(x) if x >= LIMIT => Rgb::RED,
        Some(x) if x >= WARN => Rgb::AMBER,
        Some(_) => Rgb::GREEN,
    }
}

/// Effective LED colour, keeping red while the alarm is latched even across a
/// single missed sensor read.
pub fn led_colour(ppm: Option<i16>, alarm_high: bool) -> Rgb {
    if alarm_high {
        Rgb::RED
    } else {
        colour(ppm)
    }
}

/// Next flash log sequence number given the last valid sequence found on boot.
/// Returns 0 on empty flash so the first write starts on a page boundary.
pub fn next_sequence(last: Option<u32>) -> u32 {
    match last {
        None => 0,
        Some(seq) => seq.wrapping_add(1),
    }
}

/// Buzzer gate. The alarm beeps at 1 Hz: 200 ms on, 800 ms off.
pub fn beep(alarm: bool, millis: u64) -> bool {
    alarm && millis % 1000 < 200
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

fn crc(bytes: &[u8]) -> u8 {
    let mut c = 255;
    for b in bytes {
        c ^= *b;
        for _ in 0..8 {
            c = if c & 128 != 0 {
                (c << 1) ^ 0x31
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
        if crc(&w[..2]) != w[2] {
            return None;
        }
        *dst = u16::from_be_bytes([w[0], w[1]]);
    }
    Some(words)
}

/// CO2 in ppm from the STCC4 `read_measurement` (`0xEC05`) words.
/// Raw word 0 is signed `int16` ppm; unready or failed reads NACK on I2C or
/// fail the per-word CRC-8 check in `decode`. Word 3 is the 16-bit sensor
/// status (normal = `0x0000`; Byte 10 bit 6 / `0x0040` = testing mode).
pub fn co2(words: &[u16; 4]) -> i16 {
    words[0] as i16
}

/// True when the STCC4 `read_measurement` status word reports testing mode
/// (2nd most significant bit of Byte 10, i.e. bit 6 / `0x0040`).
pub fn testing_mode(words: &[u16; 4]) -> bool {
    words[3] & 0x0040 != 0
}

/// Temperature in 0.01 degC from the STCC4 `read_measurement` words (word 1,
/// T = -45 + 175 * raw / 65535).
pub fn temperature(words: &[u16; 4]) -> i16 {
    (-4500 + (i32::from(words[1]) * 17500 + 32767) / 65535) as i16
}

/// O2 cell reading in air, in 0.01 % vol., at -40, -30 .. +50 degC. Average
/// line of the ES1-O2-25-01 datasheet V1.4 temperature curve, page 3.
const O2_CURVE: [i32; 10] = [1330, 1471, 1645, 1787, 1898, 2001, 2071, 2134, 2181, 2229];
/// The same curve at 25 degC, where the datasheet gives the sensitivity.
const O2_CURVE_25C: i32 = 2103;
/// At or below this ADC code the O2 amplifier is against its bottom rail.
const O2_ADC_MIN: u16 = 20;

/// O2 in 0.01 % vol., corrected to 25 degC, from the averaged ADC code and
/// the temperature in 0.01 degC. `None` when the amplifier is saturated.
///
/// Uses the nominal 0.23 nA/ppm. The datasheet tolerance is +/- 0.04 nA/ppm,
/// so apply the cell's calibration with `calibrated`. The amplifier output is
/// VDD / 2 - I * 20 kOhm and the ADC reference is the same 3.3 V rail.
pub fn oxygen(adc: u16, temp: i16) -> Option<i16> {
    if adc <= O2_ADC_MIN {
        return None;
    }
    // (4095 - 2 * adc) / 2 / 4095 * 3.3 V / 20 kOhm / 23 nA per 0.01 % vol.
    let raw = (4095 - 2 * i32::from(adc)) * 33_000 / 37_674;
    let t = i32::from(temp).clamp(-4000, 5000) + 4000;
    let i = ((t / 1000) as usize).min(O2_CURVE.len() - 2);
    let curve = O2_CURVE[i] + (O2_CURVE[i + 1] - O2_CURVE[i]) * (t - i as i32 * 1000) / 1000;
    Some((raw * O2_CURVE_25C / curve) as i16)
}

/// Prints a value held in hundredths as a decimal number.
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
    r[15] = crc(&r[..15]);
    r
}

pub fn sequence(r: &[u8; 16]) -> Option<u32> {
    if r[14] & 0xfe != 0xa4 || crc(&r[..15]) != r[15] {
        return None;
    }
    Some(u32::from_le_bytes(r[..4].try_into().unwrap()))
}

/// Span gain in 1/10000 for a cell of nominal sensitivity.
pub const GAIN_ONE: u16 = 10_000;
/// Accepted gains. New cells need 0.85 to 1.21 (0.27 to 0.19 nA/ppm); the
/// rest allows for ageing (< 5 % a year) and amplifier offset.
pub const GAIN_MIN: u16 = 7_000;
pub const GAIN_MAX: u16 = 16_000;
/// O2 in fresh air, in 0.01 % vol.
pub const AIR: i16 = 2090;
/// Accepted calibration gas, in 0.01 % vol. A lower one would magnify offset.
pub const GAS_MIN: i16 = 1000;
pub const GAS_MAX: i16 = 2500;

/// Apply the span gain to a nominal `oxygen` reading.
pub fn calibrated(o2: i16, gain: u16) -> i16 {
    (i32::from(o2) * i32::from(gain) / i32::from(GAIN_ONE)) as i16
}

/// The gain held in a `CAL` record, if the record is valid.
pub fn stored_gain(r: &[u8; 16]) -> Option<u16> {
    sequence(r)?;
    let gain = u16::from_le_bytes([r[4], r[5]]);
    (GAIN_MIN..=GAIN_MAX).contains(&gain).then_some(gain)
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Command {
    /// `(cal)`: show the calibration.
    Show,
    /// `(cal air)` or `(cal 20.5)`: calibrate to this O2 level, in 0.01 % vol.
    Calibrate(i16),
    /// `(cal reset)`: go back to the nominal sensitivity.
    Reset,
    /// `(dfu)`: reboot into the STM32 USB DFU bootloader.
    Dfu,
    /// Any other `(cal ...` line.
    Invalid,
}

/// Parse one line from the host, holding one S-expression. Lines that are not
/// a `(cal ...` or `(dfu)` list give `None`, so echoed output and modem probes
/// stay unanswered.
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

/// Parse `20`, `20.9` or `20.95` into hundredths.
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

/// Collects USB bytes into lines. A line that is too long is dropped whole.
#[derive(Default)]
pub struct LineReader {
    bytes: [u8; 32],
    len: usize,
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
    /// Too few valid O2 and temperature readings.
    NoReading,
    /// The readings moved by more than `Calibration::SPREAD`.
    Unstable,
    /// The gain would be outside `GAIN_MIN..=GAIN_MAX`.
    OutOfRange,
    /// The cell has not been powered for long enough.
    WarmingUp,
    /// The new gain could not be saved.
    FlashWrite,
    /// The command was not understood.
    BadCommand,
}

/// Answer to a `Command`, printed as an S-expression. The lists are named
/// `calibration` and `bootloader`, not `cal` or `dfu`, so a host that echoes
/// them does not send a command.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Reply {
    Started,
    Running,
    Gain(u16),
    Bootloader,
    Error(CalError),
}

impl core::fmt::Display for Reply {
    fn fmt(&self, f: &mut core::fmt::Formatter<'_>) -> core::fmt::Result {
        let error = match self {
            Reply::Started => return f.write_str("(calibration (status started))"),
            Reply::Running => return f.write_str("(calibration (status running))"),
            Reply::Gain(g) => {
                return write!(f, "(calibration (gain {}.{:04}))", g / 10_000, g % 10_000)
            }
            Reply::Bootloader => return f.write_str("(bootloader (status entering))"),
            Reply::Error(error) => match error {
                CalError::NoReading => "no-reading",
                CalError::Unstable => "not-steady",
                CalError::OutOfRange => "out-of-range",
                CalError::WarmingUp => "warming-up",
                CalError::FlashWrite => "flash-write",
                CalError::BadCommand => "bad-command",
            },
        };
        write!(f, "(calibration (error {error}))")
    }
}

/// One set of measurements, printed as an S-expression. Unknown values are
/// left out.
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

/// Room for the longest line, with its `\r\n`.
pub const LINE_MAX: usize = 128;

/// A running span calibration, fed one nominal `oxygen` reading a second.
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
    /// Largest allowed change during the calibration, in 0.01 % vol.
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

    /// Returns the new gain or an error once finished, `None` until then.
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

    #[test]
    fn temperature_word() {
        assert_eq!(temperature(&[0, 0, 0, 0]), -4500);
        assert_eq!(temperature(&[0, 65535, 0, 0]), 13000);
        assert_eq!(temperature(&[0, 26214, 0, 0]), 2500);
    }
    /// ADC code for a cell current in nA, from the circuit equation.
    fn code(na: f64) -> u16 {
        ((1.65 - na * 1e-9 * 20e3) / 3.3 * 4095.0).round() as u16
    }
    #[test]
    fn oxygen_scale() {
        for percent in [0.0, 5.0, 10.0, 20.9, 25.0] {
            let o2 = oxygen(code(percent * 1e4 * 0.23), 2500).unwrap();
            assert!(
                (f64::from(o2) - percent * 100.0).abs() <= 3.0,
                "{percent} {o2}"
            );
        }
        assert_eq!(oxygen(0, 2500), None);
        assert_eq!(oxygen(O2_ADC_MIN, 2500), None);
        // Full ADC and temperature range must not overflow.
        for adc in O2_ADC_MIN + 1..=4095 {
            for t in [i16::MIN, -4000, 0, 4999, 5000, i16::MAX] {
                oxygen(adc, t).unwrap();
            }
        }
    }
    #[test]
    fn oxygen_temperature() {
        // Air must read the same at every temperature once corrected.
        for (i, reading) in O2_CURVE.iter().enumerate() {
            let na = f64::from(*reading) * 100.0 * 0.23;
            let o2 = oxygen(code(na), i as i16 * 1000 - 4000).unwrap();
            assert!((o2 - O2_CURVE_25C as i16).abs() <= 4, "{i} {o2}");
        }
    }
    fn calibrate(gas: i16, readings: &[Option<i16>]) -> Option<Result<u16, CalError>> {
        let mut c = Calibration::new(gas);
        readings.iter().find_map(|r| c.update(*r))
    }
    #[test]
    fn calibration_corrects_cell() {
        // Every cell in the datasheet tolerance reads right after `cal air`,
        // also at another temperature and O2 level.
        for sens in [0.19, 0.21, 0.23, 0.25, 0.27] {
            let at = |percent: f64, i: usize| {
                let curve = f64::from(O2_CURVE[i]) / f64::from(O2_CURVE_25C);
                oxygen(code(percent * 1e4 * sens * curve), i as i16 * 1000 - 4000).unwrap()
            };
            let gain = calibrate(AIR, &[Some(at(20.9, 7)); 30]).unwrap().unwrap();
            assert!(
                (f64::from(gain) - 2300.0 / sens).abs() < 30.0,
                "{sens} {gain}"
            );
            for (percent, i) in [(20.9, 7), (20.9, 5), (20.9, 9), (15.0, 6), (10.0, 8)] {
                let o2 = calibrated(at(percent, i), gain);
                assert!(
                    (f64::from(o2) - percent * 100.0).abs() < 8.0,
                    "{sens} {percent} {o2}"
                );
            }
        }
    }
    #[test]
    fn calibration_rejects() {
        use CalError::*;
        assert_eq!(calibrate(AIR, &[Some(2090); 29]), None);
        assert_eq!(calibrate(AIR, &[Some(2090); 30]), Some(Ok(GAIN_ONE)));
        assert_eq!(calibrate(AIR, &[None; 60]), Some(Err(NoReading)));
        // Missed reads are skipped while there is time left.
        let mut gaps = [Some(2090); 45];
        gaps[..15].fill(None);
        assert_eq!(calibrate(AIR, &gaps), Some(Ok(GAIN_ONE)));
        let mut step = [Some(2090); 30];
        step[29] = Some(2090 - Calibration::SPREAD - 1);
        assert_eq!(calibrate(AIR, &step), Some(Err(Unstable)));
        // No cell fitted, reversed current, dead cell, far too sensitive.
        for reading in [0, -2090, 5, 1200, 3100] {
            assert_eq!(calibrate(AIR, &[Some(reading); 30]), Some(Err(OutOfRange)));
        }
        // The largest reading and gain still fit.
        assert_eq!(calibrated(5600, GAIN_MAX), 8960);
    }
    fn run(text: &str) -> std::vec::Vec<Command> {
        let mut reader = LineReader::default();
        text.bytes().filter_map(|b| reader.push(b)).collect()
    }
    #[test]
    fn commands() {
        use Command::*;
        assert_eq!(run("(cal)\r\n"), [Show]);
        assert_eq!(
            run("(cal air)\n ( cal  20.95 ) \n(cal 18)\r"),
            [Calibrate(2090), Calibrate(2095), Calibrate(1800)]
        );
        assert_eq!(run("(cal reset)\n"), [Reset]);
        assert_eq!(run("(dfu)\r\n ( dfu ) \n"), [Dfu, Dfu]);
        assert_eq!(
            run("(dfu 1)\n(dfu\n(dfu))\n(dfux)\n(dfu)(dfu)\n"),
            []
        );
        for bad in [
            "(cal 9.99)",
            "(cal 25.01)",
            "(cal -20)",
            "(cal 20.)",
            "(cal 20.955)",
            "(cal +9)",
            "(cal x)",
            "(cal air 2)",
            "(cal air",
            "(cal",
            "(cal (air))",
            "(cal)(cal)",
            "(cal air))",
            "(cal air) x",
        ] {
            assert_eq!(run(&std::format!("{bad}\n")), [Invalid], "{bad}");
        }
        // Modem probes, other lists, bare words, long and unfinished lines.
        assert_eq!(
            run("AT\r\ncal air\n()\n(\n)\n(calx)\n(other 1)\n\n(cal)"),
            []
        );
        assert_eq!(run("(cal air                            )\n"), []);
        assert_eq!(
            run("xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx(cal air)\n(cal)\n"),
            [Show]
        );
        assert_eq!(LineReader::default().push(0xff), None);
    }
    #[test]
    fn output() {
        let mut r = Reading {
            millis: 61000,
            words: Some([612, 26214, 0, 0]),
            adc: 1452,
            gain: GAIN_ONE,
        };
        assert_eq!(
            r.to_string(),
            "(reading (ms 61000) (co2-ppm 612) (o2-adc 1452) (temp-c 25.00) (o2-percent 10.43))"
        );
        // The example in README.md.
        r.adc = 853;
        let example = r.to_string();
        assert_eq!(
            example,
            "(reading (ms 61000) (co2-ppm 612) (o2-adc 853) (temp-c 25.00) (o2-percent 20.92))"
        );
        assert!(include_str!("../../README.md").contains(&example));
        r.adc = 1452;
        r.gain = 12_000;
        assert!(r.to_string().ends_with("(o2-percent 12.51))"));
        r.adc = 0;
        assert_eq!(
            r.to_string(),
            "(reading (ms 61000) (co2-ppm 612) (o2-adc 0) (temp-c 25.00))"
        );
        r.words = None;
        assert_eq!(r.to_string(), "(reading (ms 61000) (o2-adc 0))");
        assert_eq!(
            Reply::Gain(10_432).to_string(),
            "(calibration (gain 1.0432))"
        );
        assert_eq!(
            Reply::Gain(GAIN_MIN).to_string(),
            "(calibration (gain 0.7000))"
        );

        use CalError::*;
        let mut lines = std::vec![
            Reply::Started.to_string(),
            Reply::Running.to_string(),
            Reply::Gain(GAIN_MAX).to_string(),
            Reply::Bootloader.to_string(),
        ];
        for e in [
            NoReading, Unstable, OutOfRange, WarmingUp, FlashWrite, BadCommand,
        ] {
            lines.push(Reply::Error(e).to_string());
        }
        for adc in [0, 21, 4095] {
            for temp in [0, 65535] {
                let words = Some([0x8000, temp, 0, 0]);
                lines.push(
                    Reading {
                        millis: u64::MAX,
                        words,
                        adc,
                        gain: GAIN_MAX,
                    }
                    .to_string(),
                );
            }
        }
        for line in lines {
            assert!(line.len() + 2 <= LINE_MAX, "{line}");
            // Balanced, and closed only at the very end.
            let mut depth = 0;
            for (i, c) in line.char_indices() {
                depth += match c {
                    '(' => 1,
                    ')' => -1,
                    _ => 0,
                };
                assert_eq!(depth == 0, i == line.len() - 1, "{line}");
            }
            // A host that echoes a line never triggers a command.
            assert_eq!(parse(line.as_bytes()), None, "{line}");
            assert_eq!(run(&std::format!("{line}\r\n")), [], "{line}");
        }
    }
    #[test]
    fn calibration_storage() {
        assert_eq!(CAL.offset(0) % PAGE, 0);
        assert_eq!(CAL.offset(CAL.slots - 1) + 16, LOG.base);
        assert_eq!(stored_gain(&[0xff; 16]), None);
        assert_eq!(
            stored_gain(&record(3, Some([GAIN_MAX + 1, 0, 0, 0]), 0)),
            None
        );
        // Losing power right after any page erase still leaves the last gain.
        let mut mem = [0xffu8; 2 * PAGE as usize];
        let newest = |mem: &[u8]| {
            mem.chunks_exact(16)
                .filter_map(|r| r.try_into().ok())
                .filter_map(|r: &[u8; 16]| Some((sequence(r)?, stored_gain(r)?)))
                .max()
        };
        for seq in 0..1000u32 {
            let at = (CAL.offset(seq) - CAL.base) as usize;
            if at % PAGE as usize == 0 {
                mem[at..at + PAGE as usize].fill(0xff);
                let last = seq.checked_sub(1).map(|s| (s, GAIN_MIN + s as u16));
                assert_eq!(newest(&mem), last);
            }
            let r = record(seq, Some([GAIN_MIN + seq as u16, 0, 0, 0]), 0);
            mem[at..at + 16].copy_from_slice(&r);
            assert_eq!(newest(&mem), Some((seq, GAIN_MIN + seq as u16)));
        }
    }
    #[test]
    fn centi_display() {
        assert_eq!(Centi(2093).to_string(), "20.93");
        assert_eq!(Centi(-5).to_string(), "-0.05");
        assert_eq!(Centi(i16::MIN).to_string(), "-327.68");
    }
    #[test]
    fn threshold() {
        let mut a = Alarm::default();
        for x in [Some(1500), None, Some(1501), Some(1500)] {
            assert!(!a.update(x))
        }
        assert!(a.update(Some(1500)));
        for x in [1800, 1400, 1600, 1300, 1500, 1500] {
            assert!(!a.update(Some(x)))
        }
        assert!(a.update(Some(1500)));
    }
    #[test]
    fn led_colour() {
        assert_eq!(colour(None), Rgb::IDLE);
        assert_eq!(colour(Some(400)), Rgb::GREEN);
        assert_eq!(colour(Some(1000)), Rgb::AMBER);
        assert_eq!(colour(Some(1499)), Rgb::AMBER);
        assert_eq!(colour(Some(1500)), Rgb::RED);
        assert_eq!(super::led_colour(None, true), Rgb::RED);
        assert_eq!(super::led_colour(Some(1400), true), Rgb::RED);
        assert_eq!(super::led_colour(Some(1400), false), Rgb::AMBER);
    }
    #[test]
    fn sequence_progression() {
        assert_eq!(next_sequence(None), 0);
        assert_eq!(LOG.offset(next_sequence(None)) % PAGE, 0);
        assert_eq!(next_sequence(Some(0)), 1);
        assert_eq!(next_sequence(Some(u32::MAX)), 0);
    }
    #[test]
    fn beep_pattern() {
        assert!(!beep(false, 0));
        assert!(beep(true, 0));
        assert!(beep(true, 199));
        assert!(!beep(true, 200));
        assert!(!beep(true, 999));
        assert!(beep(true, 1000));
    }
    #[test]
    fn reading() {
        // Raw word 0 is signed ppm; status word 0x0000 is normal operation.
        assert_eq!(co2(&[812, 2000, 3000, 0]), 812);
        assert!(!testing_mode(&[812, 2000, 3000, 0]));
        // Byte 10 bit 6 (0x0040) marks testing mode (ASC paused); CO2 is still reported.
        assert_eq!(co2(&[812, 2000, 3000, 0x0040]), 812);
        assert!(testing_mode(&[812, 2000, 3000, 0x0040]));
        // Signed negative offset values decode as negative i16 rather than wrapping high.
        assert_eq!(co2(&[(-5i16) as u16, 2000, 3000, 0]), -5);
    }
    #[test]
    fn integrity() {
        assert_eq!(crc(&[0xbe, 0xef]), 0x92);
        let mut r = record(100, Some([1200, 1, 2, 3]), 900);
        assert_eq!(sequence(&r), Some(100));
        r[8..].fill(255);
        assert_eq!(sequence(&r), None);
        assert_eq!(sequence(&[255; 16]), None);
        assert_eq!(LOG.offset(SLOTS), BASE);
        assert_eq!(LOG.offset(SLOTS - 1) + 16, 128 * 1024);
    }

    #[test]
    fn sim_flash_ring_40h_with_power_loss() {
        // Simulate the top 32 kB of STM32C071 flash (16 pages x 2048 B = 2048 slots)
        let mut flash = [0xffu8; (SLOTS * 16) as usize];
        let mut last_seq: Option<u32> = None;

        let scan_last = |mem: &[u8]| -> Option<u32> {
            let mut last: Option<u32> = None;
            for slot in 0..SLOTS {
                let idx = (LOG.offset(slot) - BASE) as usize;
                let buf: &[u8; 16] = mem[idx..idx + 16].try_into().unwrap();
                if let Some(seq) = sequence(buf) {
                    if last.is_none_or(|prev| seq.wrapping_sub(prev) < (u32::MAX / 2)) {
                        last = Some(seq);
                    }
                }
            }
            last
        };

        let write_sim = |mem: &mut [u8], last: &mut Option<u32>, ppm: Option<u16>, adc: u16| {
            let mut seq = next_sequence(*last);
            for _ in 0..SLOTS {
                let at = LOG.offset(seq);
                let idx = (at - BASE) as usize;
                if at % PAGE == 0 {
                    let page_start = idx;
                    mem[page_start..page_start + PAGE as usize].fill(0xff);
                    break;
                }
                if mem[idx..idx + 16].iter().all(|&b| b == 0xff) {
                    break;
                }
                seq = seq.wrapping_add(1);
            }
            let idx = (LOG.offset(seq) - BASE) as usize;
            let words = ppm.map(|p| [p, 25000, 30000, 0]);
            mem[idx..idx + 16].copy_from_slice(&record(seq, words, adc));
            *last = Some(seq);
        };

        // Run 2,400 minutes (40 hours > 34.1-hour wraparound) with periodic simulated resets & dirty slots
        for minute in 0..2400u32 {
            if minute == 500 || minute == 2050 {
                // Simulate an interrupted write leaving a dirty (non-0xFF, bad CRC) slot right after last_seq
                let dirty_seq = next_sequence(last_seq);
                let dirty_idx = (LOG.offset(dirty_seq) - BASE) as usize;
                flash[dirty_idx..dirty_idx + 8].fill(0x00);
                // Reboot: recover last_seq by scanning flash
                last_seq = scan_last(&flash);
            }
            let ppm = if minute % 10 == 0 {
                None
            } else {
                Some(400 + (minute % 1500) as u16)
            };
            write_sim(
                &mut flash,
                &mut last_seq,
                ppm,
                (1380 + (minute % 200)) as u16,
            );
        }

        // Verify the latest sequence matches scan_last and all 16 pages remain intact
        assert_eq!(scan_last(&flash), last_seq);
        assert!(last_seq.unwrap() >= 2400);
    }

    #[test]
    fn sim_co2_alarm_profile() {
        let mut alarm = Alarm::default();
        let mut latched_count = 0u32;

        // 1. Startup (no reading yet) -> IDLE
        assert_eq!(super::led_colour(None, alarm.high), Rgb::IDLE);
        assert!(!beep(alarm.high, 0));

        // 2. Normal 420 ppm -> GREEN, 2-sample transient spike >=1500 ppm does NOT latch
        for &ppm in &[420, 999, 1000, 1550, 1600, 900] {
            alarm.update(Some(ppm));
            assert!(!alarm.high);
        }
        assert_eq!(super::led_colour(Some(900), alarm.high), Rgb::GREEN);

        // 3. Sustained >= 1500 ppm for 3 readings -> latches RED + 200ms/800ms beep
        assert!(!alarm.update(Some(1500)));
        assert!(!alarm.update(Some(1520)));
        assert!(alarm.update(Some(1550)));
        assert!(alarm.high);

        // 4. Brief sensor dropout (None) & dip to 1350 ppm (>1300 CLEAR) keep RED + beep latched
        alarm.update(None);
        assert!(alarm.high);
        assert_eq!(super::led_colour(None, alarm.high), Rgb::RED);
        alarm.update(Some(1350));
        assert!(alarm.high);
        assert_eq!(super::led_colour(Some(1350), alarm.high), Rgb::RED);
        for ms in 0..1000u64 {
            if beep(alarm.high, ms) {
                latched_count += 1;
            }
        }
        assert_eq!(latched_count, 200);

        // 5. Recovery <= 1300 ppm clears alarm -> AMBER (since 1300 >= 1000 WARN)
        alarm.update(Some(1300));
        assert!(!alarm.high);
        assert_eq!(super::led_colour(Some(1300), alarm.high), Rgb::AMBER);
    }
}
