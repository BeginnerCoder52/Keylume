# Keylume — Kiến trúc hệ thống (Architecture)

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-DEV-001` |
| **Phiên bản tài liệu** | **`v0.0.1.1`** |
| **Trạng thái** | `Baseline` |
| **Đối tượng đọc** | `DEV` |
| **Nguồn chuẩn (SoT)** | `docs/dev/00-master-plan.md` §2, §3 |
| **Cập nhật lần cuối** | `2026-12-27` |

## 1 Mục đích & Phạm vi

Đặc tả cấu trúc crate, ranh giới trait và luồng dữ liệu âm thanh giữa **Web Offline PWA (Phase 1–4)** và **Android Native (Phase 5)**, dùng chung 100% core Rust. Chi tiết sơ đồ tổng thể xem `00-master-plan.md` §3.

## 2 Cấu trúc Workspace & trách nhiệm crate

| Crate | Trách nhiệm | Phase |
| :--- | :--- | :---: |
| `keylume-core` | Kiểu dữ liệu chung: `Note`, `Chord`, `PitchFrame`, `ScoreSnapshot`, hằng số & ánh xạ Hz ↔ MIDI/cents | P0 |
| `keylume-dsp` | Calibration A4, Noise Gate, Onset, YIN/MPM, HPS, Chromagram, Basic Pitch | P0–P4 |
| `keylume-theory` | Nốt, hợp âm, âm giai, quãng, giọng (Key), bậc La Mã | P2–P3 |
| `keylume-score` | Đọc MIDI/MusicXML, `TempoMap`, layout SVG, tách tay Trái/Phải | P3 |
| `keylume-practice` | Metronome, Wait-Mode, A–B Loop, chấm điểm, Online DTW | P4–P6 |
| `keylume-audio` | `trait AudioCapture` + rustysynth playback & metronome | P1 |
| `keylume-storage` | `trait LocalStore` (IndexedDB/OPFS trên Web, SQLite/FS trên Android) | P1 |
| `apps/web` | Dioxus Web + Service Worker (PWA offline) + AudioWorklet | P1 |
| `apps/android` | Dioxus Mobile → APK (`cpal` AAudio + wakelock) | P5 |

> Ở Phase 0 chỉ bật `crates/keylume-core` và `crates/keylume-dsp`; các member còn lại được thêm đúng Phase tương ứng để giữ `cargo check --workspace` luôn xanh.

## 3 Trừu tượng hóa nền tảng (Rust trait)

| Tầng | Web Offline (PWA + WASM) | Android Native (Phase 5) | Trait / Điểm dùng chung |
| :--- | :--- | :--- | :--- |
| Thu mic | Web Audio API + `AudioWorklet` (`localhost`/HTTPS) | `cpal` + **AAudio** (API 26+) | `trait AudioCapture` (`keylume-audio`) |
| DSP nặng | Web Worker + WASM SIMD (`rustfft`, `basic-pitch-rs` + `tract`) | Thread nền native (NEON SIMD, `tract`) | `keylume-dsp` |
| Lưu trữ | IndexedDB / OPFS | Thư mục cục bộ app + SQLite | `trait LocalStore` (`keylume-storage`) |
| App Shell | Service Worker cache HTML/WASM/ONNX/`.sf2` | Đóng gói sẵn trong APK/AAB | Dioxus build target |

## 4 Luồng dữ liệu thời gian thực (Real-time safe)

```text
Mic (AudioWorklet / cpal AAudio)
  → rtrb/ringbuf (wait-free SPSC, KHÔNG alloc/Mutex trong callback)
  → Onset Gate + Calibration (A4 Hz) + High-Pass 25 Hz
  → Monophonic Pitch (YIN/MPM) / HPS / Chromagram / Basic Pitch
  → keylume-core (PitchFrame → Note/Chord) → Theory → Practice
  → UI Dioxus (Grand Staff SVG + Bàn phím ảo 88 phím) + Store
```

- Mọi tham số nhạy cảm nằm trong `DspConfig` (`00-master-plan.md` §5); `process()` của engine DSP cấp phát buffer 1 lần ở `new()` (`07-code-templates-and-loc-guide.md` §3).
- Không trộn đơn vị `ticks/beats` và `seconds`; `TempoMap` được xây sớm trong `keylume-score` (`00-master-plan.md` §12.3).

## 5 Ranh giới Phase 0 → Phase 1

Phase 0 kết thúc khi CLI đọc WAV mẫu in đúng `C4 / Hz / cents` cho `C3–C6` và test `.mid` bằng `midly` chạy xanh (`00-master-plan.md` §6). Từ Phase 1, `keylume-core` + `keylume-dsp` được gọi từ `apps/web` qua `AudioCapture` và Web Worker mà không đổi logic DSP.

## 6 Bảng kiểm kê kiến trúc chi tiết (Excel Workbooks)

Toàn bộ phân rã thành phần, ranh giới trait, API đã/dự kiến cài đặt và từ điển dữ liệu được duy trì tại `dist/docs/` theo chuẩn `10-document-formatting-standard.md` §5:

- `dist/docs/keylume-component-list-v0.0.1.xlsx` — Crates, modules, processing blocks, UI & tooling theo `P0–P6`
- `dist/docs/keylume-interface-list-v0.0.1.xlsx` — Traits, luồng real-time `rtrb`/threads & external adapters
- `dist/docs/keylume-api-list-v0.0.1.xlsx` — Chữ ký hàm `P0` đã cài đặt & `P1–P6` dự kiến
- `dist/docs/keylume-data-dictionary-v0.0.1.xlsx` — Structs, enums, miền giá trị, storage schemas & hằng số

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.1` | `2026-12-27` | `Initial` | Ghi nhận cấu trúc workspace 7 crates + 2 apps, 2 trait nền tảng, luồng real-time lock-free và ranh giới Phase 0 → Phase 1 theo Master Plan §2–§3. |
| `v0.0.1.1` | `2026-12-28` | `TINY` | Bổ sung liên kết tới 4 bảng kiểm kê kiến trúc Excel (`component_list`, `interface_list`, `API_list`, `data_dictionary`) tại `dist/docs/`. |
