//! # `midi`
//!
//! Đọc/ghi `.mid` thuần Rust bằng `midly` để kiểm chứng luồng nhịp/ticks của
//! `keylume-core::ScoreSnapshot` (`00-master-plan.md` §4.5, §6, §12.3).
//!
//! - **Input:** file Standard MIDI File (`.mid`)
//! - **Output:** `MidiSummary` (PPQ, tempo, số nốt, danh sách nốt đầu)
//! - **Real-time safe:** `No` (offline CLI POC)

// === 1. IMPORTS =============================================================
use std::fs;
use std::path::Path;

use keylume_core::{Hand, ScoreNote, ScoreSnapshot};
use midly::{
    Format, Header, MetaMessage, MidiMessage, Smf, Timing, TrackEvent, TrackEventKind, num::u24,
};

use crate::PocError;

// === 2. CONSTANTS ===========================================================
/// PPQ mặc định của fixture MIDI POC (ticks cho 1 phần tư).
pub const POC_PPQ: u16 = 480;
/// Tempo mặc định 120 BPM (micro-giây / phần tư).
pub const POC_TEMPO_USPQN: u32 = 500_000;

// === 3. PUBLIC TYPES =========================================================
/// Tóm tắt nội dung một file `.mid`.
#[derive(Debug, Clone, PartialEq)]
pub struct MidiSummary {
    /// Số track trong file.
    pub tracks: usize,
    /// Ticks per quarter note (PPQ).
    pub ppq: u16,
    /// Tempo đầu tiên (microseconds/quarter), `None` nếu không khai báo.
    pub tempo_uspqn: Option<u32>,
    /// Tổng số sự kiện Note On.
    pub note_on_count: usize,
    /// `ScoreSnapshot` tương ứng để dùng lại ở Phase 3.
    pub score: ScoreSnapshot,
}

// === 4. PUBLIC API ==========================================================
/// Parse file `.mid` bằng `midly` và xây `ScoreSnapshot` (đơn vị ticks).
pub fn inspect_midi(path: impl AsRef<Path>) -> Result<MidiSummary, PocError> {
    let path = path.as_ref();
    let raw = fs::read(path)?;
    let smf = Smf::parse(&raw).map_err(|e| PocError::Decode(format!("{}: {e}", path.display())))?;
    let ppq = match smf.header.timing {
        Timing::Metrical(t) => t.as_int(),
        Timing::Timecode(_, _) => {
            return Err(PocError::Decode(format!(
                "{}: SMPTE timecode not supported in POC",
                path.display()
            )));
        }
    };
    let mut tempo_uspqn = None;
    let mut note_on_count = 0usize;
    let mut score_notes: Vec<ScoreNote> = Vec::new();

    for track in smf.tracks.iter() {
        let mut tick: u64 = 0;
        let mut pending: std::collections::HashMap<u8, (u64, u8)> = Default::default();
        for ev in track.iter() {
            tick += u64::from(ev.delta.as_int());
            match ev.kind {
                TrackEventKind::Meta(MetaMessage::Tempo(t)) => {
                    if tempo_uspqn.is_none() {
                        tempo_uspqn = Some(t.as_int());
                    }
                }
                TrackEventKind::Midi {
                    message: MidiMessage::NoteOn { key, vel },
                    ..
                } if vel.as_int() > 0 => {
                    note_on_count += 1;
                    pending.insert(key.as_int(), (tick, vel.as_int()));
                }
                TrackEventKind::Midi {
                    message: MidiMessage::NoteOn { key, .. },
                    ..
                }
                | TrackEventKind::Midi {
                    message: MidiMessage::NoteOff { key, .. },
                    ..
                } => {
                    if let Some((start, vel)) = pending.remove(&key.as_int()) {
                        score_notes.push(ScoreNote {
                            start_tick: start,
                            duration_ticks: tick.saturating_sub(start).max(1),
                            midi: key.as_int(),
                            velocity: vel,
                            hand: if key.as_int() < 60 {
                                Hand::Left
                            } else {
                                Hand::Right
                            },
                        });
                    }
                }
                _ => {}
            }
        }
    }
    let bpm = tempo_uspqn.map_or(120.0, |us| 60_000_000.0 / us as f32);
    let title = path
        .file_stem()
        .and_then(|s| s.to_str())
        .unwrap_or("untitled")
        .to_owned();
    let score = ScoreSnapshot::new(title, bpm, ppq, score_notes)
        .map_err(|e| PocError::Decode(e.to_string()))?;
    Ok(MidiSummary {
        tracks: smf.tracks.len(),
        ppq,
        tempo_uspqn,
        note_on_count,
        score,
    })
}

/// Ghi file `.mid` mẫu C Major (C4 E4 G4 C5) bằng `midly` cho POC/regression.
pub fn write_poc_midi(path: impl AsRef<Path>) -> Result<(), PocError> {
    let ppq = u32::from(POC_PPQ);
    let mut events: Vec<TrackEvent<'static>> = Vec::new();
    events.push(TrackEvent {
        delta: 0.into(),
        kind: TrackEventKind::Meta(MetaMessage::Tempo(u24::new(POC_TEMPO_USPQN))),
    });
    events.push(TrackEvent {
        delta: 0.into(),
        kind: TrackEventKind::Meta(MetaMessage::TimeSignature(4, 2, 24, 8)),
    });
    for (idx, &midi) in [60u8, 64, 67, 72].iter().enumerate() {
        let start_delta = if idx == 0 { 0 } else { ppq };
        events.push(TrackEvent {
            delta: start_delta.into(),
            kind: TrackEventKind::Midi {
                channel: 0.into(),
                message: MidiMessage::NoteOn {
                    key: midi.into(),
                    vel: 96.into(),
                },
            },
        });
        events.push(TrackEvent {
            delta: ppq.into(),
            kind: TrackEventKind::Midi {
                channel: 0.into(),
                message: MidiMessage::NoteOff {
                    key: midi.into(),
                    vel: 0.into(),
                },
            },
        });
    }
    events.push(TrackEvent {
        delta: 0.into(),
        kind: TrackEventKind::Meta(MetaMessage::EndOfTrack),
    });
    let smf = Smf {
        header: Header {
            format: Format::SingleTrack,
            timing: Timing::Metrical(POC_PPQ.into()),
        },
        tracks: vec![events],
    };
    smf.save(path)
        .map_err(|e| PocError::Decode(format!("write MIDI: {e}")))
}

// === 5. INTERNAL HELPERS ====================================================
// Không có helper tách rời; mọi bước nằm trong inspect_midi / write_poc_midi.

// === 6. UNIT TESTS ==========================================================
#[cfg(test)]
mod tests {
    use super::*;
    use keylume_core::Note;

    #[test]
    fn writes_and_inspects_poc_midi() {
        let path = std::env::temp_dir().join("keylume-poc-scale.mid");
        write_poc_midi(&path).unwrap();
        let info = inspect_midi(&path).unwrap();
        assert_eq!(info.tracks, 1);
        assert_eq!(info.ppq, POC_PPQ);
        assert_eq!(info.tempo_uspqn, Some(POC_TEMPO_USPQN));
        assert_eq!(info.note_on_count, 4);
        assert_eq!(info.score.notes.len(), 4);
        assert_eq!(info.score.notes[0].midi, 60);
        assert_eq!(
            Note::from_midi(info.score.notes[3].midi).unwrap().name(),
            "C5"
        );
        fs::remove_file(&path).unwrap();
    }
}
