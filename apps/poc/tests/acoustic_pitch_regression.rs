//! # `acoustic_pitch_regression`
//!
//! Golden WAV regression suite theo `07-code-templates-and-loc-guide.md` §5:
//! kiểm tra CLI/core nhận đúng `C3–C6` đơn âm từ `fixtures/audio/` và đọc `.mid`
//! bằng `midly` (`00-master-plan.md` §6).
//!
//! - **Crate:** `keylume-poc`
//! - **LOC target:** ~80–180 dòng
//! - **Real-time safe:** `No` (offline test)

// === 1. IMPORTS =============================================================
use std::path::{Path, PathBuf};

use keylume_core::{DspConfig, Note};
use keylume_poc::{midi, pitch, wav};

// === 2. FIXTURES & THRESHOLDS ===============================================
const AUDIO_DIR: &str = "fixtures/audio";
const SCORES_DIR: &str = "fixtures/scores";
/// Sai số cents tối đa cho phép so với nốt chuẩn (nửa semitone).
const MAX_CENTS_ERROR: f32 = 50.0;

// === 3. HELPERS =============================================================
fn repo_root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .and_then(Path::parent)
        .expect("workspace root")
        .to_path_buf()
}

/// Trích tên nốt từ `<instrument>_<note>_<dyn>_<a4>.wav`, vd `synth_c4_mf_440.wav` → `C4`.
fn expected_note_from_filename(name: &str) -> Option<String> {
    let stem = name.strip_suffix(".wav")?;
    let mut parts = stem.split('_');
    let _instrument = parts.next()?;
    let note = parts.next()?;
    if note.len() < 2 {
        return None;
    }
    let (letter, octave) = note.split_at(1);
    Some(format!("{}{}", letter.to_uppercase(), octave))
}

// === 4. TEST CASES ==========================================================
#[test]
fn fixtures_audio_c3_to_c6_are_recognized_correctly() {
    let dir = repo_root().join(AUDIO_DIR);
    let mut checked = 0usize;
    let config = DspConfig::default();
    for entry in std::fs::read_dir(&dir).expect("fixtures/audio must exist") {
        let path = entry.expect("read dir entry").path();
        let Some(name) = path.file_name().and_then(|s| s.to_str()) else {
            continue;
        };
        let Some(expected) = expected_note_from_filename(name) else {
            continue;
        };
        if !matches!(expected.as_str(), "C3" | "C4" | "D4" | "A5" | "C6") {
            continue;
        }
        let decoded = wav::decode_wav(&path).unwrap_or_else(|e| panic!("{name}: {e}"));
        let result =
            pitch::detect_best_note(&decoded, &config).unwrap_or_else(|e| panic!("{name}: {e}"));
        assert_eq!(result.note_name, expected, "octave error on {name}");
        assert!(
            result.cents.abs() <= MAX_CENTS_ERROR,
            "{name}: cents {} exceeds {MAX_CENTS_ERROR}",
            result.cents
        );
        assert!(result.clarity >= config.clarity_min, "{name}: low clarity");
        checked += 1;
    }
    assert!(
        checked >= 5,
        "expected at least 5 C3-C6 WAV fixtures, found {checked}"
    );
}

#[test]
fn fixtures_audio_c2_strong_harmonic_avoids_octave_jump() {
    let path = repo_root().join(AUDIO_DIR).join("synth_c2_mf_440.wav");
    assert!(path.exists(), "missing R1 octave-risk fixture");
    let decoded = wav::decode_wav(&path).unwrap();
    let result = pitch::detect_best_note(&decoded, &DspConfig::default()).unwrap();
    assert_eq!(result.note_name, "C2");
}

#[test]
fn midi_fixture_parses_via_midly() {
    let path = repo_root().join(SCORES_DIR).join("poc_c_major.mid");
    assert!(path.exists(), "missing MIDI fixture");
    let info = midi::inspect_midi(&path).unwrap();
    assert_eq!(info.ppq, midi::POC_PPQ);
    assert_eq!(info.note_on_count, 4);
    assert_eq!(info.score.notes.len(), 4);
    assert_eq!(
        Note::from_midi(info.score.notes[0].midi).unwrap().name(),
        "C4"
    );
}
