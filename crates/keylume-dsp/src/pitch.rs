//! # `pitch`
//!
//! YIN (CMNDF qua FFT `rustfft`) + Hann-Windowed FFT cho Spectral Flux Onset
//! và HPS / Sub-harmonic Check chống nhảy quãng 8 (`R1`, `00-master-plan.md` §5,
//! `docs/dev/02-algorithms-and-dsp-spec.md` §3–§4).
//!
//! - **Input:** cửa sổ `f32` đã nhân Hann & tín hiệu `f64` đã lọc High-Pass
//! - **Output:** `f0` (Hz), `clarity`, `onset`
//! - **Real-time safe:** `Yes` (FFT plan, scratch & mọi buffer cấp phát 1 lần ở `new()`)

// === 1. IMPORTS =============================================================
use std::sync::Arc;

use keylume_core::DspConfig;
use rustfft::{Fft, FftPlanner, num_complex::Complex};

// === 2. CONSTANTS ===========================================================
/// Số hài âm dùng trong Harmonic Product Spectrum (bậc 1..=4).
const HPS_HARMONICS: usize = 4;
/// Tần số thấp nhất được xét (gần `B1 = 61.74 Hz`, thấp hơn `C2 = 65.41 Hz`).
const MIN_F0_HZ: f32 = 55.0;
/// Tần số cao nhất được xét (trên `C6 = 1046.5 Hz`, tới `E6`).
const MAX_F0_HZ: f32 = 1400.0;
/// Hệ số suy giảm trọng số hài âm trong điểm HPS.
const HARMONIC_WEIGHTS: [f32; HPS_HARMONICS] = [1.0, 0.7, 0.5, 0.3];

// === 3. RESULT TYPES =========================================================
/// Kết quả thô của một frame trước khi ánh xạ sang `PitchFrame`.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct PitchEstimate {
    /// Tần số gốc sau hiệu chỉnh HPS (Hz).
    pub freq_hz: f32,
    /// Độ tin cậy YIN `[0..1]` (`1 - CMNDF_min`).
    pub clarity: f32,
    /// `true` nếu spectral flux vượt ngưỡng onset.
    pub onset: bool,
}

// === 4. ENGINE STATE (PRE-ALLOCATED BUFFERS) ================================
/// Bộ phân tích phổ + YIN dùng chung buffer, không cấp phát trong `process()`.
pub struct SpectralAnalyzer {
    fft_forward: Arc<dyn Fft<f32>>,
    fft_inverse: Arc<dyn Fft<f32>>,
    fft_scratch: Vec<Complex<f32>>,
    fft_x: Vec<Complex<f32>>,
    fft_t: Vec<Complex<f32>>,
    mag: Vec<f32>,
    prev_mag: Vec<f32>,
    yin: Vec<f32>,
    cmndf: Vec<f32>,
    fft_len: usize,
    half: usize,
}

// === 5. CORE PROCESSING PIPELINE ============================================
impl SpectralAnalyzer {
    /// Khởi tạo FFT plan, scratch & mọi buffer làm việc 1 lần duy nhất.
    pub fn new(config: &DspConfig) -> Self {
        let n = config.window_size;
        let fft_len = 2 * n;
        let half = n / 2;
        let mut planner = FftPlanner::<f32>::new();
        let fft_forward = planner.plan_fft_forward(fft_len);
        let fft_inverse = planner.plan_fft_inverse(fft_len);
        let scratch_len = fft_forward
            .get_inplace_scratch_len()
            .max(fft_inverse.get_inplace_scratch_len());
        let fft_scratch = vec![Complex::new(0.0, 0.0); scratch_len];
        Self {
            fft_forward,
            fft_inverse,
            fft_scratch,
            fft_x: vec![Complex::new(0.0, 0.0); fft_len],
            fft_t: vec![Complex::new(0.0, 0.0); fft_len],
            mag: vec![0.0; n / 2 + 1],
            prev_mag: vec![0.0; n / 2 + 1],
            yin: vec![0.0; half + 1],
            cmndf: vec![1.0; half + 1],
            fft_len,
            half,
        }
    }

    /// Xóa lịch sử phổ (khi bắt đầu đoạn thu mới).
    pub fn reset(&mut self) {
        self.prev_mag.fill(0.0);
    }

    /// Tính phổ biên độ chuẩn hóa & spectral flux tương đối so với frame trước.
    /// Trả về `(flux, onset)`; không cấp phát heap.
    pub fn analyze(&mut self, windowed: &[f32], config: &DspConfig) -> (f32, bool) {
        for (slot, &sample) in self.fft_x.iter_mut().zip(windowed.iter()) {
            *slot = Complex::new(sample, 0.0);
        }
        for slot in self.fft_x.iter_mut().skip(windowed.len()) {
            *slot = Complex::new(0.0, 0.0);
        }
        self.fft_forward
            .process_with_scratch(&mut self.fft_x, &mut self.fft_scratch);

        let bins = self.mag.len();
        let mut total = 0.0f32;
        for i in 0..bins {
            let m = self.fft_x[i].norm();
            self.mag[i] = m;
            total += m;
        }
        let inv_total = if total > f32::EPSILON {
            1.0 / total
        } else {
            0.0
        };

        let mut flux = 0.0f32;
        for i in 0..bins {
            let cur = self.mag[i] * inv_total;
            flux += (cur - self.prev_mag[i]).max(0.0);
            self.prev_mag[i] = cur;
            self.mag[i] = cur;
        }
        let onset = flux > config.onset_flux_min;
        (flux, onset)
    }

    /// Điểm HPS tại tần số `freq_hz` dựa trên phổ đã chuẩn hóa ở frame hiện tại.
    pub fn hps_score(&self, freq_hz: f32, sample_rate: u32) -> f32 {
        if !freq_hz.is_finite() || freq_hz <= 0.0 {
            return 0.0;
        }
        let bin_step = freq_hz * self.mag.len() as f32 * 2.0 / sample_rate as f32;
        let fundamental = self.bin_peak(bin_step);
        if fundamental <= 0.0 {
            return 0.0;
        }
        let mut score = fundamental;
        for (k, &weight) in HARMONIC_WEIGHTS.iter().enumerate().skip(1) {
            score += weight * self.bin_peak(bin_step * (k + 1) as f32);
        }
        score
    }

    /// Chạy YIN + kiểm tra sub-harmonic (`f0/2`), trả về `PitchEstimate` nếu đạt ngưỡng.
    /// `hp_signal` phải có độ dài đúng `config.window_size`.
    pub fn detect(
        &mut self,
        hp_signal: &[f64],
        onset: bool,
        config: &DspConfig,
    ) -> Option<PitchEstimate> {
        let (yin_freq, clarity) = self.yin_pitch(hp_signal, config)?;
        if clarity < config.clarity_min {
            return None;
        }
        let mut freq_hz = yin_freq;

        // R1: hài âm bậc 2 mạnh của dây piano có thể khiến YIN chọn 2*f0.
        // So sánh điểm HPS của f0/2 với f0; nếu vượt tỉ lệ cấu hình thì hạ xuống nốt gốc.
        let sub = freq_hz * 0.5;
        if sub >= MIN_F0_HZ {
            let score_sub = self.hps_score(sub, config.sample_rate);
            let score_cur = self.hps_score(freq_hz, config.sample_rate);
            if score_sub >= score_cur * config.hps_octave_ratio {
                freq_hz = sub;
            }
        }
        (freq_hz.is_finite() && freq_hz > 0.0).then_some(PitchEstimate {
            freq_hz,
            clarity,
            onset,
        })
    }
}

// === 6. DSP HELPERS =========================================================
impl SpectralAnalyzer {
    /// Lấy biên độ lớn nhất trong khoảng `[bin-1, bin+1]` để bù sai số lượng tử hóa bin.
    fn bin_peak(&self, bin: f32) -> f32 {
        let center = bin.round() as isize;
        let mut best = 0.0f32;
        for offset in -1..=1 {
            let idx = center + offset;
            if idx >= 0 && (idx as usize) < self.mag.len() {
                best = best.max(self.mag[idx as usize]);
            }
        }
        best
    }

    /// YIN: tương quan chéo bằng FFT → hàm sai khác bình phương tích lũy chuẩn hóa
    /// (CMNDF) → tìm cực tiểu đầu tiên dưới ngưỡng + nội suy parabol.
    fn yin_pitch(&mut self, signal: &[f64], config: &DspConfig) -> Option<(f32, f32)> {
        let n = config.window_size;
        let half = self.half;
        let fft_len = self.fft_len;
        if signal.len() < n || n < 4 || half + 1 > self.cmndf.len() {
            return None;
        }

        // Tương quan chéo r(tau) = sum_{i=0..half-1} x[i] * x[i+tau], tau in [0..half].
        for (i, slot) in self.fft_x.iter_mut().enumerate() {
            *slot = if i < n {
                Complex::new(signal[i] as f32, 0.0)
            } else {
                Complex::new(0.0, 0.0)
            };
        }
        for (i, slot) in self.fft_t.iter_mut().enumerate() {
            *slot = if i < half {
                Complex::new(signal[i] as f32, 0.0)
            } else {
                Complex::new(0.0, 0.0)
            };
        }
        self.fft_forward
            .process_with_scratch(&mut self.fft_x, &mut self.fft_scratch);
        self.fft_forward
            .process_with_scratch(&mut self.fft_t, &mut self.fft_scratch);
        for k in 0..fft_len {
            self.fft_x[k] = self.fft_x[k] * self.fft_t[k].conj();
        }
        self.fft_inverse
            .process_with_scratch(&mut self.fft_x, &mut self.fft_scratch);
        let inv_len = 1.0 / fft_len as f32;

        // d(tau) = sum(x_i^2) + sum(x_{i+tau}^2) - 2*r(tau).
        let mut pow0 = 0.0f32;
        for &sample in &signal[..half] {
            let v = sample as f32;
            pow0 += v * v;
        }
        let mut pow_tau = pow0;
        let mut sum_d = 0.0f32;
        self.cmndf[0] = 1.0;
        for tau in 0..=half {
            let d = (pow0 + pow_tau - 2.0 * (self.fft_x[tau].re * inv_len)).max(0.0);
            self.yin[tau] = d;
            if tau > 0 {
                sum_d += d;
                self.cmndf[tau] = if sum_d > f32::EPSILON {
                    (d * tau as f32 / sum_d).clamp(0.0, 2.0)
                } else {
                    1.0
                };
                if tau + half < n {
                    let leaving = signal[tau] as f32;
                    let entering = signal[tau + half] as f32;
                    pow_tau = pow_tau - leaving * leaving + entering * entering;
                }
            }
        }

        let sr = config.sample_rate as f32;
        let min_lag = ((sr / MAX_F0_HZ).floor() as usize).max(2);
        let max_lag = ((sr / MIN_F0_HZ).floor() as usize).min(half.saturating_sub(1));
        if min_lag >= max_lag {
            return None;
        }
        let threshold = 1.0 - config.clarity_min;
        let mut best_lag = min_lag;
        let mut best_val = f32::INFINITY;
        for tau in min_lag..=max_lag {
            let v = self.cmndf[tau];
            if v < best_val {
                best_val = v;
                best_lag = tau;
            }
            if v < threshold && v <= self.cmndf[tau - 1] && v <= self.cmndf[tau + 1] {
                best_lag = tau;
                best_val = v;
                break;
            }
        }
        let clarity = (1.0 - best_val).clamp(0.0, 1.0);
        let y0 = self.cmndf[best_lag.saturating_sub(1)];
        let y2 = self.cmndf[(best_lag + 1).min(half)];
        let denom = y0 - 2.0 * best_val + y2;
        let delta = if denom.abs() > f32::EPSILON {
            (0.5 * (y0 - y2) / denom).clamp(-0.5, 0.5)
        } else {
            0.0
        };
        let refined_lag = best_lag as f32 + delta;
        (refined_lag > 0.0).then_some((sr / refined_lag, clarity))
    }
}

// === 7. UNIT TESTS ==========================================================
#[cfg(test)]
mod tests {
    use super::*;
    use std::f32::consts::PI;

    fn tone_hz(freq: f32, len: usize, sample_rate: u32) -> Vec<f32> {
        (0..len)
            .map(|i| (2.0 * PI * freq * i as f32 / sample_rate as f32).sin())
            .collect()
    }

    #[test]
    fn detects_pure_sine_pitch_and_onset() {
        let cfg = DspConfig::default();
        let mut analyzer = SpectralAnalyzer::new(&cfg);
        let n = cfg.window_size;
        let hann: Vec<f32> = (0..n)
            .map(|i| 0.5 * (1.0 - (2.0 * PI * i as f32 / (n - 1) as f32).cos()))
            .collect();
        let raw = tone_hz(261.625_6, n, cfg.sample_rate);
        let windowed: Vec<f32> = raw.iter().zip(&hann).map(|(a, b)| a * b).collect();
        let (_, onset) = analyzer.analyze(&windowed, &cfg);
        let hp: Vec<f64> = raw.iter().map(|&v| f64::from(v)).collect();
        let est = analyzer.detect(&hp, onset, &cfg).unwrap();
        assert!((est.freq_hz - 261.625_6).abs() < 2.0);
        assert!(est.clarity >= cfg.clarity_min);
        assert!(est.onset);
    }
}
