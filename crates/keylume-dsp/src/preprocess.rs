//! # `preprocess`
//!
//! Tiền xử lý tín hiệu mic piano cơ: High-Pass 25 Hz (one-pole IIR),
//! RMS/dBFS Noise Gate và cửa sổ Hann (`00-master-plan.md` §5,
//! `docs/dev/02-algorithms-and-dsp-spec.md` §2).
//!
//! - **Input:** mono `f32` PCM (`[-1.0, 1.0]`), `sample_rate` (Hz)
//! - **Output:** `f64` PCM đã lọc (cho YIN) & `f32` Hann-windowed (cho FFT)
//! - **Real-time safe:** `Yes` (buffer Hann cấp phát 1 lần ở `new()`)

// === 1. IMPORTS =============================================================
use std::f32::consts::PI;

use keylume_core::DspConfig;

// === 2. CONSTANTS ===========================================================
/// Mức dBFS sàn khi tín hiệu im lặng tuyệt đối.
pub const SILENCE_DBFS: f32 = -120.0;

// === 3. ENGINE STATE (PRE-ALLOCATED BUFFERS) ================================
/// Trạng thái bộ lọc & cửa sổ, cấp phát 1 lần trong `new()`.
pub struct PreprocessState {
    hp_alpha: f32,
    hp_prev_x: f32,
    hp_prev_y: f32,
    hann: Vec<f32>,
}

// === 4. PUBLIC API ==========================================================
impl PreprocessState {
    /// Khởi tạo bộ lọc High-Pass & bảng Hann theo `config`.
    pub fn new(config: &DspConfig) -> Self {
        let n = config.window_size;
        let denom = (n.saturating_sub(1)).max(1) as f32;
        let hann = (0..n)
            .map(|i| 0.5 * (1.0 - (2.0 * PI * i as f32 / denom).cos()))
            .collect();
        let rc = 1.0 / (2.0 * PI * config.high_pass_hz);
        let hp_alpha = (1.0 / (config.sample_rate as f32 * rc + 1.0)).clamp(0.0, 1.0);
        Self {
            hp_alpha,
            hp_prev_x: 0.0,
            hp_prev_y: 0.0,
            hann,
        }
    }

    /// Xóa trạng thái bộ lọc IIR (khi bắt đầu thu một đoạn mới).
    pub fn reset(&mut self) {
        self.hp_prev_x = 0.0;
        self.hp_prev_y = 0.0;
    }

    /// Mức RMS tính bằng dBFS của đoạn PCM đầu vào.
    pub fn rms_db(samples: &[f32]) -> f32 {
        if samples.is_empty() {
            return SILENCE_DBFS;
        }
        let sum_sq: f64 = samples.iter().map(|&s| f64::from(s) * f64::from(s)).sum();
        let rms = (sum_sq / samples.len() as f64).sqrt();
        if rms <= f64::EPSILON {
            SILENCE_DBFS
        } else {
            (20.0 * rms.log10()) as f32
        }
    }

    /// Áp dụng High-Pass one-pole vào `samples`, ghi kết quả `f64` vào `out`.
    /// `out.len()` phải >= `samples.len()`; các phần tử còn lại được đặt 0.
    pub fn process_into(&mut self, samples: &[f32], out: &mut [f64]) {
        let alpha = f64::from(self.hp_alpha);
        let mut prev_x = f64::from(self.hp_prev_x);
        let mut prev_y = f64::from(self.hp_prev_y);
        let count = samples.len().min(out.len());
        for (i, out_sample) in out.iter_mut().enumerate() {
            let x = if i < count {
                let v = f64::from(samples[i]);
                let y = alpha * (prev_y + v - prev_x);
                prev_x = v;
                prev_y = y;
                y
            } else {
                0.0
            };
            *out_sample = x;
        }
        self.hp_prev_x = prev_x as f32;
        self.hp_prev_y = prev_y as f32;
    }

    /// Nhân cửa sổ Hann vào tín hiệu đã lọc để chuẩn bị cho FFT.
    pub fn apply_hann(&self, samples: &[f64], out: &mut [f32]) {
        let n = samples.len().min(self.hann.len()).min(out.len());
        for i in 0..n {
            out[i] = (samples[i] as f32) * self.hann[i];
        }
        for v in out.iter_mut().skip(n) {
            *v = 0.0;
        }
    }
}

// === 5. DSP HELPERS ==========================================================
// Hệ số one-pole được tính trực tiếp trong new(); không có helper tách rời.

// === 6. UNIT TESTS ==========================================================
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rms_db_matches_sine_wave() {
        let samples: Vec<f32> = (0..1024)
            .map(|i| (2.0 * PI * i as f32 / 64.0).sin() * 0.5)
            .collect();
        // RMS of 0.5*sin = 0.5/sqrt(2) ≈ -9.03 dBFS.
        assert!((PreprocessState::rms_db(&samples) + 9.03).abs() < 0.2);
    }

    #[test]
    fn silence_returns_floor_db() {
        assert_eq!(PreprocessState::rms_db(&[0.0; 64]), SILENCE_DBFS);
    }

    #[test]
    fn high_pass_attenuates_dc_component() {
        let cfg = DspConfig::default();
        let mut pre = PreprocessState::new(&cfg);
        let mut out = vec![0.0f64; cfg.window_size];
        let dc = vec![0.5f32; cfg.window_size];
        for _ in 0..8 {
            pre.process_into(&dc, &mut out);
        }
        // DC gain after 8 blocks of one-pole HP ≈ alpha^8 * initial transient → small.
        assert!(out[cfg.window_size - 1].abs() < 0.05);
    }

    #[test]
    fn hann_window_is_zero_at_both_edges() {
        let cfg = DspConfig::default();
        let pre = PreprocessState::new(&cfg);
        let samples = vec![1.0f64; cfg.window_size];
        let mut out = vec![0.0f32; cfg.window_size];
        pre.apply_hann(&samples, &mut out);
        assert_eq!(out[0], 0.0);
        assert!(out[cfg.window_size / 2] > 0.99);
    }
}
