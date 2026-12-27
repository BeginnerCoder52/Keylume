//! # `wav`
//!
//! Giải mã WAV thuần Rust bằng `symphonia` và phát sinh fixture WAV piano-like
//! (hài âm suy giảm + inharmonicity + nhiễu tấn công) để kiểm thử hồi quy
//! `C3–C6` (`00-master-plan.md` §6, `docs/dev/04-testing-and-qa-strategy.md` §2).
//!
//! - **Input:** file `.wav` PCM (16-bit/24-bit/32-bit/F32/F64)
//! - **Output:** `DecodedWav` mono `f32` PCM `[-1.0, 1.0]`
//! - **Real-time safe:** `No` (offline CLI & fixture generator)

// === 1. IMPORTS =============================================================
use std::f32::consts::PI;
use std::fs::File;
use std::io::{BufWriter, Write};
use std::path::Path;

use symphonia::core::audio::{AudioBuffer, AudioBufferRef, Signal};
use symphonia::core::codecs::DecoderOptions;
use symphonia::core::errors::Error as SymphoniaError;
use symphonia::core::formats::FormatOptions;
use symphonia::core::io::MediaSourceStream;
use symphonia::core::meta::MetadataOptions;
use symphonia::core::probe::Hint;
use symphonia::core::sample::Sample;

use crate::PocError;

// === 2. CONSTANTS ===========================================================
/// Tần số lấy mẫu mặc định của fixture & POC.
pub const FIXTURE_SAMPLE_RATE: u32 = 48_000;
/// Thời lượng mỗi fixture (giây).
pub const FIXTURE_DURATION_SEC: f32 = 1.2;
/// Hệ số biên độ các hài âm mô phỏng dây piano cơ.
const HARMONIC_AMPS: [f32; 6] = [1.0, 0.45, 0.22, 0.12, 0.06, 0.03];
/// Hệ số inharmonicity của dây piano (B ≈ 0.0002).
const INHARMONICITY: f32 = 0.0002;

// === 3. PUBLIC TYPES =========================================================
/// Kết quả giải mã WAV: mono `f32` PCM + tần số lấy mẫu.
#[derive(Debug, Clone, PartialEq)]
pub struct DecodedWav {
    /// Tần số lấy mẫu (Hz).
    pub sample_rate: u32,
    /// Số kênh gốc của file.
    pub channels: u16,
    /// Mẫu PCM mono đã trộn xuống, nằm trong `[-1.0, 1.0]`.
    pub samples: Vec<f32>,
}

// === 4. PUBLIC API ==========================================================
/// Đọc file `.wav` và trả về PCM mono `f32` + `sample_rate`.
pub fn decode_wav(path: impl AsRef<Path>) -> Result<DecodedWav, PocError> {
    let path = path.as_ref();
    let file = File::open(path)?;
    let mss = MediaSourceStream::new(Box::new(file), Default::default());
    let probed = symphonia::default::get_probe()
        .format(
            &Hint::new(),
            mss,
            &FormatOptions::default(),
            &MetadataOptions::default(),
        )
        .map_err(|e| PocError::Decode(format!("{}: {e}", path.display())))?;
    let mut format = probed.format;
    let track = format
        .default_track()
        .ok_or_else(|| PocError::Decode(format!("{}: no default track", path.display())))?;
    let track_id = track.id;
    let sample_rate = track
        .codec_params
        .sample_rate
        .ok_or_else(|| PocError::Decode(format!("{}: missing sample_rate", path.display())))?;
    let channels = track.codec_params.channels.map_or(1, |c| c.count() as u16);
    let mut decoder = symphonia::default::get_codecs()
        .make(&track.codec_params, &DecoderOptions::default())
        .map_err(|e| PocError::Decode(format!("{}: {e}", path.display())))?;

    let mut samples = Vec::new();
    loop {
        let packet = match format.next_packet() {
            Ok(p) => p,
            Err(SymphoniaError::IoError(e)) if e.kind() == std::io::ErrorKind::UnexpectedEof => {
                break;
            }
            Err(e) => return Err(PocError::Decode(format!("{}: {e}", path.display()))),
        };
        if packet.track_id() != track_id {
            continue;
        }
        let decoded = decoder
            .decode(&packet)
            .map_err(|e| PocError::Decode(format!("{}: {e}", path.display())))?;
        append_mono(&decoded, channels as usize, &mut samples);
    }
    Ok(DecodedWav {
        sample_rate,
        channels,
        samples,
    })
}

/// Phát sinh tín hiệu piano-like đơn âm (hài âm + suy giảm + tấn công) ở 48 kHz.
pub fn synthesize_piano_like(freq_hz: f32, sample_rate: u32, duration_sec: f32) -> Vec<f32> {
    let len = (sample_rate as f32 * duration_sec).round() as usize;
    (0..len)
        .map(|i| {
            let t = i as f32 / sample_rate as f32;
            let decay = (-2.0 * t).exp();
            let attack = (1.0 - (-t * 160.0).exp()).min(1.0);
            let mut s = 0.0f32;
            for (k, &amp) in HARMONIC_AMPS.iter().enumerate() {
                let h = (k + 1) as f32;
                let inharm = 1.0 + INHARMONICITY * h * h;
                s += amp * (2.0 * PI * freq_hz * h * inharm * t).sin();
            }
            // Nhiễu tấn công nhẹ mô phỏng tiếng búa đàn cơ (deterministic).
            let hammer = ((i as f32 * 12.9898).sin() * 43_758.547).fract() - 0.5;
            let hammer_env = (-t * 90.0).exp() * 0.015;
            (s * decay * attack * 0.35 + hammer * hammer_env).clamp(-0.98, 0.98)
        })
        .collect()
}

/// Ghi PCM mono `f32` thành file WAV 16-bit PCM (little-endian, RIFF chuẩn).
pub fn write_wav_i16(
    path: impl AsRef<Path>,
    sample_rate: u32,
    samples: &[f32],
) -> Result<(), PocError> {
    let mut w = BufWriter::new(File::create(path)?);
    let data_len = (samples.len() * 2) as u32;
    w.write_all(b"RIFF")?;
    w.write_all(&(36 + data_len).to_le_bytes())?;
    w.write_all(b"WAVE")?;
    w.write_all(b"fmt ")?;
    w.write_all(&16u32.to_le_bytes())?;
    w.write_all(&1u16.to_le_bytes())?; // PCM
    w.write_all(&1u16.to_le_bytes())?; // mono
    w.write_all(&sample_rate.to_le_bytes())?;
    w.write_all(&(sample_rate * 2).to_le_bytes())?; // byte rate
    w.write_all(&2u16.to_le_bytes())?; // block align
    w.write_all(&16u16.to_le_bytes())?; // bits per sample
    w.write_all(b"data")?;
    w.write_all(&data_len.to_le_bytes())?;
    for &s in samples {
        let q = (s.clamp(-1.0, 1.0) * 32767.0).round() as i16;
        w.write_all(&q.to_le_bytes())?;
    }
    w.flush()?;
    Ok(())
}

// === 5. INTERNAL HELPERS ====================================================
/// Trộn mọi kênh của `AudioBufferRef` về mono `f32`, nối vào `out`.
fn append_mono(buf: &AudioBufferRef<'_>, channels: usize, out: &mut Vec<f32>) {
    let ch = channels.max(1);
    match buf {
        AudioBufferRef::U8(b) => mix_channels(b, ch, |v| (f32::from(*v) - 128.0) / 128.0, out),
        AudioBufferRef::U16(b) => mix_channels(b, ch, |v| (f32::from(*v) - 32768.0) / 32768.0, out),
        AudioBufferRef::S8(b) => mix_channels(b, ch, |v| f32::from(*v) / 128.0, out),
        AudioBufferRef::S16(b) => mix_channels(b, ch, |v| f32::from(*v) / 32768.0, out),
        AudioBufferRef::S24(b) => mix_channels(b, ch, |v| v.inner() as f32 / 8_388_608.0, out),
        AudioBufferRef::S32(b) => mix_channels(b, ch, |v| *v as f32 / 2_147_483_648.0, out),
        AudioBufferRef::U24(b) => {
            mix_channels(b, ch, |v| v.inner() as f32 / 8_388_608.0 - 1.0, out)
        }
        AudioBufferRef::U32(b) => mix_channels(b, ch, |v| *v as f32 / 2_147_483_648.0 - 1.0, out),
        AudioBufferRef::F32(b) => mix_channels(b, ch, |v| *v, out),
        AudioBufferRef::F64(b) => mix_channels(b, ch, |v| *v as f32, out),
    }
}

fn mix_channels<T: Sample, F: Fn(&T) -> f32>(
    buf: &AudioBuffer<T>,
    channels: usize,
    to_f32: F,
    out: &mut Vec<f32>,
) {
    let frames = buf.frames();
    let used = buf.spec().channels.count().min(channels);
    for i in 0..frames {
        let mut sum = 0.0f32;
        for c in 0..used {
            sum += to_f32(&buf.chan(c)[i]);
        }
        out.push(sum / used as f32);
    }
}

// === 6. UNIT TESTS ==========================================================
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn writes_and_decodes_16bit_wav_roundtrip() {
        let dir = std::env::temp_dir().join("keylume-poc-wav-test");
        std::fs::create_dir_all(&dir).unwrap();
        let path = dir.join("roundtrip_c4.wav");
        let signal = synthesize_piano_like(261.625_6, FIXTURE_SAMPLE_RATE, 0.2);
        write_wav_i16(&path, FIXTURE_SAMPLE_RATE, &signal).unwrap();
        let decoded = decode_wav(&path).unwrap();
        assert_eq!(decoded.sample_rate, FIXTURE_SAMPLE_RATE);
        assert_eq!(decoded.channels, 1);
        assert_eq!(decoded.samples.len(), signal.len());
        let max_err = decoded
            .samples
            .iter()
            .zip(&signal)
            .map(|(a, b)| (a - b).abs())
            .fold(0.0f32, f32::max);
        assert!(max_err < 1e-4);
        std::fs::remove_file(&path).unwrap();
    }
}
