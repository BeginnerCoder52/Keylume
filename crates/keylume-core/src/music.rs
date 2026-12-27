//! # `music`
//!
//! Kiểu dữ liệu hợp âm & bản nhạc (`Chord`, `ScoreSnapshot`) theo Master Plan §3.
//!
//! - **Crate:** `keylume-core`
//! - **LOC target:** ~100–200 dòng
//! - **Real-time safe:** `No` (`Vec`/`String` dùng cho phân tích & UI, không trong audio callback)

// === 1. IMPORTS =============================================================
use crate::CoreError;

// === 2. CONSTANTS & DEFAULTS ================================================
/// Số nốt tối đa lưu trong một hợp âm nhận diện được.
pub const MAX_CHORD_NOTES: usize = 8;

// === 3. PUBLIC TYPES & ERRORS ===============================================
/// Chất hợp âm cơ bản (`00-master-plan.md` §1.1, §1.2).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum ChordQuality {
    /// Hợp âm trưởng (`root + 4 + 7`).
    Major,
    /// Hợp âm thứ (`root + 3 + 7`).
    Minor,
    /// Hợp âm 7 át (`root + 4 + 7 + 10`).
    Dominant7,
    /// Hợp âm maj7 (`root + 4 + 7 + 11`).
    Major7,
    /// Hợp âm min7 (`root + 3 + 7 + 10`).
    Minor7,
}

/// Hợp âm nhận diện được từ mic hoặc từ sheet nhạc.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Chord {
    /// Lớp cao độ gốc `0..=11` (`C = 0`).
    pub root: u8,
    /// Chất hợp âm.
    pub quality: ChordQuality,
    /// Các số MIDI cấu thành hợp âm, sắp tăng dần.
    pub notes: Vec<u8>,
    /// Số MIDI thấp nhất (bass) dùng xác định thể đảo.
    pub bass: u8,
}

/// Tay biểu diễn trên Grand Staff (`00-master-plan.md` §0.1).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Hand {
    /// Tay trái (khuông Bass / F clef).
    Left,
    /// Tay phải (khuông Treble / G clef).
    Right,
}

/// Một nốt trong bản nhạc, lưu bằng **ticks** (không trộn với giây — §12.3).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct ScoreNote {
    /// Tick bắt đầu tính từ đầu bản nhạc.
    pub start_tick: u64,
    /// Độ dài tính bằng ticks.
    pub duration_ticks: u64,
    /// Số MIDI `0..=127`.
    pub midi: u8,
    /// Lực đánh `0..=127` từ MIDI velocity.
    pub velocity: u8,
    /// Tay biểu diễn.
    pub hand: Hand,
}

/// Ảnh chụp bản nhạc đã parse, nguồn cho SVG / Falling Notes / Practice.
#[derive(Debug, Clone, PartialEq)]
pub struct ScoreSnapshot {
    /// Tên bản nhạc / tiêu đề track.
    pub title: String,
    /// Nhịp mặc định (BPM).
    pub tempo_bpm: f32,
    /// Số ticks cho một phần tư (PPQ / ticks per quarter).
    pub ticks_per_quarter: u16,
    /// Danh sách nốt đã sắp xếp theo thời gian.
    pub notes: Vec<ScoreNote>,
}

// === 4. PUBLIC API ==========================================================
impl Chord {
    /// Tạo hợp âm, kiểm tra biên & sắp xếp lại danh sách nốt.
    pub fn new(
        root: u8,
        quality: ChordQuality,
        notes: Vec<u8>,
        bass: u8,
    ) -> Result<Self, CoreError> {
        if root > 11 {
            return Err(CoreError::InvalidMidi(u16::from(root)));
        }
        if notes.is_empty() || notes.len() > MAX_CHORD_NOTES {
            return Err(CoreError::InvalidConfig("chord note count out of range"));
        }
        if notes.iter().any(|&m| m > 127) || bass > 127 {
            return Err(CoreError::InvalidMidi(u16::from(
                bass.max(notes.iter().copied().max().unwrap_or(0)),
            )));
        }
        let mut sorted = notes;
        sorted.sort_unstable();
        sorted.dedup();
        Ok(Self {
            root,
            quality,
            notes: sorted,
            bass,
        })
    }

    /// Thể đảo (`0` = nền bản, `1` = đảo 1, `2` = đảo 2) dựa vào nốt bass.
    pub fn inversion(&self) -> usize {
        self.notes
            .iter()
            .position(|&m| m % 12 == self.bass % 12)
            .unwrap_or(0)
    }
}

impl ScoreSnapshot {
    /// Tạo bản nhạc với kiểm tra tối thiểu.
    pub fn new(
        title: impl Into<String>,
        tempo_bpm: f32,
        ticks_per_quarter: u16,
        notes: Vec<ScoreNote>,
    ) -> Result<Self, CoreError> {
        if !tempo_bpm.is_finite() || tempo_bpm <= 0.0 {
            return Err(CoreError::InvalidConfig("tempo_bpm must be finite and > 0"));
        }
        if ticks_per_quarter == 0 {
            return Err(CoreError::InvalidConfig("ticks_per_quarter must be > 0"));
        }
        Ok(Self {
            title: title.into(),
            tempo_bpm,
            ticks_per_quarter,
            notes,
        })
    }
}

// === 5. INTERNAL HELPERS ====================================================
// Không có helper riêng; mọi bất biến nằm trong constructor.

// === 6. UNIT TESTS ==========================================================
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn detects_root_position_and_first_inversion() {
        let c_major = Chord::new(0, ChordQuality::Major, vec![64, 67, 60], 60).unwrap();
        assert_eq!(c_major.inversion(), 0);
        assert_eq!(c_major.notes, vec![60, 64, 67]);

        let inverted = Chord::new(0, ChordQuality::Major, vec![60, 64, 67], 64).unwrap();
        assert_eq!(inverted.inversion(), 1);
    }

    #[test]
    fn rejects_invalid_chord_and_score() {
        assert!(Chord::new(12, ChordQuality::Major, vec![60], 60).is_err());
        assert!(Chord::new(0, ChordQuality::Major, vec![], 60).is_err());
        assert!(ScoreSnapshot::new("Test", 0.0, 480, vec![]).is_err());
    }
}
