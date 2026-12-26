//! # `config`
//!
//! Cấu hình DSP tập trung & lỗi lõi (`00-master-plan.md` §5, `07` §2).
//!
//! - **Crate:** `keylume-core`
//! - **LOC target:** ~80–180 dòng
//! - **Real-time safe:** `Yes` (chỉ Copy/đọc trường)

// === 1. IMPORTS =============================================================
use std::fmt;

// === 2. CONSTANTS & DEFAULTS ================================================
/// Tần số lấy mẫu mặc định (Hz).
pub const DEFAULT_SAMPLE_RATE: u32 = 48_000;
/// Ngưỡng noise gate mặc định (dBFS).
pub const DEFAULT_NOISE_GATE_DB: f32 = -45.0;
/// Độ tin cậy tối thiểu mặc định của `f0`.
pub const DEFAULT_CLARITY_MIN: f32 = 0.70;
/// Tần số cắt High-Pass mặc định, thấp hơn `A0 (27.5 Hz)` (`00-master-plan.md` §5).
pub const DEFAULT_HIGH_PASS_HZ: f32 = 25.0;
/// Kích thước cửa sổ phân tích mặc định.
pub const DEFAULT_WINDOW_SIZE: usize = 2048;
/// Bước trượt frame mặc định.
pub const DEFAULT_HOP_SIZE: usize = 512;
/// Số frame liên tiếp giữ ổn định trước khi chuyển nốt (debounce).
pub const DEFAULT_DEBOUNCE_FRAMES: u8 = 3;
/// Ngưỡng spectral flux tương đối để phát hiện onset (tách nốt mới khỏi tiếng ngân).
pub const DEFAULT_ONSET_FLUX_MIN: f32 = 0.06;
/// Tỉ lệ điểm HPS để chấp nhận nốt dưới (f0/2), chống nhảy quãng 8 (`R1`).
pub const DEFAULT_HPS_OCTAVE_RATIO: f32 = 1.25;

// === 3. PUBLIC TYPES & ERRORS ===============================================
/// Lỗi có thể phát sinh trong `keylume-core`.
#[derive(Debug, Clone, PartialEq)]
pub enum CoreError {
    /// Giá trị MIDI nằm ngoài `[0, 127]`.
    InvalidMidi(u16),
    /// Tần số không hữu hạn hoặc <= 0.
    InvalidFrequency(f32),
    /// Cấu hình DSP không hợp lệ.
    InvalidConfig(&'static str),
}

impl fmt::Display for CoreError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidMidi(v) => write!(f, "midi out of range [0..=127]: {v}"),
            Self::InvalidFrequency(v) => write!(f, "frequency must be finite and > 0: {v}"),
            Self::InvalidConfig(msg) => write!(f, "invalid DSP config: {msg}"),
        }
    }
}

impl std::error::Error for CoreError {}

/// Mọi tham số nhạy cảm của DSP piano cơ; không hard-code trong thuật toán
/// (`00-master-plan.md` §5 lưu ý cuối bảng).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct DspConfig {
    /// Tần số lấy mẫu đầu vào (Hz).
    pub sample_rate: u32,
    /// Ngưỡng RMS mở cổng âm thanh (dBFS).
    pub noise_gate_db: f32,
    /// Độ tin cậy tối thiểu của `f0` (`[0..1]`).
    pub clarity_min: f32,
    /// Chuẩn cao độ tham chiếu A4 (Hz).
    pub a4_hz: f32,
    /// Tần số cắt bộ lọc cao tần (Hz).
    pub high_pass_hz: f32,
    /// Kích thước cửa sổ phân tích (samples).
    pub window_size: usize,
    /// Bước trượt giữa hai frame liên tiếp (samples).
    pub hop_size: usize,
    /// Số frame ổn định liên tiếp trước khi đổi nốt.
    pub debounce_frames: u8,
    /// Ngưỡng spectral flux tương đối để báo onset.
    pub onset_flux_min: f32,
    /// Tỉ lệ HPS tối thiểu để chọn nốt gốc thấp hơn một quãng 8.
    pub hps_octave_ratio: f32,
}

impl Default for DspConfig {
    fn default() -> Self {
        Self {
            sample_rate: DEFAULT_SAMPLE_RATE,
            noise_gate_db: DEFAULT_NOISE_GATE_DB,
            clarity_min: DEFAULT_CLARITY_MIN,
            a4_hz: crate::DEFAULT_A4_HZ,
            high_pass_hz: DEFAULT_HIGH_PASS_HZ,
            window_size: DEFAULT_WINDOW_SIZE,
            hop_size: DEFAULT_HOP_SIZE,
            debounce_frames: DEFAULT_DEBOUNCE_FRAMES,
            onset_flux_min: DEFAULT_ONSET_FLUX_MIN,
            hps_octave_ratio: DEFAULT_HPS_OCTAVE_RATIO,
        }
    }
}

// === 4. PUBLIC API ==========================================================
impl DspConfig {
    /// Kiểm tra ràng buộc trước khi truyền vào engine DSP.
    pub fn validate(&self) -> Result<(), CoreError> {
        if self.sample_rate == 0 {
            return Err(CoreError::InvalidConfig("sample_rate must be > 0"));
        }
        if !(430.0..=450.0).contains(&self.a4_hz) {
            return Err(CoreError::InvalidConfig("a4_hz must be in [430, 450]"));
        }
        if !(0.0..=1.0).contains(&self.clarity_min) {
            return Err(CoreError::InvalidConfig("clarity_min must be in [0, 1]"));
        }
        if !(-120.0..0.0).contains(&self.noise_gate_db) {
            return Err(CoreError::InvalidConfig(
                "noise_gate_db must be in [-120, 0)",
            ));
        }
        if self.window_size == 0 || self.hop_size == 0 || self.hop_size > self.window_size {
            return Err(CoreError::InvalidConfig(
                "require 0 < hop_size <= window_size",
            ));
        }
        if self.high_pass_hz < 0.0 || self.high_pass_hz >= self.a4_hz / 2.0 {
            return Err(CoreError::InvalidConfig("high_pass_hz out of range"));
        }
        if !(0.0..=1.0).contains(&self.onset_flux_min) {
            return Err(CoreError::InvalidConfig("onset_flux_min must be in [0, 1]"));
        }
        if self.hps_octave_ratio <= 1.0 {
            return Err(CoreError::InvalidConfig("hps_octave_ratio must be > 1"));
        }
        Ok(())
    }
}

// === 5. UNIT TESTS ==========================================================
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn default_config_is_valid() {
        assert!(DspConfig::default().validate().is_ok());
    }

    #[test]
    fn rejects_invalid_a4_and_window() {
        let cfg = DspConfig {
            a4_hz: 600.0,
            ..Default::default()
        };
        assert!(cfg.validate().is_err());
        let cfg = DspConfig {
            hop_size: 4096,
            ..Default::default()
        };
        assert!(cfg.validate().is_err());
    }

    #[test]
    fn error_display_is_readable() {
        assert_eq!(
            CoreError::InvalidMidi(200).to_string(),
            "midi out of range [0..=127]: 200"
        );
    }
}
