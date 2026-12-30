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
/// Uses the nominal 0.23 nA/ppm, so each cell needs a span calibration: the
/// datasheet tolerance is +/- 0.04 nA/ppm. The amplifier output is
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
    #[test]
    fn centi() {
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
        assert_eq!(offset(SLOTS), BASE);
        assert_eq!(offset(SLOTS - 1) + 16, 128 * 1024);
    }

    #[test]
    fn sim_flash_ring_40h_with_power_loss() {
        // Simulate the top 32 kB of STM32C071 flash (16 pages x 2048 B = 2048 slots)
        let mut flash = [0xffu8; (SLOTS * 16) as usize];
        let mut last_seq: Option<u32> = None;

        let scan_last = |mem: &[u8]| -> Option<u32> {
            let mut last: Option<u32> = None;
            for slot in 0..SLOTS {
                let idx = (offset(slot) - BASE) as usize;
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
                let at = offset(seq);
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
            let idx = (offset(seq) - BASE) as usize;
            let words = ppm.map(|p| [p, 25000, 30000, 0]);
            mem[idx..idx + 16].copy_from_slice(&record(seq, words, adc));
            *last = Some(seq);
        };

        // Run 2,400 minutes (40 hours > 34.1-hour wraparound) with periodic simulated resets & dirty slots
        for minute in 0..2400u32 {
            if minute == 500 || minute == 2050 {
                // Simulate an interrupted write leaving a dirty (non-0xFF, bad CRC) slot right after last_seq
                let dirty_seq = next_sequence(last_seq);
                let dirty_idx = (offset(dirty_seq) - BASE) as usize;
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
