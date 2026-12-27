//! # `keylume_dsp`
//!
//! Pipeline DSP piano cơ: High-Pass → Noise Gate → Hann FFT (Onset/HPS) →
//! MPM / McLeod → kiểm tra hài âm bậc 2 chống nhảy quãng 8
//! (`00-master-plan.md` §5, `docs/dev/02-algorithms-and-dsp-spec.md`).
//!
//! - **Crate:** `keylume-dsp`
//! - **LOC target:** ~250–450 dòng / module
//! - **Real-time safe:** Chạy trên DSP worker (không phải audio callback):
//!   `AlgoEngine` cấp phát buffer làm việc 1 lần ở `new()`, không Mutex/I/O;
//!   thư viện `pitch-detection` có thể cấp phát FFT planner nội bộ mỗi frame.

// === 1. MODULES & RE-EXPORTS ================================================
mod engine;
mod pitch;
mod preprocess;

pub use engine::{AlgoEngine, DspError};
pub use keylume_core::DspConfig;
pub use pitch::{PitchEstimate, SpectralAnalyzer};
pub use preprocess::PreprocessState;
