//! # `pitch`
//!
//! Điều phối `AlgoEngine` trên PCM đã giải mã, bầu chọn nốt ổn định nhất và
//! định dạng kết quả `C4 / Hz / cents` theo DoD Phase 0 (`00-master-plan.md` §6).
//!
//! - **Input:** `DecodedWav` + `DspConfig`
//! - **Output:** `DetectionSummary` (tên nốt, Hz, cents, clarity)
//! - **Real-time safe:** `No` (chạy offline trên toàn bộ file WAV)

// === 1. IMPORTS =============================================================
use keylume_core::{DspConfig, Note, PitchFrame};
use keylume_dsp::AlgoEngine;

use crate::{PocError, wav::DecodedWav};

// === 2. CONSTANTS ===========================================================
// Không có ngưỡng bổ sung: mọi cấu hình nằm trong DspConfig.

// === 3. PUBLIC TYPES =========================================================
/// Kết quả nhận diện tổng hợp từ một file WAV đơn âm.
#[derive(Debug, Clone, PartialEq)]
pub struct DetectionSummary {
    /// Tên nốt khoa học (`C4`, `A#3`, ...).
    pub note_name: String,
    /// Số MIDI nguyên `0..=127`.
    pub midi: u8,
    /// Tần số ước lượng tốt nhất (Hz).
    pub freq_hz: f32,
    /// Độ lệch cents so với nốt nguyên gần nhất.
    pub cents: f32,
    /// Độ tin cậy của frame tốt nhất `[0..1]`.
    pub clarity: f32,
    /// Mức RMS của frame tốt nhất (dBFS).
    pub rms_db: f32,
    /// Số frame có nốt được phát hiện.
    pub detected_frames: usize,
}

// === 4. PUBLIC API ==========================================================
/// Nhận diện nốt đơn âm từ PCM WAV; bầu chọn theo số frame xuất hiện nhiều nhất,
/// sau đó lấy frame có `clarity` cao nhất trong nhóm đó.
pub fn detect_best_note(
    wav: &DecodedWav,
    base_config: &DspConfig,
) -> Result<DetectionSummary, PocError> {
    let config = DspConfig {
        sample_rate: wav.sample_rate,
        ..*base_config
    };
    let mut engine =
        AlgoEngine::new(config).map_err(|e| PocError::Decode(format!("DSP engine: {e}")))?;
    let mut frames: Vec<PitchFrame> = Vec::new();
    engine.process_pcm(&wav.samples, |frame| frames.push(frame));
    if frames.is_empty() {
        return Err(PocError::Decode("no pitched frame detected".to_owned()));
    }

    // Bầu chọn nốt theo tần suất xuất hiện để chống nhiễu ở frame biên.
    let mut votes = [0usize; 128];
    let mut notes: Vec<Note> = Vec::with_capacity(frames.len());
    for frame in &frames {
        if let Ok(note) = Note::from_hz(frame.freq_hz, config.a4_hz) {
            votes[usize::from(note.midi)] += 1;
            notes.push(note);
        }
    }
    let best_midi = (0u8..128)
        .max_by_key(|&m| votes[usize::from(m)])
        .filter(|&m| votes[usize::from(m)] > 0)
        .ok_or_else(|| PocError::Decode("all frames out of MIDI range".to_owned()))?;

    let mut best: Option<&PitchFrame> = None;
    for (frame, note) in frames.iter().zip(&notes) {
        if note.midi == best_midi && best.is_none_or(|b| frame.clarity > b.clarity) {
            best = Some(frame);
        }
    }
    let best = best.ok_or_else(|| PocError::Decode("no consensus frame".to_owned()))?;
    Ok(DetectionSummary {
        note_name: Note::from_midi(best_midi)
            .map_err(|e| PocError::Decode(e.to_string()))?
            .name(),
        midi: best_midi,
        freq_hz: best.freq_hz,
        cents: best.cents,
        clarity: best.clarity,
        rms_db: best.rms_db,
        detected_frames: frames.len(),
    })
}

// === 5. INTERNAL HELPERS ====================================================
// Không có helper tách rời; logic bầu chọn nằm gọn trong detect_best_note.

// === 6. UNIT TESTS ==========================================================
#[cfg(test)]
mod tests {
    use super::*;
    use crate::wav::{FIXTURE_SAMPLE_RATE, synthesize_piano_like};

    #[test]
    fn consensus_returns_c4_for_synth_wave() {
        let wav = DecodedWav {
            sample_rate: FIXTURE_SAMPLE_RATE,
            channels: 1,
            samples: synthesize_piano_like(261.625_6, FIXTURE_SAMPLE_RATE, 0.4),
        };
        let result = detect_best_note(&wav, &DspConfig::default()).unwrap();
        assert_eq!(result.note_name, "C4");
        assert!((result.freq_hz - 261.625_6).abs() < 3.0);
        assert!(result.cents.abs() < 50.0);
    }
}
