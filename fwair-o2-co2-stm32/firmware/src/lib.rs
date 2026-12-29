#![no_std]

pub const LIMIT: i16 = 1500;
pub const CLEAR: i16 = 1300;
pub const WARN: i16 = 1000;
pub const BASE: u32 = 96 * 1024;
pub const PAGE: u32 = 2048;
pub const SLOTS: u32 = 2048;

pub fn offset(seq: u32) -> u32 {
    BASE + (seq % SLOTS) * 16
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
    pub const AMBER: Rgb = Rgb { r: 255, g: 96, b: 0 };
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
            c = if c & 128 != 0 { (c << 1) ^ 0x31 } else { c << 1 };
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

/// CO2 in ppm from the STCC4 measurement words. Raw value is already ppm.
pub fn co2(words: &[u16; 4]) -> Option<i16> {
    let raw = words[0] as i16;
    if words[3] & 1 != 0 {
        // Sensor status bit 0 marks a measurement error.
        return None;
    }
    Some(raw)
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

#[cfg(test)]
mod tests {
    use super::*;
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
        assert_eq!(offset(next_sequence(None)) % PAGE, 0);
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
        // Status word 0 means the measurement is valid.
        assert_eq!(co2(&[812, 2000, 3000, 0]), Some(812));
        // Status bit 0 marks an error, so keep the old value.
        assert_eq!(co2(&[812, 2000, 3000, 1]), None);
    }
    #[test]
    fn integrity() {
        assert_eq!(crc(&[0xbe, 0xef]), 0x92);
        let mut r = record(100, Some([1200, 1, 2, 3]), 900);
        assert_eq!(sequence(&r), Some(100));
        r[8..].fill(255);
        assert_eq!(sequence(&r), None);
        assert_eq!(sequence(&[255; 16]), None);
        assert_eq!(offset(SLOTS), BASE);
        assert_eq!(offset(SLOTS - 1) + 16, 128 * 1024);
    }
}
