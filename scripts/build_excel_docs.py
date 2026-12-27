#!/usr/bin/env python3
# === 1. IMPORTS & THEME CONSTANTS ===========================================
"""Generate Keylume's 4 standardized architecture Excel workbooks (.xlsx).

Follows docs/dev/10-document-formatting-standard.md section 5:
  - No timestamps in filenames (dist/docs/<name>-v0.0.1.xlsx)
  - 00_INDEX first sheet with clickable =HYPERLINK() to all sheets
  - A1 back-to-index =HYPERLINK() on every data/changelog sheet
  - 99_CHANGELOG last sheet
  - Frozen headers, AutoFilter, status badges, zebra rows
"""

from pathlib import Path
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

OUT_DIR = Path("/home/richardmelvin52/PROJECTS/Keylume/dist/docs")
DOC_DATE = "2026-12-28"

NAVY = "0F172A"
BLUE = "1E40AF"
LINK_BLUE = "2563EB"
ZEBRA = "F8FAFC"
WHITE = "FFFFFF"
BORDER_CLR = "CBD5E1"

FONT_HDR = Font(name="Noto Sans", size=10, bold=True, color=WHITE)
FONT_TITLE = Font(name="Noto Sans", size=16, bold=True, color=NAVY)
FONT_SUB = Font(name="Noto Sans", size=10, italic=True, color="475569")
FONT_BODY = Font(name="Noto Sans", size=10, color="1E293B")
FONT_BOLD = Font(name="Noto Sans", size=10, bold=True, color=NAVY)
FONT_MONO = Font(name="JetBrains Mono", size=9, color=NAVY)
FONT_LINK = Font(name="Noto Sans", size=10, bold=True, color=LINK_BLUE, underline="single")

FILL_NAVY = PatternFill("solid", fgColor=NAVY)
FILL_ZEBRA = PatternFill("solid", fgColor=ZEBRA)
FILL_WHITE = PatternFill("solid", fgColor=WHITE)
FILL_INDEX_CARD = PatternFill("solid", fgColor="EFF6FF")

STATUS_STYLES = {
    "DONE": (PatternFill("solid", fgColor="DCFCE7"), Font(name="Noto Sans", size=9, bold=True, color="166534")),
    "IMPLEMENTED": (PatternFill("solid", fgColor="DCFCE7"), Font(name="Noto Sans", size=9, bold=True, color="166534")),
    "IN_PROGRESS": (PatternFill("solid", fgColor="FEF3C7"), Font(name="Noto Sans", size=9, bold=True, color="92400E")),
    "PLANNED": (PatternFill("solid", fgColor="E2E8F0"), Font(name="Noto Sans", size=9, bold=True, color="334155")),
}

THIN = Side(border_style="thin", color=BORDER_CLR)
MED_NAVY = Side(border_style="medium", color=NAVY)
CELL_BORDER = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
HDR_BORDER = Border(top=MED_NAVY, bottom=MED_NAVY, left=THIN, right=THIN)


# === 2. WORKBOOK BUILDER HELPERS ============================================
def init_book(doc_id: str, title: str, subtitle: str, version: str = "v0.0.1"):
    wb = openpyxl.Workbook()
    idx = wb.active
    idx.title = "00_INDEX"
    idx.views.sheetView[0].showGridLines = True

    idx["A1"] = f"KEYLUME — {title}"
    idx["A1"].font = FONT_TITLE
    idx["A2"] = subtitle
    idx["A2"].font = FONT_SUB

    meta = [
        ("Mã tài liệu", doc_id),
        ("Phiên bản", version),
        ("Trạng thái", "Baseline (Phase 0)"),
        ("Cập nhật lần cuối", DOC_DATE),
        ("Chuẩn trình bày", "docs/dev/10-document-formatting-standard.md §5"),
    ]
    for r, (k, v) in enumerate(meta, start=4):
        idx.cell(r, 1, k).font = FONT_BOLD
        idx.cell(r, 1).fill = FILL_INDEX_CARD
        idx.cell(r, 1).border = CELL_BORDER
        idx.cell(r, 2, v).font = FONT_BODY
        idx.cell(r, 2).fill = FILL_WHITE
        idx.cell(r, 2).border = CELL_BORDER

    idx.cell(10, 1, "Sheet").font = FONT_HDR
    idx.cell(10, 1).fill = FILL_NAVY
    idx.cell(10, 2, "Nội dung (Click để mở)").font = FONT_HDR
    idx.cell(10, 2).fill = FILL_NAVY
    idx.cell(10, 3, "Số dòng dữ liệu").font = FONT_HDR
    idx.cell(10, 3).fill = FILL_NAVY
    idx.row_dimensions[10].height = 24
    return wb, idx


def add_data_sheet(wb, name: str, heading: str, headers: list[str], rows: list[tuple], widths: list[int], mono_cols: set[int] = ()):
    ws = wb.create_sheet(title=name)
    ws.views.sheetView[0].showGridLines = True

    ws["A1"] = '=HYPERLINK("#\'00_INDEX\'!A1", "← Quay lại 00_INDEX")'
    ws["A1"].font = FONT_LINK
    ws["B1"] = heading
    ws["B1"].font = Font(name="Noto Sans", size=12, bold=True, color=NAVY)
    ws.row_dimensions[1].height = 22

    hdr_row = 3
    ws.row_dimensions[hdr_row].height = 26
    for c_idx, h in enumerate(headers, start=1):
        cell = ws.cell(hdr_row, c_idx, h)
        cell.font = FONT_HDR
        cell.fill = FILL_NAVY
        cell.border = HDR_BORDER
        cell.alignment = Alignment(horizontal="center" if c_idx <= 2 else "left", vertical="center", wrap_text=True)

    for r_offset, row_data in enumerate(rows, start=1):
        r_idx = hdr_row + r_offset
        fill = FILL_ZEBRA if r_offset % 2 == 0 else FILL_WHITE
        for c_idx, val in enumerate(row_data, start=1):
            cell = ws.cell(r_idx, c_idx, val)
            cell.border = CELL_BORDER
            cell.fill = fill
            if val in STATUS_STYLES:
                st_fill, st_font = STATUS_STYLES[val]
                cell.fill = st_fill
                cell.font = st_font
                cell.alignment = Alignment(horizontal="center", vertical="top", wrap_text=True)
            elif c_idx in mono_cols:
                cell.font = FONT_MONO
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            elif c_idx == 1:
                cell.font = FONT_BOLD
                cell.alignment = Alignment(horizontal="center", vertical="top", wrap_text=True)
            else:
                cell.font = FONT_BODY
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

    ws.freeze_panes = "A4"
    last_col = get_column_letter(len(headers))
    last_row = hdr_row + max(len(rows), 1)
    ws.auto_filter.ref = f"A{hdr_row}:{last_col}{last_row}"

    for c_idx, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(c_idx)].width = w
    return ws


def finalize_book(wb, idx, sheet_entries: list[tuple[str, str, int]], changelog_note: str, out_path: Path):
    add_data_sheet(
        wb,
        "99_CHANGELOG",
        "Lịch sử phiên bản tài liệu",
        ["Version", "Ngày", "Loại", "Tóm tắt thay đổi"],
        [("v0.0.1", DOC_DATE, "Initial", changelog_note)],
        [14, 14, 14, 80],
    )
    all_entries = sheet_entries + [("99_CHANGELOG", "Lịch sử phiên bản tài liệu", 1)]
    for i, (sname, desc, count) in enumerate(all_entries, start=11):
        c1 = idx.cell(i, 1, sname)
        c1.font = FONT_MONO
        c1.border = CELL_BORDER
        c2 = idx.cell(i, 2, f'=HYPERLINK("#\'{sname}\'!A1", "{desc}")')
        c2.font = FONT_LINK
        c2.border = CELL_BORDER
        c3 = idx.cell(i, 3, count)
        c3.font = FONT_BODY
        c3.alignment = Alignment(horizontal="center")
        c3.border = CELL_BORDER
        idx.row_dimensions[i].height = 20

    idx.column_dimensions["A"].width = 28
    idx.column_dimensions["B"].width = 58
    idx.column_dimensions["C"].width = 18
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_path)
    print(f"WROTE {out_path} ({out_path.stat().st_size:,} bytes)")


# === 3. WORKBOOK 1: COMPONENT LIST ==========================================
def build_component_list():
    wb, idx = init_book(
        "KEYLUME-DOC-XLS-COMP-001",
        "Component List (Phân rã khối xử lý & Crates theo Phase)",
        "Liệt kê toàn bộ crates, modules, khối xử lý DSP/Theory/Score/Practice, UI & Tooling từ P0 đến P6.",
    )
    s1 = [
        ("P0", "DONE", "crates/keylume-core", "config, pitch, music", "Kiểu dữ liệu chung (Note, PitchFrame, Chord, ScoreSnapshot, DspConfig)", "166–171 LOC/file", "None (Pure Rust)"),
        ("P0", "DONE", "crates/keylume-dsp", "engine, preprocess, pitch", "Tiền xử lý mic piano cơ, YIN FFT, Spectral Flux Onset, HPS chống nhảy quãng 8", "148–316 LOC/file", "keylume-core, rustfft, pitch-detection"),
        ("P0", "DONE", "apps/poc", "main, wav, pitch, midi, mic", "CLI POC giải mã WAV, đọc MIDI, sinh fixture WAV/MIDI, nghe mic native", "48–215 LOC/file", "keylume-core, keylume-dsp, symphonia, midly, cpal"),
        ("P1", "PLANNED", "crates/keylume-audio", "capture, playback, metronome", "Trait AudioCapture (Web AudioWorklet / cpal AAudio), rtrb, rustysynth (P3)", "<= 350 LOC/file", "keylume-core, rtrb, cpal, rustysynth"),
        ("P1", "PLANNED", "crates/keylume-storage", "store, web_idb, native_fs", "Trait LocalStore (IndexedDB/OPFS cho PWA; SQLite/FS cho Android)", "<= 300 LOC/file", "keylume-core"),
        ("P1", "PLANNED", "apps/web", "pwa, worker, components", "Dioxus Web WASM, Service Worker offline, AudioWorklet + Web Worker DSP", "<= 300 LOC/comp", "dioxus, keylume-core/dsp/audio/storage"),
        ("P2", "PLANNED", "crates/keylume-theory", "chord, scale, interval, key", "Nhận diện hợp âm/đảo/bậc La Mã, âm giai, Krumhansl–Schmuckler, fingering DP (P6)", "<= 450 LOC/file", "keylume-core, tonal_rs, mt-rs"),
        ("P3", "PLANNED", "crates/keylume-score", "parser, tempo_map, svg, hands", "Đọc MusicXML/MXL/MIDI, TempoMap ticks↔sec, render SVG, tách tay Trái/Phải", "<= 450 LOC/file", "keylume-core, acorde, midly"),
        ("P4", "PLANNED", "crates/keylume-practice", "wait_mode, loop_ab, scoring, dtw", "Metronome, Wait-Mode, A–B Loop, chấm điểm nhịp, Online DTW (P6)", "<= 400 LOC/file", "keylume-core, keylume-score, dtw-rs"),
        ("P5", "PLANNED", "apps/android", "mobile_ui, aaudio, wakelock", "Dioxus Mobile APK, cpal AAudio, quyền RECORD_AUDIO, landscape tablet", "<= 300 LOC/comp", "dioxus, keylume-*"),
    ]
    s2 = [
        ("P0", "DONE", "Preprocess Block", "PreprocessState", "High-Pass 25 Hz + RMS/dBFS Noise Gate + Hann Window", "PCM f32 -> HP f64 + Hann f32"),
        ("P0", "DONE", "Monophonic Pitch Block", "SpectralAnalyzer + YIN", "YIN (FFT CMNDF + parabolic) + Spectral Flux Onset + HPS Sub-harmonic", "Window -> PitchEstimate (Hz, clarity, onset)"),
        ("P0", "DONE", "WAV / MIDI Fixture Block", "keylume-poc (wav, midi)", "Giải mã WAV (symphonia pcm) + đọc/ghi MIDI (midly) + sinh WAV piano-like", ".wav / .mid -> DecodedWav / ScoreSnapshot"),
        ("P1", "PLANNED", "Web Mic Capture Block", "AudioWorklet + rtrb", "Thu mic trình duyệt không drop frame, đẩy sang Web Worker", "Mic stream -> SPSC ringbuf"),
        ("P1", "PLANNED", "Calibration Wizard Block", "CalibrationEngine", "Đo nền ồn phòng 5s, hiệu chỉnh A4 (435–446 Hz), Noise Gate & Clarity", "Audio samples -> DspConfig"),
        ("P2", "PLANNED", "Mic Chord Block", "chord_detector (12-bin)", "Tính 12-bin Chromagram từ mic, khớp mẫu hợp âm + Arpeggio builder", "PCM -> Chord (quality, inversion)"),
        ("P3", "PLANNED", "Score Parser & SVG Block", "acorde-io + acorde-render-svg", "Parse .musicxml/.mxl/.mid, xây TempoMap, xuất SVG + đánh dấu hợp âm/tay", "File bytes -> ScoreSnapshot + SVG"),
        ("P3", "PLANNED", "Synth Playback Block", "rustysynth + TempoMap", "Phát lại MIDI theo tốc độ 0.25x–1.5x giữ nguyên cao độ + Metronome", "ScoreNotes -> PCM audio out"),
        ("P4", "PLANNED", "Polyphonic AI Block", "basic-pitch-rs + tract + rubato", "Resample 22.05 kHz -> CQT + CNN offline trong Web Worker (cache nmp.onnx)", "PCM 22.05 kHz -> Multi-note MIDI events"),
        ("P4", "PLANNED", "Practice & Wait-Mode Block", "WaitMode + Scoring", "Khớp nốt trong cửa sổ nhịp, hysteresis debounce, A–B Loop, lưu tiến độ", "Pitch/Chord + Score -> Cursor + Score%"),
        ("P5", "PLANNED", "Android AAudio Block", "cpal AAudio + SQLite", "Thu mic độ trễ thấp API 26+, wakelock, lưu offline nội bộ", "AAudio stream -> keylume-dsp"),
        ("P6", "PLANNED", "Score Following & Import Audio", "Online DTW + symphonia", "Bám rubato (dtw-rs), phiên âm MP3/WAV -> sheet, gợi ý ngón DP (1–5)", "Live chroma / MP3 -> Cursor / Sheet"),
    ]
    s3 = [
        ("P1", "PLANNED", "UI — Grand Staff SVG", "apps/web & android", "Khuông nhạc đôi khóa Sol/Fa sáng nốt real-time & con trỏ", "Leland / Bravura (SMuFL SIL OFL)"),
        ("P1", "PLANNED", "UI — Virtual 88-Key Piano", "apps/web & android", "Bàn phím ảo sáng phím theo tay Trái (#0F766E) / Phải (#2563EB) / Glow (#F59E0B)", "Noto Sans + JetBrains Mono"),
        ("P1", "PLANNED", "UI — Tuner & Flashcard", "apps/web & android", "Hiển thị Hz, cents, tên nốt (C D E / Do Re Mi), quiz phản xạ", "Paper Light (#FAF8F3) / Dark (#0B1224)"),
        ("P3", "PLANNED", "UI — Falling Notes & Sheet", "apps/web & android", "Xem kép Piano Roll + Sheet SVG + zoom/loop/tách tay", "acorde-render-svg"),
        ("P0", "DONE", "Tooling — Verify & Doc Gates", "scripts/ + justfile", "verify-gate.sh (fast/pr/release), check-docs.sh, check-loc.sh, build_docx.py, build_excel_docs.py", "rumdl, typos, lychee, nextest, deny, pandoc"),
    ]
    add_data_sheet(wb, "01_Crates_Modules", "Danh sách Crates & Modules theo Phase", ["Phase", "Status", "Crate / App", "Modules", "Trách nhiệm chính", "LOC Budget", "Dependencies"], s1, [8, 13, 24, 26, 48, 16, 36], {3, 4})
    add_data_sheet(wb, "02_Processing_Blocks", "Các khối xử lý nghiệp vụ (Processing Blocks)", ["Phase", "Status", "Khối xử lý", "Thành phần / Crate", "Chức năng cốt lõi", "Input -> Output"], s2, [8, 13, 26, 26, 48, 34], {4})
    add_data_sheet(wb, "03_UI_and_Tooling", "Thành phần UI, Font Assets & Tooling", ["Phase", "Status", "Thành phần", "Vị trí", "Mô tả", "Chuẩn / Công cụ"], s3, [8, 13, 26, 24, 48, 36], {4})
    finalize_book(
        wb, idx,
        [("01_Crates_Modules", "Danh sách Crates & Modules (P0–P6)", len(s1)),
         ("02_Processing_Blocks", "Các khối xử lý nghiệp vụ (P0–P6)", len(s2)),
         ("03_UI_and_Tooling", "UI Components, Fonts & Tooling", len(s3))],
        "Khởi tạo bảng kiểm kê Component List đầy đủ từ Phase 0 đến Phase 6.",
        OUT_DIR / "keylume-component-list-v0.0.1.xlsx",
    )


# === 4. WORKBOOK 2: INTERFACE LIST ==========================================
def build_interface_list():
    wb, idx = init_book(
        "KEYLUME-DOC-XLS-INTF-001",
        "Interface List (Traits, Luồng dữ liệu & Adapters)",
        "Đặc tả toàn bộ ranh giới giao tiếp giữa Audio/Storage/DSP/UI và các thư viện bên ngoài theo từng Phase.",
    )
    s1 = [
        ("P1", "PLANNED", "AudioCapture", "keylume-audio", "Web: AudioWorklet | Android: cpal AAudio", "start(sample_rate) / stop() -> RingProducer<f32>", "Yes (callback lock-free)"),
        ("P1", "PLANNED", "AudioPlayback", "keylume-audio", "Web: AudioWorklet out | Android: cpal out", "play_pcm / set_tempo_scale(f32)", "Yes (ringbuf SPSC)"),
        ("P1", "PLANNED", "LocalStore", "keylume-storage", "Web: IndexedDB/OPFS | Android: SQLite/FS", "save_score / load_score / save_history / clear_all", "No (async I/O)"),
        ("P0", "DONE", "AlgoEngine (DSP Facade)", "keylume-dsp -> apps/*", "Pure Rust (dùng chung Web, Android, CLI)", "process_frame(&[f32], ts_ms) -> Option<PitchFrame>", "Yes (buffer pre-alloc)"),
        ("P2", "PLANNED", "ChordRecognizer", "keylume-dsp / theory", "Mic: chord_detector | Notes: tonal_rs", "detect_from_pcm(&[f32]) / detect_from_notes(&[Note])", "Yes / No"),
        ("P3", "PLANNED", "ScoreParser", "keylume-score", "acorde-io (MusicXML/MXL) + midly (.mid)", "parse(bytes, format) -> ScoreSnapshot", "No (offline parse)"),
        ("P3", "PLANNED", "ScoreRenderer", "keylume-score", "acorde-render-svg + custom cursor overlay", "render_svg(score, theme, cursor) -> String", "No (UI thread)"),
    ]
    s2 = [
        ("P0", "DONE", "Mic POC -> CLI Main", "cpal input callback -> std::sync::mpsc -> AlgoEngine", "f32 mono PCM", "POC only (không dùng cho prod)", "No (mpsc)"),
        ("P1", "PLANNED", "Audio Capture -> DSP Worker", "AudioWorklet/AAudio -> rtrb SPSC -> Worker", "f32 frames (hop=512)", "<= 60–100 ms (Web), <= 120 ms (Android)", "Yes (wait-free)"),
        ("P1", "PLANNED", "DSP Worker -> Dioxus UI", "Worker -> async channel / Signal", "PitchFrame / ChordEvent", "60 fps UI update", "N/A (UI)"),
        ("P3", "PLANNED", "Playback Synth -> Audio Out", "TempoMap scheduler -> rtrb -> rustysynth -> cpal", "MIDI note_on/off + PCM", "<= 20 ms jitter", "Yes (lock-free)"),
        ("P4", "PLANNED", "Audio Resample -> Basic Pitch", "rubato (48k -> 22.05k) -> tract ONNX", "f32 sliding window", "~150–400 ms window", "Worker thread"),
    ]
    s3 = [
        ("P0", "DONE", "rustfft", "6.4", "MIT OR Apache-2.0", "Yes (Pure Rust + SIMD)", "FFT forward/inverse cho YIN, Onset, HPS"),
        ("P0", "DONE", "pitch-detection", "0.3", "MIT", "Yes (Pure Rust)", "McLeod/YIN tham chiếu mở rộng P1"),
        ("P0", "DONE", "symphonia", "0.5 (wav,pcm)", "MPL-2.0", "Yes (Pure Rust)", "Giải mã WAV/MP3/FLAC/OGG"),
        ("P0", "DONE", "midly", "0.5", "Unlicense", "Yes (Pure Rust)", "Đọc/ghi Standard MIDI File"),
        ("P0", "DONE", "cpal", "0.15", "Apache-2.0", "Rust + OS backends", "Audio I/O native (Linux ALSA / Android AAudio)"),
        ("P1", "PLANNED", "rtrb / ringbuf", "latest", "MIT OR Apache-2.0", "Yes (Pure Rust)", "SPSC ring buffer lock-free"),
        ("P1", "PLANNED", "dioxus", "latest", "MIT OR Apache-2.0", "Yes (Rust -> WASM/Mobile)", "UI framework xuyên suốt Web + Android"),
        ("P2", "PLANNED", "tonal_rs / mt-rs", "latest", "MIT / Apache-2.0", "Yes (Pure Rust)", "Phân tích hợp âm, đảo, âm giai, bậc La Mã"),
        ("P2", "PLANNED", "chord_detector", "latest", "MIT / GPL-check*", "Yes (Rust port)", "12-bin Chromagram từ mic (*kiểm tra cargo-deny)"),
        ("P3", "PLANNED", "acorde", "latest", "Apache-2.0 / MIT*", "Yes (Pure Rust + WASM)", "Parse MusicXML/MXL/MIDI & render SVG (*check deny)"),
        ("P3", "PLANNED", "rustysynth", "latest", "MIT", "Yes (Pure Rust)", "Phát tiếng đàn SoundFont .sf2"),
        ("P4", "PLANNED", "basic-pitch-rs + tract + rubato", "latest", "Apache-2.0 / MIT", "Yes (Pure Rust)", "Polyphonic Audio-to-MIDI offline"),
        ("P6", "PLANNED", "dtw-rs", "latest", "MIT / Apache-2.0", "Yes (Pure Rust)", "Online Dynamic Time Warping bám tốc độ đàn"),
    ]
    add_data_sheet(wb, "01_Trait_Boundaries", "Các Trait & Giao diện kiến trúc chính", ["Phase", "Status", "Interface / Trait", "Crate sở hữu", "Implementations (Web / Android)", "Hợp đồng chính", "Real-time Safe?"], s1, [8, 13, 24, 20, 34, 42, 18], {3, 4, 6})
    add_data_sheet(wb, "02_Data_Channels_Threads", "Luồng dữ liệu & Kênh giao tiếp giữa Threads", ["Phase", "Status", "Kênh / Luồng", "Cơ chế truyền", "Payload", "Ngưỡng độ trễ", "Lock-free?"], s2, [8, 13, 26, 38, 24, 28, 16], {4, 5})
    add_data_sheet(wb, "03_External_Adapters", "Thư viện ngoài & Chính sách tích hợp", ["Phase", "Status", "Crate", "Version", "License", "100% Pure Rust?", "Vai trò sử dụng"], s3, [8, 13, 24, 14, 20, 22, 46], {3, 4, 5})
    finalize_book(
        wb, idx,
        [("01_Trait_Boundaries", "Traits & Ranh giới giữa các tầng", len(s1)),
         ("02_Data_Channels_Threads", "Kênh truyền dữ liệu & Threads Real-time", len(s2)),
         ("03_External_Adapters", "Danh mục External Crates & License", len(s3))],
        "Khởi tạo Interface List cho kiến trúc 100% Rust Web Offline → Android.",
        OUT_DIR / "keylume-interface-list-v0.0.1.xlsx",
    )


# === 5. WORKBOOK 3: API LIST ================================================
def build_api_list():
    wb, idx = init_book(
        "KEYLUME-DOC-XLS-API-001",
        "API List (Toàn bộ Public Functions & Methods P0–P6)",
        "Danh mục chữ ký hàm đã cài đặt ở Phase 0 và dự kiến cho Phase 1–6 để giữ hợp đồng ổn định.",
    )
    s1 = [
        ("P0", "IMPLEMENTED", "keylume-core::pitch", "hz_to_midi(freq_hz: f32, a4_hz: f32) -> Result<f32, CoreError>", "freq_hz > 0, a4_hz > 0", "MIDI float | InvalidFrequency", "Yes"),
        ("P0", "IMPLEMENTED", "keylume-core::pitch", "midi_to_hz(midi: f32, a4_hz: f32) -> Result<f32, CoreError>", "finite midi, a4_hz > 0", "Frequency Hz | CoreError", "Yes"),
        ("P0", "IMPLEMENTED", "keylume-core::pitch", "cents_deviation(midi_float: f32) -> f32", "midi_float", "[-50.0, +50.0] cents", "Yes"),
        ("P0", "IMPLEMENTED", "keylume-core::pitch", "Note::from_midi(midi: u8) -> Result<Self, CoreError>", "midi <= 127", "Note | InvalidMidi", "Yes"),
        ("P0", "IMPLEMENTED", "keylume-core::pitch", "Note::from_hz(freq_hz: f32, a4_hz: f32) -> Result<Self, CoreError>", "freq_hz, a4_hz", "Note | CoreError", "Yes"),
        ("P0", "IMPLEMENTED", "keylume-core::pitch", "Note::name(&self) -> String / pitch_class(&self) -> u8", "&self", "e.g. 'C4' / 0..=11", "No / Yes"),
        ("P0", "IMPLEMENTED", "keylume-core::pitch", "PitchFrame::note(&self, clarity_min: f32) -> Option<Note>", "&self, clarity_min", "Some(Note) if clarity >= min", "Yes"),
        ("P0", "IMPLEMENTED", "keylume-core::music", "Chord::new(notes: Vec<Note>, quality: ChordQuality) -> Result<Self, CoreError>", "1..=8 notes", "Chord | InvalidChord", "No"),
        ("P0", "IMPLEMENTED", "keylume-core::music", "Chord::inversion(&self) -> usize", "&self", "0=root, 1=1st inv...", "Yes"),
        ("P0", "IMPLEMENTED", "keylume-core::music", "ScoreSnapshot::new(title, bpm, ppq, notes) -> Result<Self, CoreError>", "bpm > 0, ppq > 0", "ScoreSnapshot | InvalidScore", "No"),
        ("P0", "IMPLEMENTED", "keylume-core::config", "DspConfig::validate(&self) -> Result<(), CoreError>", "&self", "Ok(()) | InvalidConfig", "Yes"),
        ("P0", "IMPLEMENTED", "keylume-dsp::engine", "AlgoEngine::new(config: DspConfig) -> Result<Self, DspError>", "valid DspConfig", "Pre-allocated engine", "No (init)"),
        ("P0", "IMPLEMENTED", "keylume-dsp::engine", "AlgoEngine::update_config(&mut self, config: DspConfig) -> Result<(), DspError>", "valid DspConfig", "Updates thresholds/rebuilds if size changed", "Cond."),
        ("P0", "IMPLEMENTED", "keylume-dsp::engine", "AlgoEngine::process_frame(&mut self, samples: &[f32], ts_ms: u64) -> Option<PitchFrame>", "len == window_size", "Some(PitchFrame) | None", "Yes"),
        ("P0", "IMPLEMENTED", "keylume-dsp::engine", "AlgoEngine::process_pcm(&mut self, pcm: &[f32], cb: impl FnMut(PitchFrame))", "arbitrary PCM slice", "Calls cb per hop", "Yes"),
        ("P0", "IMPLEMENTED", "keylume-dsp::preprocess", "PreprocessState::rms_db(samples: &[f32]) -> f32", "PCM slice", "dBFS (floor -120.0)", "Yes"),
        ("P0", "IMPLEMENTED", "keylume-dsp::preprocess", "PreprocessState::process_into(&mut self, samples: &[f32], out: &mut [f64])", "samples -> HP out", "In-place output buffer", "Yes"),
        ("P0", "IMPLEMENTED", "keylume-dsp::pitch", "SpectralAnalyzer::analyze(&mut self, windowed: &[f32], cfg: &DspConfig) -> (f32, bool)", "Hann-windowed slice", "(flux, is_onset)", "Yes"),
        ("P0", "IMPLEMENTED", "keylume-dsp::pitch", "SpectralAnalyzer::detect(&mut self, hp: &[f64], onset: bool, cfg: &DspConfig) -> Option<PitchEstimate>", "HP f64 slice", "YIN + HPS octave-checked pitch", "Yes"),
        ("P0", "IMPLEMENTED", "keylume-poc::wav", "decode_wav(path) -> Result<DecodedWav, PocError> / write_wav_i16 / synthesize_piano_like", "WAV path / params", "Mono f32 PCM 48 kHz", "No (CLI)"),
        ("P0", "IMPLEMENTED", "keylume-poc::midi", "inspect_midi(path) -> Result<MidiSummary, PocError> / write_poc_midi(path)", ".mid path", "MidiSummary + ScoreSnapshot", "No (CLI)"),
        ("P0", "IMPLEMENTED", "keylume-poc::pitch", "detect_best_note(wav: &DecodedWav, cfg: &DspConfig) -> Result<DetectionSummary, PocError>", "DecodedWav", "Consensus Note + Hz + cents", "No (CLI)"),
        ("P0", "IMPLEMENTED", "keylume-poc::mic", "listen_mic(base_config: &DspConfig) -> Result<(), PocError>", "DspConfig", "Stdout real-time C4/Hz/cents", "No (POC)"),
    ]
    s2 = [
        ("P1", "PLANNED", "keylume-audio", "AudioCapture::start(&mut self, cfg: AudioStreamConfig) -> Result<Consumer<f32>, AudioError>", "Web AudioWorklet / cpal AAudio", "Wait-free PCM stream", "No (setup)"),
        ("P1", "PLANNED", "keylume-storage", "LocalStore::save_calibration / load_calibration", "CalibrationProfile", "Persisted offline config", "No (async)"),
        ("P1", "PLANNED", "keylume-dsp", "CalibrationSession::measure_noise_floor(frames: &[f32]) -> f32", "5s ambient audio", "Recommended noise_gate_db", "No"),
        ("P2", "PLANNED", "keylume-dsp", "ChordEngine::process_chroma(&mut self, samples: &[f32]) -> Option<ChordEstimate>", "PCM slice", "12-bin chromagram + chord", "Yes"),
        ("P2", "PLANNED", "keylume-theory", "identify_chord(notes: &[Note], key: Option<Key>) -> Vec<ChordAnalysis>", "Notes + optional Key", "Root, quality, inversion, Roman", "No"),
        ("P2", "PLANNED", "keylume-theory", "scale_notes(root: Note, scale: ScaleType) -> Vec<Note>", "Root + scale", "Notes for keyboard/staff highlight", "No"),
        ("P3", "PLANNED", "keylume-score", "parse_score(bytes: &[u8], fmt: ScoreFormat) -> Result<ParsedScore, ScoreError>", "MusicXML/MXL/MIDI", "Normalized score + TempoMap", "No"),
        ("P3", "PLANNED", "keylume-score", "TempoMap::tick_to_seconds(&self, tick: u64, speed: f32) -> f64", "tick, speed 0.25..1.5", "Exact playback time", "Yes"),
        ("P3", "PLANNED", "keylume-score", "render_score_svg(score: &ParsedScore, view: &ViewConfig) -> String", "Score + theme/SMuFL", "SVG string for Dioxus", "No"),
        ("P4", "PLANNED", "keylume-dsp", "PolyphonicEngine::transcribe_window(&mut self, pcm_22k: &[f32]) -> Vec<MidiNoteEvent>", "Resampled 22.05 kHz", "Polyphonic notes via Basic Pitch", "Worker"),
        ("P4", "PLANNED", "keylume-practice", "WaitModeController::step(&mut self, detected: &[Note], dt_ms: u64) -> CursorAction", "Detected notes", "Advance / Hold / WrongHint", "No"),
        ("P5", "PLANNED", "apps/android", "AndroidPlatform::request_mic_and_wakelock() -> Result<(), PlatformError>", "Android runtime", "RECORD_AUDIO + keep screen on", "No"),
        ("P6", "PLANNED", "keylume-practice", "OnlineDtwFollower::update(&mut self, live_chroma: &[f32; 12]) -> ScorePosition", "Live 12-bin chroma", "Rubato-tracked beat/measure", "No"),
        ("P6", "PLANNED", "keylume-theory", "suggest_fingering(notes: &[ScoreNote], hand: Hand) -> Vec<u8>", "Notes + Hand", "Optimal finger numbers 1..=5", "No"),
    ]
    add_data_sheet(wb, "01_Core_and_DSP_P0", "Các API đã triển khai ở Phase 0", ["Phase", "Status", "Module", "Function Signature", "Inputs", "Outputs / Errors", "RT Safe?"], s1, [8, 14, 24, 52, 22, 32, 12], {3, 4})
    add_data_sheet(wb, "02_Planned_APIs_P1_P6", "Các API dự kiến cho Phase 1–6", ["Phase", "Status", "Crate", "Planned Signature", "Inputs", "Outputs", "RT Safe?"], s2, [8, 13, 20, 52, 24, 34, 12], {3, 4})
    finalize_book(
        wb, idx,
        [("01_Core_and_DSP_P0", "API đã triển khai ở Phase 0 (23 nhóm hàm)", len(s1)),
         ("02_Planned_APIs_P1_P6", "API dự kiến cho Phase 1–6", len(s2))],
        "Khởi tạo API List đầy đủ hàm Phase 0 (đối chiếu từ mã nguồn) và lộ trình Phase 1–6.",
        OUT_DIR / "keylume-api-list-v0.0.1.xlsx",
    )


# === 6. WORKBOOK 4: DATA DICTIONARY =========================================
def build_data_dictionary():
    wb, idx = init_book(
        "KEYLUME-DOC-XLS-DATA-001",
        "Data Dictionary (Structs, Enums, Storage Schemas & Constants)",
        "Từ điển dữ liệu chuẩn cho toàn bộ Keylume: kiểu dữ liệu, đơn vị đo, miền giá trị hợp lệ và schema lưu trữ.",
    )
    s1 = [
        ("P0", "IMPLEMENTED", "DspConfig", "sample_rate", "u32", "Hz (> 0), mặc định 48_000", "Tần số lấy mẫu đầu vào"),
        ("P0", "IMPLEMENTED", "DspConfig", "noise_gate_db", "f32", "dBFS [-120.0..0.0], mặc định -45.0", "Ngưỡng mở cổng chống nhiễu phòng"),
        ("P0", "IMPLEMENTED", "DspConfig", "clarity_min", "f32", "[0.0..1.0], mặc định 0.70", "Độ tin cậy tối thiểu chấp nhận f0"),
        ("P0", "IMPLEMENTED", "DspConfig", "a4_hz", "f32", "Hz [435.0..446.0], mặc định 440.0", "Chuẩn cao độ nốt A4 của đàn piano cơ"),
        ("P0", "IMPLEMENTED", "DspConfig", "high_pass_hz", "f32", "Hz (> 0), mặc định 25.0", "Cắt rung hạ âm dưới A0 (27.5 Hz)"),
        ("P0", "IMPLEMENTED", "DspConfig", "window_size / hop_size", "usize", "0 < hop <= window (2048 / 512)", "Kích thước cửa sổ FFT/YIN & bước trượt"),
        ("P0", "IMPLEMENTED", "DspConfig", "debounce_frames / onset_flux_min / hps_octave_ratio", "u8 / f32 / f32", "3 / 0.06 / 1.25", "Chống nhiễu biên, bắt búa gõ, lọc hài âm R1"),
        ("P0", "IMPLEMENTED", "Note", "midi", "u8", "0..=127 (C4=60, A4=69)", "Số hiệu nốt MIDI chuẩn"),
        ("P0", "IMPLEMENTED", "PitchFrame", "freq_hz, cents, clarity, rms_db, onset, timestamp_ms", "f32/f32/f32/f32/bool/u64", "cents ∈ [-50, +50], rms_db <= 0", "Kết quả phân tích một frame âm thanh"),
        ("P0", "IMPLEMENTED", "Chord", "notes, quality", "Vec<Note>, ChordQuality", "1..=8 nốt; Major/Minor/Dim/Aug/Sus2/Sus4/Dom7/Maj7/Min7", "Hợp âm & thể đảo (inversion)"),
        ("P0", "IMPLEMENTED", "ScoreNote", "start_tick, duration_ticks, midi, velocity, hand", "u64, u64, u8, u8, Hand", "duration >= 1, Hand::Left/Right/Both", "Một nốt trong bản nhạc chuẩn"),
        ("P0", "IMPLEMENTED", "ScoreSnapshot", "title, bpm, ppq, notes", "String, f32, u16, Vec<ScoreNote>", "bpm > 0, ppq > 0", "Ảnh chụp cấu trúc bản nhạc dùng chung"),
        ("P0", "IMPLEMENTED", "DecodedWav / DetectionSummary / MidiSummary", "sample_rate, samples / note_name, cents / ppq, tracks", "Structs (keylume-poc)", "PCM mono [-1.0..1.0]", "Kiểu dữ liệu đầu ra của CLI POC"),
    ]
    s2 = [
        ("P1", "PLANNED", "IndexedDB: keylume_prefs", "a4_hz, noise_gate_db, clarity_min, note_labeling, theme", "JSON / Key-Value", "Cục bộ thiết bị", "Lưu cấu hình calibration & giao diện offline"),
        ("P1", "PLANNED", "IndexedDB/OPFS: keylume_scores", "id, title, format, raw_bytes, parsed_meta, created_at", "Blob + Metadata", "Do user tự nhập", "Kho sheet .musicxml/.mxl/.mid lưu offline"),
        ("P3", "PLANNED", "IndexedDB: keylume_assets", "sf2_piano, smufl_font_leland, basic_pitch_onnx (P4)", "OPFS / Cache API", "Checksum SHA-256", "Cache model & font dùng offline"),
        ("P4", "PLANNED", "PracticeSession", "score_id, started_at, accuracy_pct, avg_offset_ms, weak_bars", "Struct + LocalStore", "100% private on-device", "Lịch sử luyện tập & heatmap ô nhịp sai"),
        ("P5", "PLANNED", "SQLite (Android): keylume.db", "prefs, scores, practice_sessions, measure_stats", "Relational tables", "Thư mục app nội bộ", "Ánh xạ từ trait LocalStore sang Android"),
        ("P6", "PLANNED", "DtwCursorState", "score_tick, confidence, tempo_ratio, window_bounds", "Struct (practice)", "Online DTW state", "Theo dõi vị trí bản nhạc khi đánh rubato"),
    ]
    s3 = [
        ("P0", "IMPLEMENTED", "DEFAULT_A4_HZ / MIN..MAX_MIDI_NOTE", "440.0 / 0..=127", "keylume-core::pitch", "Hằng số chuẩn cao độ"),
        ("P0", "IMPLEMENTED", "SILENCE_DBFS / FIXTURE_SAMPLE_RATE", "-120.0 / 48_000", "keylume-dsp / keylume-poc", "Ngưỡng sàn im lặng & sample rate fixture"),
        ("P0", "IMPLEMENTED", ".wav / .mid", "16-bit PCM RIFF / SMF format 0,1", "symphonia / midly", "Định dạng đầu vào Phase 0"),
        ("P3", "PLANNED", ".musicxml / .mxl / .sf2", "XML / Compressed MXL / SoundFont2", "acorde-io / rustysynth", "Định dạng bản nhạc & tiếng đàn offline"),
        ("P4", "PLANNED", "nmp.onnx / .woff2", "Basic Pitch ONNX / SMuFL Leland", "tract / Dioxus assets", "Model AI (Apache-2.0) & Font (SIL OFL 1.1)"),
    ]
    add_data_sheet(wb, "01_Core_Structs_P0", "Structs, Enums & Fields đã cài đặt (Phase 0)", ["Phase", "Status", "Struct / Enum", "Field(s)", "Data Type", "Unit / Range / Default", "Mô tả"], s1, [8, 14, 24, 30, 22, 34, 38], {3, 4, 5})
    add_data_sheet(wb, "02_Planned_Models_P1_P6", "Models & Storage Schemas dự kiến (Phase 1–6)", ["Phase", "Status", "Model / Store", "Fields / Columns", "Type / Storage", "Scope / Integrity", "Mục đích"], s2, [8, 13, 28, 36, 20, 24, 38], {3, 4})
    add_data_sheet(wb, "03_Constants_and_Formats", "Hằng số cốt lõi & Định dạng file hỗ trợ", ["Phase", "Status", "Tên hằng số / Định dạng", "Giá trị / Đặc tả", "Nguồn / Crate", "Ghi chú"], s3, [8, 14, 32, 30, 26, 40], {3, 4, 5})
    finalize_book(
        wb, idx,
        [("01_Core_Structs_P0", "Structs & Enums Phase 0 (13 nhóm)", len(s1)),
         ("02_Planned_Models_P1_P6", "Storage Schemas & Models Phase 1–6", len(s2)),
         ("03_Constants_and_Formats", "Hằng số & Định dạng file", len(s3))],
        "Khởi tạo Data Dictionary cho toàn bộ dữ liệu Core/DSP Phase 0 và Storage Phase 1–6.",
        OUT_DIR / "keylume-data-dictionary-v0.0.1.xlsx",
    )


def main():
    build_component_list()
    build_interface_list()
    build_api_list()
    build_data_dictionary()


if __name__ == "__main__":
    main()
