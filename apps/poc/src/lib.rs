//! # `keylume_poc`
//!
//! Phase 0 POC: giải mã WAV (`symphonia`), đọc MIDI (`midly`) và nhận diện
//! đơn âm piano cơ qua `keylume-dsp` (`00-master-plan.md` §6).
//!
//! - **Crate:** `keylume-poc`
//! - **LOC target:** ~100–350 dòng / module
//! - **Real-time safe:** `No` (CLI/offline POC; không dùng trong audio callback)

// === 1. MODULES & RE-EXPORTS ================================================
pub mod midi;
pub mod pitch;
pub mod wav;

#[cfg(not(target_arch = "wasm32"))]
pub mod mic;

use std::fmt;

// === 2. PUBLIC TYPES & ERRORS ===============================================
/// Lỗi của CLI/POC Phase 0.
#[derive(Debug)]
pub enum PocError {
    /// Lỗi I/O đọc/ghi file.
    Io(std::io::Error),
    /// Lỗi giải mã WAV hoặc MIDI.
    Decode(String),
    /// Tham số dòng lệnh không hợp lệ.
    Usage(String),
}

impl fmt::Display for PocError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Io(err) => write!(f, "I/O error: {err}"),
            Self::Decode(msg) => write!(f, "decode error: {msg}"),
            Self::Usage(msg) => write!(f, "usage error: {msg}"),
        }
    }
}

impl std::error::Error for PocError {}

impl From<std::io::Error> for PocError {
    fn from(err: std::io::Error) -> Self {
        Self::Io(err)
    }
}
