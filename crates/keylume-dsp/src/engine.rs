//! # `engine`
//!
//! `AlgoEngine`: điều phối tiền xử lý → phổ/onset → YIN + HPS, ánh xạ sang
//! `PitchFrame` của `keylume-core` (`00-master-plan.md` §3, §5;
//! `docs/dev/02-algorithms-and-dsp-spec.md`).
//!
//! - **Input:** mono `f32` PCM (`[-1.0, 1.0]`), `sample_rate = config.sample_rate`
//! - **Output:** `Option<PitchFrame>` (Hz, MIDI, cents, clarity, rms_db)
//! - **Real-time safe:** Chạy trên DSP worker, không trong audio callback
//!   (`new()` cấp phát toàn bộ buffer; không Mutex/I/O/panic)

// === 1. IMPORTS =============================================================
use std::fmt;

use keylume_core::{CoreError, DspConfig, PitchFrame, cents_deviation, hz_to_midi};

use crate::pitch::{PitchEstimate, SpectralAnalyzer};
use crate::preprocess::{PreprocessState, SILENCE_DBFS};

// === 2. CONSTANTS ===========================================================
// Mọi ngưỡng nằm trong DspConfig; không hard-code trong pipeline.

// === 3. PUBLIC TYPES & ERRORS ===============================================
/// Lỗi khởi tạo engine DSP.
#[derive(Debug, Clone, PartialEq)]
pub enum DspError {
    /// Cấu hình `DspConfig` vi phạm ràng buộc.
    InvalidConfig(CoreError),
}

impl fmt::Display for DspError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidConfig(err) => write!(f, "DSP config error: {err}"),
        }
    }
}

impl std::error::Error for DspError {}

// === 4. ENGINE STATE (PRE-ALLOCATED BUFFERS) ================================
/// Engine nhận diện đơn âm piano cơ, giữ mọi buffer giữa các frame.
pub struct AlgoEngine {
    config: DspConfig,
    pre: PreprocessState,
    spectral: SpectralAnalyzer,
    hp_signal: Vec<f64>,
    windowed: Vec<f32>,
}

// === 5. CORE PROCESSING PIPELINE ============================================
impl AlgoEngine {
    /// Khởi tạo engine và cấp phát toàn bộ buffer làm việc 1 lần duy nhất.
    pub fn new(config: DspConfig) -> Result<Self, DspError> {
        config.validate().map_err(DspError::InvalidConfig)?;
        let n = config.window_size;
        Ok(Self {
            pre: PreprocessState::new(&config),
            spectral: SpectralAnalyzer::new(&config),
            hp_signal: vec![0.0; n],
            windowed: vec![0.0; n],
            config,
        })
    }

    /// Cập nhật cấu hình hiệu chỉnh từ UI (A4 Hz, Noise Gate, Clarity).
    /// Nếu kích thước cửa sổ thay đổi thì engine phải được tạo lại.
    pub fn update_config(&mut self, config: DspConfig) -> Result<(), DspError> {
        config.validate().map_err(DspError::InvalidConfig)?;
        if config.window_size != self.config.window_size {
            return Err(DspError::InvalidConfig(CoreError::InvalidConfig(
                "window_size change requires a new AlgoEngine",
            )));
        }
        if config.sample_rate != self.config.sample_rate {
            return Err(DspError::InvalidConfig(CoreError::InvalidConfig(
                "sample_rate change requires a new AlgoEngine",
            )));
        }
        self.config = config;
        self.pre = PreprocessState::new(&config);
        Ok(())
    }

    /// Xóa trạng thái tích lũy khi bắt đầu thu đoạn mới.
    pub fn reset(&mut self) {
        self.pre.reset();
        self.spectral.reset();
        self.hp_signal.fill(0.0);
        self.windowed.fill(0.0);
    }

    /// Tham chiếu cấu hình hiện hành.
    pub fn config(&self) -> &DspConfig {
        &self.config
    }

    /// Xử lý 1 frame PCM. Trả về `None` nếu im lặng hoặc độ tin cậy chưa đạt.
    /// Tuyệt đối không dùng Mutex/I/O/panic tại đây.
    pub fn process_frame(&mut self, samples: &[f32], timestamp_ms: u64) -> Option<PitchFrame> {
        let len = samples.len().min(self.config.window_size);
        let chunk = &samples[..len];
        let rms_db = PreprocessState::rms_db(chunk);
        if rms_db < self.config.noise_gate_db {
            self.spectral.reset();
            return None;
        }
        self.pre.process_into(chunk, &mut self.hp_signal);
        self.pre.apply_hann(&self.hp_signal, &mut self.windowed);
        let (_, onset) = self.spectral.analyze(&self.windowed, &self.config);
        let estimate: PitchEstimate = self.spectral.detect(&self.hp_signal, onset, &self.config)?;
        let midi = hz_to_midi(estimate.freq_hz, self.config.a4_hz).ok()?;
        Some(PitchFrame {
            freq_hz: estimate.freq_hz,
            midi,
            cents: cents_deviation(midi),
            clarity: estimate.clarity,
            rms_db: if rms_db <= SILENCE_DBFS {
                SILENCE_DBFS
            } else {
                rms_db
            },
            timestamp_ms,
        })
    }

    /// Duyệt toàn bộ PCM theo `hop_size`, gọi `callback` cho mỗi frame có nốt.
    /// Không cấp phát bộ nhớ; thời điểm `timestamp_ms` tính từ `sample_rate`.
    pub fn process_pcm(&mut self, pcm: &[f32], mut callback: impl FnMut(PitchFrame)) {
        self.reset();
        let n = self.config.window_size;
        let hop = self.config.hop_size;
        let ms_per_sample = 1000.0 / self.config.sample_rate as f64;
        let mut start = 0;
        while start < pcm.len() {
            let end = (start + n).min(pcm.len());
            let ts = (start as f64 * ms_per_sample).round() as u64;
            if let Some(frame) = self.process_frame(&pcm[start..end], ts) {
                callback(frame);
            }
            if end == pcm.len() {
                break;
            }
            start += hop;
        }
    }
}

// === 6. DSP HELPERS =========================================================
// Các bước DSP nằm trong PreprocessState / SpectralAnalyzer để tách trách nhiệm.

// === 7. UNIT TESTS ==========================================================
#[cfg(test)]
mod tests {
    use super::*;
    use keylume_core::Note;
    use std::f32::consts::PI;

    fn harmonic_piano_like(freq: f32, len: usize, sr: u32) -> Vec<f32> {
        // Tổng hài âm suy giảm + inharmonicity nhẹ + tấn công có nhiễu nhỏ,
        // khó hơn sine thuần (piano cơ có hài bậc 2/3 mạnh).
        (0..len)
            .map(|i| {
                let t = i as f32 / sr as f32;
                let decay = (-2.2 * t).exp();
                let attack = (1.0 - (-t * 180.0).exp()).min(1.0);
                let mut s = 0.0f32;
                for (k, &amp) in [1.0f32, 0.45, 0.22, 0.10, 0.05].iter().enumerate() {
                    let h = (k + 1) as f32;
                    let inharm = 1.0 + 0.0002 * h * h;
                    s += amp * (2.0 * PI * freq * h * inharm * t).sin();
                }
                s * decay * attack * 0.4
            })
            .collect()
    }

    #[test]
    fn rejects_invalid_config() {
        assert!(
            AlgoEngine::new(DspConfig {
                noise_gate_db: 10.0,
                ..Default::default()
            })
            .is_err()
        );
    }

    #[test]
    fn detects_c4_from_harmonic_piano_like_signal() {
        let cfg = DspConfig::default();
        let mut engine = AlgoEngine::new(cfg).unwrap();
        let pcm = harmonic_piano_like(261.625_6, cfg.sample_rate as usize, cfg.sample_rate);
        let mut found = None;
        engine.process_pcm(&pcm, |frame| {
            if found.is_none() {
                found = Some(frame);
            }
        });
        let frame = found.expect("expected pitch frame");
        assert_eq!(
            Note::from_hz(frame.freq_hz, cfg.a4_hz).unwrap().name(),
            "C4"
        );
    }

    #[test]
    fn detects_c3_and_c6_across_piano_range() {
        let cfg = DspConfig::default();
        for (freq, expected) in [(130.812_8_f32, "C3"), (1046.502_f32, "C6")] {
            let mut engine = AlgoEngine::new(cfg).unwrap();
            let pcm = harmonic_piano_like(freq, cfg.sample_rate as usize, cfg.sample_rate);
            let mut found = None;
            engine.process_pcm(&pcm, |frame| {
                if found.is_none() {
                    found = Some(frame);
                }
            });
            let frame = found.expect("expected pitch frame");
            assert_eq!(
                Note::from_hz(frame.freq_hz, cfg.a4_hz).unwrap().name(),
                expected
            );
        }
    }

    #[test]
    fn silence_is_gated_out() {
        let cfg = DspConfig::default();
        let mut engine = AlgoEngine::new(cfg).unwrap();
        let mut calls = 0;
        engine.process_pcm(&vec![0.0f32; cfg.sample_rate as usize], |_| calls += 1);
        assert_eq!(calls, 0);
    }

    #[test]
    fn update_config_accepts_a4_calibration() {
        let cfg = DspConfig::default();
        let mut engine = AlgoEngine::new(cfg).unwrap();
        assert!(
            engine
                .update_config(DspConfig {
                    a4_hz: 442.0,
                    ..cfg
                })
                .is_ok()
        );
        assert!(
            engine
                .update_config(DspConfig {
                    window_size: 4096,
                    ..cfg
                })
                .is_err()
        );
    }
}
