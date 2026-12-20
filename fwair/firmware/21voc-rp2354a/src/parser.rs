//! Parser for the provisional 21VOC UART frame.
//!
//! Frame: header `0x2C`, five big-endian 16-bit fields, and a two's-complement
//! additive checksum in the last byte, so all 12 bytes sum to zero mod 256.

pub const FRAME_SIZE: usize = 12;

const HEADER: u8 = 0x2C;

#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Reading {
    pub tvoc_ug_m3: u16,
    pub hcho_ug_m3: u16,
    pub eco2_ppm: u16,
    pub temperature_tenths_c: i16,
    pub humidity_tenths_percent: u16,
}

pub struct Parser {
    frame: [u8; FRAME_SIZE],
    frame_length: usize,
    pub valid_frames: u32,
    pub invalid_frames: u32,
}

impl Parser {
    pub const fn new() -> Self {
        Self {
            frame: [0; FRAME_SIZE],
            frame_length: 0,
            valid_frames: 0,
            invalid_frames: 0,
        }
    }

    /// Push one received byte. Returns a reading when a valid frame completes.
    pub fn push(&mut self, byte: u8) -> Option<Reading> {
        if self.frame_length == 0 {
            if byte != HEADER {
                return None;
            }
            self.frame[0] = byte;
            self.frame_length = 1;
            return None;
        }

        self.frame[self.frame_length] = byte;
        self.frame_length += 1;

        if self.frame_length < FRAME_SIZE {
            return None;
        }

        if !self.checksum_is_valid() {
            self.invalid_frames = self.invalid_frames.wrapping_add(1);
            self.resynchronize();
            return None;
        }

        let reading = decode_frame(&self.frame);
        self.valid_frames = self.valid_frames.wrapping_add(1);
        self.frame_length = 0;
        Some(reading)
    }

    fn checksum_is_valid(&self) -> bool {
        let mut sum: u8 = 0;
        for byte in self.frame {
            sum = sum.wrapping_add(byte);
        }
        sum == 0
    }

    fn resynchronize(&mut self) {
        let mut next_header = 1;
        while next_header < FRAME_SIZE && self.frame[next_header] != HEADER {
            next_header += 1;
        }

        if next_header == FRAME_SIZE {
            self.frame_length = 0;
            return;
        }

        self.frame_length = FRAME_SIZE - next_header;
        self.frame.copy_within(next_header..FRAME_SIZE, 0);
    }
}

fn read_be_u16(bytes: [u8; 2]) -> u16 {
    u16::from_be_bytes(bytes)
}

fn decode_frame(frame: &[u8; FRAME_SIZE]) -> Reading {
    Reading {
        tvoc_ug_m3: read_be_u16([frame[1], frame[2]]),
        hcho_ug_m3: read_be_u16([frame[3], frame[4]]),
        eco2_ppm: read_be_u16([frame[5], frame[6]]),
        temperature_tenths_c: read_be_u16([frame[7], frame[8]]) as i16,
        humidity_tenths_percent: read_be_u16([frame[9], frame[10]]),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::vec::Vec;

    fn make_frame(reading: Reading) -> [u8; FRAME_SIZE] {
        let mut frame = [0u8; FRAME_SIZE];
        frame[0] = HEADER;
        frame[1..3].copy_from_slice(&reading.tvoc_ug_m3.to_be_bytes());
        frame[3..5].copy_from_slice(&reading.hcho_ug_m3.to_be_bytes());
        frame[5..7].copy_from_slice(&reading.eco2_ppm.to_be_bytes());
        frame[7..9].copy_from_slice(&(reading.temperature_tenths_c as u16).to_be_bytes());
        frame[9..11].copy_from_slice(&reading.humidity_tenths_percent.to_be_bytes());
        let mut sum: u8 = 0;
        for byte in &frame[..11] {
            sum = sum.wrapping_add(*byte);
        }
        frame[11] = sum.wrapping_neg();
        frame
    }

    #[test]
    fn decodes_valid_frame() {
        let expected = Reading {
            tvoc_ug_m3: 123,
            hcho_ug_m3: 45,
            eco2_ppm: 600,
            temperature_tenths_c: -25,
            humidity_tenths_percent: 512,
        };
        let frame = make_frame(expected);
        let mut parser = Parser::new();
        let mut result = None;
        for byte in frame {
            result = parser.push(byte).or(result);
        }
        assert_eq!(result, Some(expected));
        assert_eq!(parser.valid_frames, 1);
        assert_eq!(parser.invalid_frames, 0);
    }

    #[test]
    fn skips_garbage_before_header() {
        let expected = Reading {
            tvoc_ug_m3: 1,
            hcho_ug_m3: 2,
            eco2_ppm: 3,
            temperature_tenths_c: 250,
            humidity_tenths_percent: 400,
        };
        let mut bytes: Vec<u8> = std::vec![0x00, 0xFF, 0x11];
        bytes.extend_from_slice(&make_frame(expected));
        let mut parser = Parser::new();
        let mut result = None;
        for byte in bytes {
            result = parser.push(byte).or(result);
        }
        assert_eq!(result, Some(expected));
    }

    #[test]
    fn bad_checksum_resynchronizes_on_next_header() {
        let first = Reading {
            tvoc_ug_m3: 10,
            hcho_ug_m3: 20,
            eco2_ppm: 30,
            temperature_tenths_c: 200,
            humidity_tenths_percent: 500,
        };
        let second = Reading {
            tvoc_ug_m3: 40,
            hcho_ug_m3: 50,
            eco2_ppm: 60,
            temperature_tenths_c: -5,
            humidity_tenths_percent: 700,
        };

        let mut bad = make_frame(first);
        bad[11] ^= 0x01;
        let good = make_frame(second);

        let mut parser = Parser::new();
        let mut result = None;
        for byte in bad.into_iter().chain(good) {
            result = parser.push(byte).or(result);
        }
        assert_eq!(result, Some(second));
        assert_eq!(parser.invalid_frames, 1);
        assert_eq!(parser.valid_frames, 1);
    }
}
