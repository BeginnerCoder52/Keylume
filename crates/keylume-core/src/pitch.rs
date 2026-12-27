//! # `pitch`
//!
//! Ánh xạ tần số ↔ MIDI ↔ tên nốt & khung cao độ tức thời (`00-master-plan.md` §5).
//!
//! - **Crate:** `keylume-core`
//! - **LOC target:** ~120–220 dòng
//! - **Real-time safe:** `Yes` (không cấp phát heap trong các hàm tính toán)

// === 1. IMPORTS =============================================================
use crate::CoreError;

// === 2. CONSTANTS & DEFAULTS ================================================
/// Giá trị mặc định chuẩn cho tần số tham chiếu A4 (Hz).
pub const DEFAULT_A4_HZ: f32 = 440.0;
/// MIDI tối thiểu (`C-1`).
pub const MIN_MIDI_NOTE: u8 = 0;
/// MIDI tối đa (`G9`).
pub const MAX_MIDI_NOTE: u8 = 127;

const NOTE_NAMES: [&str; 12] = [
    "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B",
];

// === 3. PUBLIC TYPES & ERRORS ===============================================
/// Một nốt nhạc định danh bằng số MIDI `0..=127`.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct Note {
    /// Số MIDI nguyên `0..=127` (`C4 = 60`, `A4 = 69`).
    pub midi: u8,
}

/// Khung kết quả nhận diện cao độ tại một thời điểm (`PitchFrame` trong §3).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct PitchFrame {
    /// Tần số gốc ước lượng (Hz).
    pub freq_hz: f32,
    /// Giá trị MIDI liên tục (có thể lệch cents).
    pub midi: f32,
    /// Độ lệch so với nốt MIDI gần nhất (cents, `[-50, 50]`).
    pub cents: f32,
    /// Độ tin cậy `[0..1]` của `f0`.
    pub clarity: f32,
    /// Mức RMS của frame (dBFS).
    pub rms_db: f32,
    /// Thời điểm tương đối (ms).
    pub timestamp_ms: u64,
}

// === 4. PUBLIC API ==========================================================
/// Chuyển tần số (Hz) sang số MIDI liên tục: `69 + 12 * log2(f / f_A4)`.
pub fn hz_to_midi(freq_hz: f32, a4_hz: f32) -> Result<f32, CoreError> {
    if !freq_hz.is_finite() || freq_hz <= 0.0 {
        return Err(CoreError::InvalidFrequency(freq_hz));
    }
    if !a4_hz.is_finite() || a4_hz <= 0.0 {
        return Err(CoreError::InvalidFrequency(a4_hz));
    }
    Ok(69.0 + 12.0 * (freq_hz / a4_hz).log2())
}

/// Chuyển số MIDI liên tục sang tần số (Hz).
pub fn midi_to_hz(midi: f32, a4_hz: f32) -> Result<f32, CoreError> {
    if !midi.is_finite() {
        return Err(CoreError::InvalidFrequency(midi));
    }
    if !a4_hz.is_finite() || a4_hz <= 0.0 {
        return Err(CoreError::InvalidFrequency(a4_hz));
    }
    Ok(a4_hz * 2.0_f32.powf((midi - 69.0) / 12.0))
}

/// Độ lệch cents so với nốt MIDI nguyên gần nhất.
pub fn cents_deviation(midi_float: f32) -> f32 {
    100.0 * (midi_float - midi_float.round())
}

impl Note {
    /// Tạo nốt từ số MIDI, kiểm tra biên `[0, 127]`.
    pub fn from_midi(midi: u8) -> Result<Self, CoreError> {
        if midi > MAX_MIDI_NOTE {
            return Err(CoreError::InvalidMidi(u16::from(midi)));
        }
        Ok(Self { midi })
    }

    /// Tạo nốt gần nhất từ tần số đo được với chuẩn `a4_hz`.
    pub fn from_hz(freq_hz: f32, a4_hz: f32) -> Result<Self, CoreError> {
        let midi_float = hz_to_midi(freq_hz, a4_hz)?;
        let rounded = midi_float.round();
        if !(f32::from(MIN_MIDI_NOTE)..=f32::from(MAX_MIDI_NOTE)).contains(&rounded) {
            return Err(CoreError::InvalidMidi(rounded as u16));
        }
        Ok(Self {
            midi: rounded as u8,
        })
    }

    /// Tên nốt kiểu khoa học (`C4`, `A#3`, ...). Cấp phát `String` — chỉ cho UI.
    pub fn name(&self) -> String {
        let pitch_class = usize::from(self.midi % 12);
        let octave = i32::from(self.midi) / 12 - 1;
        format!("{}{}", NOTE_NAMES[pitch_class], octave)
    }

    /// Lớp cao độ `0..=11` (`C = 0`).
    pub fn pitch_class(&self) -> u8 {
        self.midi % 12
    }

    /// Tần số lý thuyết (Hz) của nốt theo chuẩn `a4_hz`.
    pub fn frequency_hz(&self, a4_hz: f32) -> Result<f32, CoreError> {
        midi_to_hz(f32::from(self.midi), a4_hz)
    }
}

impl PitchFrame {
    /// Nốt MIDI gần nhất nếu `clarity` đạt ngưỡng tối thiểu.
    pub fn note(&self, clarity_min: f32) -> Option<Note> {
        (self.clarity >= clarity_min).then(|| Note {
            midi: self.midi.round() as u8,
        })
    }
}

// === 5. INTERNAL HELPERS ====================================================
// Công thức nằm trực tiếp trong public API để tránh tầng gọi không cần thiết.

// === 6. UNIT TESTS ==========================================================
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn maps_a4_reference_to_midi_69() {
        assert!((hz_to_midi(440.0, 440.0).unwrap() - 69.0).abs() < 1e-4);
        assert!((hz_to_midi(442.0, 442.0).unwrap() - 69.0).abs() < 1e-4);
    }

    #[test]
    fn maps_c4_and_c3_to_correct_note_names() {
        assert_eq!(Note::from_hz(261.625_6, 440.0).unwrap().name(), "C4");
        assert_eq!(Note::from_hz(130.812_8, 440.0).unwrap().name(), "C3");
        assert_eq!(Note::from_midi(60).unwrap().pitch_class(), 0);
    }

    #[test]
    fn rejects_non_positive_frequency() {
        assert!(hz_to_midi(0.0, 440.0).is_err());
        assert!(hz_to_midi(f32::NAN, 440.0).is_err());
    }

    #[test]
    fn cents_deviation_is_signed_and_within_half_semitone() {
        assert!((cents_deviation(60.25) - 25.0).abs() < 1e-4);
        assert!((cents_deviation(59.75) + 25.0).abs() < 1e-4);
    }

    #[test]
    fn pitch_frame_gate_uses_clarity() {
        let frame = PitchFrame {
            freq_hz: 261.63,
            midi: 60.0,
            cents: 0.0,
            clarity: 0.65,
            rms_db: -20.0,
            timestamp_ms: 0,
        };
        assert!(frame.note(0.70).is_none());
        assert_eq!(frame.note(0.60).unwrap().name(), "C4");
    }
}
