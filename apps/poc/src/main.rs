//! # `keylume-poc` CLI
//!
//! Phase 0 POC: `wav <file>` in `C4 / Hz / cents`, `midi <file>` kiểm chứng
//! `midly`, `gen-fixtures` phát sinh WAV/MIDI mẫu, `mic` nghe microphone native
//! (`00-master-plan.md` §6).
//!
//! - **Crate:** `keylume-poc`
//! - **LOC target:** ~100–200 dòng
//! - **Real-time safe:** `No` (CLI POC)

// === 1. IMPORTS =============================================================
use std::env;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

use keylume_core::{DspConfig, Note};
use keylume_poc::{PocError, midi, pitch, wav};

// === 2. CONSTANTS ===========================================================
const USAGE: &str = "\
Keylume Phase 0 POC
Usage:
  keylume-poc wav <file.wav> [--a4 <Hz>]   Nhận diện đơn âm: C4 / Hz / cents
  keylume-poc midi <file.mid>              Đọc MIDI bằng midly
  keylume-poc gen-fixtures [dir]           Sinh WAV piano-like & MIDI mẫu (mặc định: fixtures)
  keylume-poc mic [--a4 <Hz>]              Nghe microphone (native)
";

// === 3. CLI ENTRY ===========================================================
fn main() -> ExitCode {
    let args: Vec<String> = env::args().collect();
    match run(&args[1..]) {
        Ok(()) => ExitCode::SUCCESS,
        Err(err) => {
            eprintln!("[keylume-poc] {err}");
            ExitCode::FAILURE
        }
    }
}

fn run(args: &[String]) -> Result<(), PocError> {
    let cmd = args.first().map(String::as_str).unwrap_or("--help");
    match cmd {
        "--help" | "-h" | "help" => {
            print!("{USAGE}");
            Ok(())
        }
        "wav" => {
            let path = args
                .get(1)
                .ok_or_else(|| PocError::Usage(USAGE.to_owned()))?;
            let config = parse_a4(args.get(2..).unwrap_or(&[]))?;
            let decoded = wav::decode_wav(path)?;
            println!(
                "[keylume-poc] file={path} sample_rate={} channels={} frames={}",
                decoded.sample_rate,
                decoded.channels,
                decoded.samples.len()
            );
            let result = pitch::detect_best_note(&decoded, &config)?;
            println!(
                "{} / {:.2} Hz / {:+.1} cents (midi={}, clarity={:.2}, rms={:.1} dBFS, frames={})",
                result.note_name,
                result.freq_hz,
                result.cents,
                result.midi,
                result.clarity,
                result.rms_db,
                result.detected_frames
            );
            Ok(())
        }
        "midi" => {
            let path = args
                .get(1)
                .ok_or_else(|| PocError::Usage(USAGE.to_owned()))?;
            let info = midi::inspect_midi(path)?;
            println!(
                "[keylume-poc] file={path} tracks={} ppq={} tempo={:?} note_on={} notes={}",
                info.tracks,
                info.ppq,
                info.tempo_uspqn,
                info.note_on_count,
                info.score.notes.len()
            );
            for n in info.score.notes.iter().take(8) {
                println!(
                    "  tick={}..{} midi={} ({}) vel={} hand={:?}",
                    n.start_tick,
                    n.start_tick + n.duration_ticks,
                    n.midi,
                    Note::from_midi(n.midi).map_or_else(|_| "?".to_owned(), |x| x.name()),
                    n.velocity,
                    n.hand
                );
            }
            Ok(())
        }
        "gen-fixtures" => {
            let root = PathBuf::from(args.get(1).map_or("fixtures", String::as_str));
            generate_fixtures(&root)
        }
        #[cfg(not(target_arch = "wasm32"))]
        "mic" => {
            let config = parse_a4(args.get(1..).unwrap_or(&[]))?;
            keylume_poc::mic::listen_mic(&config)
        }
        _ => Err(PocError::Usage(USAGE.to_owned())),
    }
}

// === 4. HELPERS =============================================================
/// Đọc tuỳ chọn `--a4 <Hz>` (mặc định `DspConfig::default()`).
fn parse_a4(args: &[String]) -> Result<DspConfig, PocError> {
    let mut iter = args.iter();
    match iter.next().map(String::as_str) {
        Some("--a4") => {
            let value = iter
                .next()
                .ok_or_else(|| PocError::Usage("--a4 cần giá trị Hz".to_owned()))?;
            let a4: f32 = value
                .parse()
                .map_err(|_| PocError::Usage(format!("a4_hz không hợp lệ: {value}")))?;
            let config = DspConfig {
                a4_hz: a4,
                ..Default::default()
            };
            config
                .validate()
                .map_err(|e| PocError::Usage(e.to_string()))?;
            Ok(config)
        }
        None => Ok(DspConfig::default()),
        Some(other) => Err(PocError::Usage(format!("tuỳ chọn lạ: {other}"))),
    }
}

/// Phát sinh bộ fixture WAV `C3–C6` + `C2` (kiểm tra R1) và `.mid` mẫu.
fn generate_fixtures(root: &Path) -> Result<(), PocError> {
    let audio = root.join("audio");
    let scores = root.join("scores");
    std::fs::create_dir_all(&audio)?;
    std::fs::create_dir_all(&scores)?;
    // Tên theo quy ước §8.3: <instrument>_<note-or-chord>_<dyn>_<a4>.wav
    let cases: [(&str, f32); 6] = [
        ("c2", 65.406_4),
        ("c3", 130.812_8),
        ("c4", 261.625_6),
        ("d4", 293.664_8),
        ("a5", 880.0),
        ("c6", 1046.502_f32),
    ];
    for (label, freq) in cases {
        let signal =
            wav::synthesize_piano_like(freq, wav::FIXTURE_SAMPLE_RATE, wav::FIXTURE_DURATION_SEC);
        let path = audio.join(format!("synth_{label}_mf_440.wav"));
        wav::write_wav_i16(&path, wav::FIXTURE_SAMPLE_RATE, &signal)?;
        println!("[keylume-poc] wrote {}", path.display());
    }
    let midi_path = scores.join("poc_c_major.mid");
    midi::write_poc_midi(&midi_path)?;
    println!("[keylume-poc] wrote {}", midi_path.display());
    Ok(())
}
