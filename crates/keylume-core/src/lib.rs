//! # `keylume_core`
//!
//! Kiểu dữ liệu chung & ánh xạ cao độ của Keylume (Master Plan mục 3, 5).
//!
//! - **Crate:** `keylume-core`
//! - **LOC target:** ~100–300 dòng
//! - **Real-time safe:** `Yes` cho các hàm tính toán số; `name()`/`String` chỉ dùng ở UI

// === 1. MODULES & RE-EXPORTS ================================================
mod config;
mod music;
mod pitch;

pub use config::{CoreError, DspConfig};
pub use music::{Chord, ChordQuality, Hand, ScoreNote, ScoreSnapshot};
pub use pitch::{
    DEFAULT_A4_HZ, MAX_MIDI_NOTE, MIN_MIDI_NOTE, Note, PitchFrame, cents_deviation, hz_to_midi,
    midi_to_hz,
};
