//! # `mic`
//!
//! POC thu microphone native qua `cpal`, đẩy mẫu mono sang main thread để chạy
//! `AlgoEngine` và in `C4 / Hz / cents` theo thời gian thực.
//!
//! - **Input:** thiết bị input mặc định (`cpal`), `sample_rate` lấy từ device
//! - **Output:** stdout dòng `C4 / Hz / cents` mỗi khi nốt ổn định thay đổi
//! - **Real-time safe:** `No` — chỉ là POC dùng `std::sync::mpsc` trong callback;
//!   production (Phase 1) dùng `AudioCapture` + `rtrb` ringbuf (`00-master-plan.md` §3)

// === 1. IMPORTS =============================================================
use std::sync::mpsc;
use std::time::Instant;

use cpal::traits::{DeviceTrait, HostTrait, StreamTrait};
use keylume_core::{DspConfig, Note};
use keylume_dsp::AlgoEngine;

use crate::PocError;

// === 2. CONSTANTS ===========================================================
/// Số frame liên tiếp phải đồng ý trước khi in nốt mới (debounce UI).
const PRINT_DEBOUNCE: u8 = 3;

// === 3. PUBLIC API ==========================================================
/// Mở mic mặc định và in nốt nhận diện được until Ctrl+C / stream lỗi.
pub fn listen_mic(base_config: &DspConfig) -> Result<(), PocError> {
    let host = cpal::default_host();
    let device = host
        .default_input_device()
        .ok_or_else(|| PocError::Decode("no default input device found".to_owned()))?;
    let config = device
        .default_input_config()
        .map_err(|e| PocError::Decode(format!("input config: {e}")))?;
    let sample_rate = config.sample_rate().0;
    let channels = config.channels() as usize;
    let dsp_config = DspConfig {
        sample_rate,
        ..*base_config
    };
    let mut engine =
        AlgoEngine::new(dsp_config).map_err(|e| PocError::Decode(format!("DSP engine: {e}")))?;

    let (tx, rx) = mpsc::channel::<f32>();
    let stream = device
        .build_input_stream(
            &config.into(),
            move |data: &[f32], _| {
                for frame in data.chunks(channels.max(1)) {
                    let mono = frame.iter().sum::<f32>() / channels.max(1) as f32;
                    if tx.send(mono).is_err() {
                        break;
                    }
                }
            },
            |err| eprintln!("[keylume-poc] mic stream error: {err}"),
            None,
        )
        .map_err(|e| PocError::Decode(format!("build input stream: {e}")))?;
    stream
        .play()
        .map_err(|e| PocError::Decode(format!("play input stream: {e}")))?;

    println!("[keylume-poc] Mic đang nghe ({sample_rate} Hz) — Ctrl+C để dừng");
    let started = Instant::now();
    let mut buf: Vec<f32> = Vec::with_capacity(dsp_config.window_size);
    let mut last_midi: Option<u8> = None;
    let mut candidate: Option<u8> = None;
    let mut stable = 0u8;

    for sample in rx {
        buf.push(sample);
        if buf.len() < dsp_config.window_size {
            continue;
        }
        let ts = started.elapsed().as_millis() as u64;
        if let Some(frame) = engine.process_frame(&buf, ts) {
            let note = Note::from_hz(frame.freq_hz, dsp_config.a4_hz).ok();
            let midi = note.map(|n| n.midi);
            if midi == candidate && midi.is_some() {
                stable = stable.saturating_add(1);
            } else {
                candidate = midi;
                stable = 1;
            }
            if stable >= PRINT_DEBOUNCE && candidate != last_midi {
                if let Some(n) = note {
                    println!(
                        "{} / {:.2} Hz / {:+.1} cents (clarity={:.2}, rms={:.1} dBFS)",
                        n.name(),
                        frame.freq_hz,
                        frame.cents,
                        frame.clarity,
                        frame.rms_db
                    );
                    last_midi = candidate;
                }
            }
        } else {
            candidate = None;
            stable = 0;
            last_midi = None;
        }
        buf.drain(..dsp_config.hop_size.min(buf.len()));
    }
    Ok(())
}

// === 4. UNIT TESTS ==========================================================
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn print_debounce_is_positive() {
        const { assert!(PRINT_DEBOUNCE > 0) };
    }
}
