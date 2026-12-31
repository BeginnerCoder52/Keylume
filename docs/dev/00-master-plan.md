# KEYLUME — Kế hoạch dài hạn & Đặc tả nền tảng (100% Rust)

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-PLAN-001` |
| **Phiên bản tài liệu** | **`v0.0.5.3`** *(Slow Versioning)* |
| **Trạng thái** | `Baseline — Sẵn sàng vào Phase 1` |
| **Nền tảng phát triển** | CachyOS Linux (`fish`) · Ubuntu/Debian (`bash`) |
| **Thư mục dự án** | `/home/richardmelvin52/PROJECTS/Keylume` |
| **Nguồn chuẩn (Source of Truth)** | `docs/dev/00-master-plan.md` (Markdown) |
| **Bản phát hành đọc (Snapshot)** | `dist/docs/keylume-master-plan-v0.0.5.3.docx` *(bản cũ ở `ARCHIVES/docs/`)* |
| **Giấy phép dự kiến** | `MIT OR Apache-2.0` *(kiểm tra tự động bằng `cargo-deny`)* |
| **Ngày phát hành** | `2026-12-26` |

> **Tóm tắt quyết định cốt lõi:**
>
> - **Tên ứng dụng:** **Keylume** (*Key* + *Lume* — gợi cảm giác từng phím đàn & nốt nhạc được "soi sáng" khi bạn chơi). *(Tên dự phòng: Clefia.)*
> - **Đàn mục tiêu:** **Piano cơ (Acoustic Piano)** — **Microphone-first**, không cần dây MIDI (giữ trait mở nếu sau này mở rộng MIDI).
> - **Công nghệ & Nền tảng:** **100% Rust** — xây dựng **Web Offline-first (PWA + WASM bằng Dioxus)** trước, sau đó đóng gói thành **Android App** dùng chung toàn bộ core Rust & UI.
> - **Chiến lược phiên bản:** **Tăng cực chậm và chi tiết** (`v0.0.1` → `v0.0.1.1` → `v0.0.2`), chỉ nâng lên `v1.0.0` khi cả Web Offline lẫn Android hoàn thiện ổn định.

---

## 0 Tóm tắt điều hành, Tầm nhìn & Phạm vi

### 0.1 Tầm nhìn sản phẩm

**Keylume** là ứng dụng học piano **chạy cục bộ 100% trên thiết bị** giúp người chơi piano cơ:

1. **Nghe & nhận diện trực tiếp nốt nhạc** khi đánh đàn, ánh xạ tức thì sang **phím đàn ảo** và **vị trí nốt trên khuông nhạc đôi (Grand Staff: khóa Sol + khóa Fa)**.
2. **Hiểu sâu mọi thành phần của bản nhạc** qua trình **Sheet Music / MIDI Analyzer** (nốt, quãng, hợp âm, thể đảo, bậc La Mã, giọng, nhịp, tempo, tách tay Trái/Phải).
3. **Luyện tập bài hát yêu thích theo từng nhịp** ngay trên piano cơ (Metronome, Wait-Mode, A–B Loop, chấm điểm độ lệch nhịp và về sau bám theo tốc độ đánh tự nhiên bằng Online DTW).

### 0.2 Trong phạm vi (In-Scope) vs Ngoài phạm vi (Out-of-Scope / Non-Goals)

| Trong phạm vi (In-Scope) | Ngoài phạm vi giai đoạn đầu (Non-Goals) |
| :--- | :--- |
| Piano cơ thu bằng microphone (calibration A4, noise gate, lọc hài âm) | Không yêu cầu cloud server, tài khoản đăng nhập hay mạng Internet |
| 100% logic & DSP viết bằng Rust thuần (không Python/JS cho lõi xử lý) | Không xây dựng mạng xã hội chia sẻ sheet nhạc (tránh rủi ro bản quyền) |
| Web Offline PWA (Dioxus + WASM + Service Worker + IndexedDB/OPFS) | Không ưu tiên iOS / Desktop thương mại cho đến khi xong Android |
| Đóng gói Android (AAudio qua `cpal` + lưu trữ cục bộ SQLite/FS) | Không phụ thuộc dịch vụ AI cloud trả phí hay API bên ngoài |
| Nhập file cục bộ `.musicxml`, `.mxl`, `.mid` (và `.wav`/`.mp3` ở Phase 6) | Không tối ưu cho các nhạc cụ ngoài piano (guitar, violin, kèn...) ở v0.x |

---

## 1 Yêu cầu phi chức năng (NFR), Quyền riêng tư & Bảo mật

### 1.1 Chỉ tiêu chất lượng mục tiêu (Quality Targets)

| Nhóm NFR | Chỉ tiêu mục tiêu | Cách kiểm chứng |
| :--- | :--- | :--- |
| **Độ trễ nhận diện đơn âm (Mic)** | **≤ 60–100 ms** trên laptop (Web AudioWorklet), **≤ 120 ms** trên Android AAudio | Test tự động với click/note latency + log `benchmark-log.md` |
| **Độ chính xác đơn âm (C3–C6)** | **≥ 97%** đúng nốt, tỉ lệ nhảy quãng 8 **≤ 2%** trong phòng yên tĩnh vừa | Golden WAV regression suite (`fixtures/audio/`) |
| **Độ chính xác hợp âm (Mic)** | **≥ 85%** hợp âm trưởng/thứ/7 cơ bản (Chromagram / Arpeggio mode); tăng thêm ở Phase 4 với Basic Pitch | Test hồi quy trên bộ WAV hợp âm `p/mf/f` |
| **Độ mượt UI** | **60 fps** khi cập nhật bàn phím ảo, phổ tần, con trỏ sheet (không block main thread) | Web Worker / AudioWorklet + profiling Chrome DevTools |
| **Khởi chạy Offline** | **100%** tính năng cốt lõi hoạt động khi tắt Wi-Fi sau lần tải/cài đặt đầu tiên | Checklist offline smoke test trước mỗi release |
| **Kích thước gói phát hành** | Shell WASM MVP **≤ 5 MB** (chưa tính model ONNX / `.sf2` cache tùy chọn) | Kiểm tra artifact size sau mỗi build release |
| **Bộ nhớ thực thi (RAM)** | **≤ 250 MB** ở Phase 1–3; **≤ 600 MB** khi bật Basic Pitch (Phase 4) | Đo trên Chromium & Android máy tầm trung |
| **Không giật/treo audio** | **0** lời gọi `malloc`/lock `Mutex` bên trong callback thu âm thời gian thực | Code review + tách lock-free `rtrb` |

### 1.2 Quyền riêng tư & Bảo mật (Privacy-by-Design)

- **100% On-Device Processing:** Tín hiệu microphone được xử lý hoàn toàn trong RAM của thiết bị. **Không ghi âm nền, không gửi audio lên bất kỳ máy chủ nào, không gắn SDK theo dõi (telemetry).**
- **Quyền tối thiểu:** Chỉ xin quyền `RECORD_AUDIO` khi người dùng chủ động nhấn nút *Bắt đầu nghe*; luôn hiển thị chỉ báo trạng thái mic rõ ràng.
- **Dữ liệu cục bộ do người dùng làm chủ:** Toàn bộ sheet nhạc `.musicxml`/`.mid`, bản thu test và lịch sử tập luyện nằm trên thiết bị (IndexedDB/OPFS hoặc Android storage), có chức năng **xóa sạch / xuất sao lưu** một chạm.
- **Tôn trọng bản quyền:** Ứng dụng không phát tán sheet nhạc có bản quyền; người dùng tự nhập file hợp pháp (ví dụ tự tạo bằng MuseScore hoặc từ kho công cộng/public domain).

---

## 2 Chiến lược Offline-first Web (PWA) → Android cho Piano cơ

Toàn bộ phần xử lý âm thanh, nhạc lý, đọc sheet, phát âm thanh SoundFont và lưu trữ đều nằm **ngay trên thiết bị (local-first, không cần server backend)**.

| Tầng | Web Offline (PWA + WASM) — Phase 1–4 | Android Native — Phase 5 | Trừu tượng hóa (Rust trait) |
| :--- | :--- | :--- | :--- |
| **Thu âm Microphone** | Web Audio API + `AudioWorklet` (yêu cầu `localhost` hoặc `HTTPS`) | `cpal` với **AAudio** backend (Android 8.0 / API 26+) | `trait AudioCapture` |
| **Xử lý DSP / AI nặng** | Dedicated **Web Worker** + WASM SIMD (`rustfft`, `basic-pitch-rs` + `tract`) | Thread nền native (NEON SIMD, `tract`) | `keylume-dsp` (dùng chung) |
| **Lưu file nhạc & lịch sử** | **IndexedDB / OPFS** (`.musicxml`, `.mxl`, `.mid`, `.mp3`, `.sf2`) | Thư mục cục bộ app + SQLite | `trait LocalStore` |
| **Offline App Shell** | **Service Worker** cache toàn bộ HTML/WASM/ONNX/`.sf2` | Đóng gói sẵn trong APK/AAB | `Dioxus` build target |
| **UI 100% Rust** | **Dioxus Web** (SVG Grand Staff + bàn phím ảo 88 phím) | **Dioxus Mobile** (tối ưu màn hình ngang tablet) | `apps/web` & `apps/android` |

> **Đặc thù kỹ thuật khi tối ưu cho Piano cơ (Microphone-first):**
>
> 1. **Chỉnh chuẩn cao độ (Calibration):** Cho phép chỉnh `A4 = 440 Hz / 442 Hz`, **Noise Gate** và **Clarity Threshold**.
> 2. **Xử lý hài âm & độ ngân (Overtones & Sustain):** Dây đàn piano phát hài âm bậc 2/3 mạnh dễ gây nhảy quãng 8 → dùng **Onset Detection** + **HPS / Sub-harmonic Check**.
> 3. **Nâng cấp đa âm từng bậc:** Đơn âm (`pitch-detection` / `pitch-detector`) → Hợp âm qua mic (`chord_detector`) → Đa âm AI offline (`basic-pitch-rs` + `tract`).
> 4. **Đo độ trễ thực tế:** Có sẵn màn hình đo/bù trễ micro (**ms offset**) cho Wait-Mode và chấm điểm nhịp.

---

## 3 Kiến trúc hệ thống tổng thể (100% Rust)

```mermaid
flowchart LR
    subgraph Input["1. Đầu vào (Acoustic-first)"]
        MIC["Microphone (AudioWorklet / cpal AAudio)"]
        FILE["File cục bộ (.mid, .musicxml, .mxl, .wav/.mp3)"]
        OPT["(Tùy chọn sau này) MIDI Keyboard"]
    end

    subgraph RT["2. Tầng thời gian thực (Offline & Lock-free)"]
        RB["Ring Buffer (rtrb / ringbuf)"]
        ONSET["Onset Gate + Calibration (A4 Hz)"]
        RES["Resampler (rubato) + Decoder (symphonia)"]
    end

    subgraph Core["3. Keylume Core Engine (Pure Rust)"]
        MONO["Monophonic Pitch (pitch-detection / pitch-detector)"]
        POLY["Polyphonic Offline AI (basic-pitch-rs + tract)"]
        CHORD["Audio Chord (chord_detector / Chromagram)"]
        THEORY["Music Theory (tonal_rs / rust-music-theory / mt-rs)"]
        SCORE["Score Model & Parser (midly / acorde)"]
        DTW["Score Follower (dtw-rs / Online DTW)"]
    end

    subgraph Output["4. Hiển thị, Lưu trữ & Âm thanh"]
        SHEET["Sheet Music SVG (acorde-render-svg)"]
        KEYS["Virtual 88-Key Piano & Falling Notes"]
        SYNTH["Playback / Metronome (rustysynth)"]
        STORE["Offline Store (IndexedDB/OPFS / SQLite)"]
    end

    MIC --> RB --> ONSET --> MONO
    ONSET --> POLY
    ONSET --> CHORD
    OPT -.-> THEORY
    FILE --> STORE
    FILE --> RES --> POLY
    FILE --> SCORE
    MONO --> THEORY
    POLY --> THEORY
    CHORD --> THEORY
    THEORY --> DTW
    SCORE --> DTW
    SCORE --> SHEET
    SCORE --> KEYS
    SCORE --> SYNTH
    DTW --> SHEET
    DTW --> KEYS
    STORE --> SCORE
```

### Cấu trúc thư mục Workspace (`keylume/`)

```text
Keylume/
├── Cargo.toml                  # Workspace root (shared workspace.package.version)
├── justfile                    # Trình chạy kiểm tra & phát hành tự động
├── deny.toml                   # Chính sách license / security / bans cho cargo-deny
├── scripts/gen-changelog.sh    # Sinh CHANGELOG.md từ Conventional Commits (SHA-256 safe)
├── README.md / CHANGELOG.md / CONTRIBUTING.md / SECURITY.md
├── crates/
│   ├── keylume-core/           # Kiểu dữ liệu chung: Note, Chord, PitchFrame, ScoreSnapshot
│   ├── keylume-dsp/            # Calibration, Onset, Pitch, HPS, Chromagram, Basic Pitch
│   ├── keylume-theory/         # Nốt, hợp âm, âm giai, quãng, giọng (Key), Roman numeral
│   ├── keylume-score/          # Đọc MIDI/MusicXML, TempoMap, layout SVG, tách tay Trái/Phải
│   ├── keylume-practice/       # Metronome, Wait-Mode, A-B Loop, chấm điểm, Online DTW
│   ├── keylume-audio/          # Trait AudioCapture + rustysynth playback & metronome
│   └── keylume-storage/        # Trait LocalStore (Web IndexedDB/OPFS, Android SQLite/FS)
├── apps/
│   ├── web/                    # Dioxus Web + Service Worker (PWA offline) + AudioWorklet
│   └── android/                # Dioxus Mobile -> APK (cpal AAudio + wakelock)
├── fixtures/
│   ├── audio/                  # WAV piano cơ chuẩn (golden regression fixtures)
│   └── scores/                 # File .musicxml/.mxl/.mid mẫu để test
├── assets/
│   └── fonts/                  # SMuFL music fonts (music/) & text fonts (text/) mã nguồn mở
├── scripts/                    # Script tự động setup & kiểm tra (Ubuntu, CachyOS, Gates)
│   ├── setup-ubuntu.sh         # Cài tool tự động trên Ubuntu/Debian (--with-web/--with-android)
│   ├── setup-cachyos.fish      # Cài tool tự động trên CachyOS/Arch (fish)
│   ├── check-docs.sh           # Kiểm tra governance, ARCHIVES, DOCX ZIP/XML, lint/spell/link
│   ├── check-loc.sh            # Kiểm tra Soft LOC Budget & header comment section
│   └── verify-gate.sh          # Chạy tự động 3 cấp: fast / pr / release <vX.Y.Z>
├── docs/
│   ├── user/                   # Tài liệu hướng dẫn người dùng cuối
│   └── dev/                    # Master Plan, Architecture, Specs, UI/Fonts, ADRs, Logs
├── dist/docs/                  # CHỈ giữ bản xuất .docx mới nhất hiện hành (không gắn ngày)
└── ARCHIVES/
    └── docs/                   # Lưu trữ toàn bộ các phiên bản tài liệu cũ (v0.0.1, v0.0.2...)
```

---

## 4 Website tham khảo & Kho thư viện Rust có sẵn

### 4.1 Website & sản phẩm tham khảo (Học hỏi UX & Tính năng)

| Nhóm | Website / Ứng dụng | Điểm mạnh nên tham khảo |
| :--- | :--- | :--- |
| **Học nhạc lý & đọc nốt** | [musictheory.net](https://www.musictheory.net) | Chuẩn vàng miễn phí về nhận diện nốt khóa Sol/Fa, dấu hóa, âm giai, quãng, giọng. Giao diện sạch, tùy biến cao. |
| **Học nhạc lý tương tác** | [musicca.com](https://www.musicca.com) | Thiết kế hiện đại, gamification nhẹ, công cụ minh họa hợp âm trên bàn phím rất trực quan. |
| **Kho Sheet Music lớn nhất** | [musescore.com](https://musescore.com) | Thư viện bản nhạc cộng đồng lớn, trình phát đồng bộ con trỏ từng ô nhịp. |
| **Luyện đọc sheet + chấm điểm** | [pianomarvel.com](https://pianomarvel.com) | Chia nhỏ đoạn tập (slice/chunk), chấm điểm nốt & nhịp rõ ràng. |
| **Visualizer rơi nốt + Sheet** | [pianotify.com](https://pianotify.com) & [tuneonmusic.com](https://tuneonmusic.com) | Xem trước bài hát trên web với falling notes kết hợp bản nhạc. |
| **Practice web hiện đại** | [pianamo.app](https://pianamo.app) & [the-ultimate-piano.com](https://www.the-ultimate-piano.com) | Falling notes, biểu đồ hợp âm, phản hồi qua mic ngay trên trình duyệt. |
| **Tham khảo render sheet (JS)** | [opensheetmusicdisplay.org](https://opensheetmusicdisplay.org) | Học thiết kế **Cursor API** (tiến/lùi theo nhịp, đổi màu nốt đúng/sai) khi triển khai trên `acorde`. |
| **Chuyển audio → sheet** | [muspal.com](https://muspal.com) | Luồng phản hồi từng ô nhịp (bar-by-bar feedback) trên bản nhạc người dùng tự nhập. |
| **Phần mềm kinh điển** | **Synthesia** & **MIDISheetMusic** | Wait-Mode, màu theo tay/ngón, chuyển MIDI thành bản nhạc cuộn ngang. |

### 4.2 Nhận diện nốt đơn âm (Monophonic Pitch Detection)

| Crate / Repo | Thuật toán chính | Phù hợp cho |
| :--- | :--- | :--- |
| [pitch-detection](https://github.com/alesgenova/pitch-detection) | **YIN**, **McLeod Pitch Method (MPM)**, **Autocorrelation** | Phase 1: nhận diện nốt đơn ổn định, dễ tích hợp. |
| [pitch-detector](https://crates.io/crates/pitch-detector) | `HannedFftDetector` (FFT) + ánh xạ tần số → `NoteName`, **cents**, hints | Dò nốt kèm độ lệch cao/thấp & quiz đọc nốt. |
| [pyin-rs](https://github.com/Sytronik/pyin-rs) | Bản port Rust của **pYIN** | Theo dõi cao độ mượt cho cả bản ghi âm lẫn phân tích file. |
| [autopitch](https://github.com/paramako/autopitch) | Zero-dependency, tối ưu độ trễ thấp | Tích hợp gọn nhẹ cho WASM/nhúng. |

### 4.3 Nhận diện đa âm & hợp âm từ Audio (Polyphonic Piano)

| Crate / Repo | Công nghệ | Điểm nổi bật |
| :--- | :--- | :--- |
| [basic-pitch-rs](https://github.com/AThevon/basic-pitch-rs) | Port thuần Rust của **Spotify Basic Pitch** (`tract` hoặc `ort`) | **Mạnh nhất cho đa âm:** audio → MIDI có pitch bend, hỗ trợ **CLI & WASM**, nhanh hơn thời gian thực. |
| [superduper_transcribe](https://crates.io/crates/superduper_transcribe) | Nhúng model ONNX Basic Pitch (`nmp.onnx`) chạy trên **`tract`** thuần Rust | Phiên âm đa âm (`Mode::Any`) không cần C++ ONNX Runtime. |
| [chord_detector](https://github.com/VannRR/chord_detector) | Thuật toán Adam Stark (**12-bin Chromagram**) | Rất nhẹ, đoán hợp âm trực tiếp từ mic với độ trễ thấp. |
| **HPS tự viết + [rustfft](https://crates.io/crates/rustfft)** | Harmonic Product Spectrum (hỗ trợ AVX/NEON/WASM SIMD) | Kiểm soát tối ưu cho 2–4 nốt trong khoảng `C2–B6`. |

### 4.4 Nhạc lý & Nhận diện Hợp âm, Âm giai, Quãng (Symbolic Theory)

| Crate / Repo | Tính năng chính | Khi nào dùng? |
| :--- | :--- | :--- |
| [tonal_rs](https://github.com/TvrtkoM/tonal_rs) | Port của **Tonal.js**: `chord`, `chord_type`, `chord_detect`, scale, mode, interval, `pcset`, **Roman numeral analysis** | **Lựa chọn số 1** để nhận diện hợp âm & giải thích nhạc lý. |
| [rust-music-theory](https://github.com/ozankasikci/rust-music-theory) | Scales, modes, triads, extended chords (`"Cmaj9#11/G"`), intervals | Tạo bài tập, dựng hợp âm & âm giai nhanh. |
| [mt-rs](https://github.com/music-comp/mt-rs) | Quãng 0–24 semitone, **inversions**, Roman numeral, **secondary dominants**, voice leading, Forte numbers, đối âm | Phase 3 (**Sheet Music Analyzer chuyên sâu**). |
| [kord](https://github.com/twitchax/kord) | Thư viện + CLI nhạc lý có hỗ trợ **WASM** | Tham khảo cách đóng gói API nhạc lý lên web. |

### 4.5 Đọc/Ghi MIDI, MusicXML & Render Sheet Music

| Crate / Repo | Vai trò | Lưu ý "100% Rust" |
| :--- | :--- | :--- |
| [acorde](https://github.com/kent-tokyo/acorde) | Đọc/ghi **MusicXML / MXL, MIDI, ABC, MEI, Guitar Pro** (`acorde-io`), model (`acorde-core`), layout (`acorde-layout`), xuất **SVG** (`acorde-render-svg`), sẵn **WASM** (`acorde-wasm`) | **Thuần Rust 100%** — thay thế OpenSheetMusicDisplay không cần JS/C++. |
| [midly](https://crates.io/crates/midly) | Parser/Encoder `.mid` siêu nhanh, ít cấp phát bộ nhớ, hỗ trợ `no_std` | Xử lý thô byte MIDI chi tiết (tempo map, velocity, CC64 pedal). |
| [musicxml](https://crates.io/crates/musicxml) | Đọc/ghi `.musicxml` & `.mxl` chuyên biệt | Phương án dự phòng khi cần truy cập XML gốc. |
| [midir](https://github.com/Boddlnagg/midir) & [wmidi](https://crates.io/crates/wmidi) | MIDI I/O thời gian thực & parser zero-allocation | Giữ dự phòng cho trait mở nếu sau này thêm đàn điện. |
| [verovio](https://crates.io/crates/verovio) | Binding Rust tới Verovio (C++) | *Chỉ tham khảo dự phòng*; ưu tiên **`acorde`**. |

### 4.6 Âm thanh thời gian thực, Playback & Score Following

| Crate / Repo | Vai trò |
| :--- | :--- |
| [cpal](https://crates.io/crates/cpal) | Audio I/O đa nền tảng chuẩn Rust — hỗ trợ **Android AAudio** (API 26+), Linux (ALSA), Windows, macOS. |
| [rtrb](https://crates.io/crates/rtrb) / [ringbuf](https://crates.io/crates/ringbuf) | Wait-free / lock-free SPSC ring buffer — truyền audio an toàn giữa audio thread & DSP/UI. |
| [rubato](https://crates.io/crates/rubato) | Chuyển đổi sample rate thời gian thực (vd `48 kHz` → `22.05 kHz` cho Basic Pitch). |
| [symphonia](https://crates.io/crates/symphonia) | Giải mã MP3, WAV, FLAC, OGG, AAC **thuần Rust**. |
| [rustysynth](https://crates.io/crates/rustysynth) | Bộ tổng hợp SoundFont (`.sf2`/`.sf3`) **thuần Rust** — phát tiếng đàn & metronome. |
| [dtw-rs](https://github.com/shshemi/dtw-rs) & [Ledger-Donjon/dtw](https://github.com/Ledger-Donjon/dtw) | **Dynamic Time Warping / FastDTW** trong Rust (nền tảng cho Online Score Following). |

---

## 5 Danh mục thuật toán cốt lõi sử dụng trong Keylume

| Nhóm chức năng | Thuật toán / Kỹ thuật | Nguyên lý & công thức trực giác | Crate / Tự viết | Phase |
| :--- | :--- | :--- | :--- | :---: |
| **Tiền xử lý Mic Piano cơ** | **RMS/dBFS Noise Gate** + **High-Pass Filter (25 Hz)** | Lọc ồn phòng/quạt và rung hạ âm dưới `A0 (27.5 Hz)`; chỉ mở cổng khi `RMS > threshold`. | Tự viết (`keylume-dsp`) | P1 |
| **Bắt lúc búa gõ phím** | **Spectral Flux / Energy Onset Detection** | So sánh mức tăng năng lượng/phổ giữa frame `t` và `t-1` để tách nốt mới khỏi tiếng ngân (sustain). | Tự viết + `rustfft` | P1 |
| **Hiệu chỉnh chuẩn đàn** | **A4 Calibration & Cents Mapping** | `midi = 69 + 12 * log2(f / f_A4)`, `cents = 100 * (midi_f - round(midi_f))`. | Tự viết (`keylume-core`) | P1 |
| **Nhận diện nốt đơn** | **YIN / McLeod Pitch Method (MPM)** | Normalized Square Difference Function tìm tần số gốc `f0` + độ tin cậy `clarity` `[0..1]`. | `pitch-detection`, `pyin-rs` | P1 |
| **Nhận diện nốt bằng phổ** | **Hann-Windowed FFT + Parabolic Interpolation** | Giảm rò phổ bằng cửa sổ Hann và nội suy đỉnh parabol để đo chính xác tần số với buffer gọn. | `pitch-detector`, `rustfft` | P1 |
| **Lọc hài âm (Chống nhảy quãng 8)** | **HPS / Sub-harmonic Verification** | Nhân phổ nén hệ số `2, 3, 4` và kiểm tra năng lượng tại `f0 / 2` để chọn đúng nốt gốc. | Tự viết + `rustfft` | P1–P2 |
| **Nhận diện hợp âm qua Mic** | **12-Bin Chromagram + Template Matching** | Gập năng lượng phổ về 12 lớp cao độ (`C..B`), so độ tương đồng cosine với mẫu hợp âm. | `chord_detector` | P2 |
| **Phân tích hợp âm & Nhạc lý** | **Pitch-Class Set (`pcset`) & Interval Matching** | Xét tập `mod 12`, tìm root, thể đảo (dựa vào nốt bass thấp nhất) và bậc La Mã. | `tonal_rs`, `mt-rs` | P2–P3 |
| **Nhận diện giọng (Key)** | **Krumhansl–Schmuckler Profile** | Tính tương quan Pearson giữa histogram thời lượng 12 pitch-class với 24 profile Trưởng/Thứ. | `mt-rs` / tự viết | P3 |
| **Đa âm Piano (AI Offline)** | **Basic Pitch (CQT + Lightweight CNN)** | Biến audio `22.05 kHz` thành **Constant-Q Transform**, xuất ma trận *onsets / frames / contours* rồi tách nốt MIDI. | `basic-pitch-rs` + `tract` | P4 |
| **Chuyển đổi Sample Rate** | **Sinc / FFT Resampling** | Đưa tín hiệu mic `48 kHz`/`44.1 kHz` về `22.05 kHz` không aliasing, không nghẽn luồng âm thanh. | `rubato` | P4 |
| **Wait-Mode & Chấm nhịp** | **Event Window Matching + Hysteresis Debounce** | Khớp nốt trong cửa sổ `[t_beat - Δ, t_beat + Δ]`; giữ ổn định `N` frame liên tiếp trước khi chuyển bước. | Tự viết (`keylume-practice`) | P4 |
| **Ánh xạ Nhịp ↔ Giây** | **Piecewise-Linear `TempoMap`** | Lưu `(tick, bpm, cumulative_seconds)`, tra cứu `O(log n)` khi tua, loop A–B hoặc đổi tốc độ. | Tự viết (`keylume-score`) | P3 |
| **Đổi tốc độ giữ cao độ** | **MIDI Tempo Scaling** *(Phase 3)* / **Phase Vocoder** *(Phase 6 audio)* | Co giãn thời điểm gửi `note_on/off` vào `rustysynth` giúp chậm `0.25x–1.5x` mà **không méo tiếng**. | `rustysynth` + `TempoMap` | P3 |
| **Bám tốc độ đàn tự nhiên** | **Online / Streaming DTW** | Căn chỉnh chuỗi chroma mic với sheet trong cửa sổ trượt (**Sakoe-Chiba / FastDTW**) hỗ trợ rubato. | `dtw-rs` / `Ledger-Donjon/dtw` | P6 |
| **Lượng tử hóa nhịp** | **Beat Tracking + Grid Quantization** | Ước lượng BPM và làm tròn onset từ Basic Pitch về lưới `1/4`, `1/8`, `1/16`, liên ba. | Tự viết (`keylume-score`) | P6 |
| **Gợi ý thế bấm ngón** | **Dynamic Programming (Shortest Path, ngón 1–5)** | Tối thiểu hóa chi phí chuyển tay sinh học giữa các nốt/hợp âm kế tiếp. | Tự viết (`keylume-theory`) | P6 |

> Mọi tham số nhạy cảm (`noise_gate_db`, `clarity_min`, `window_size`, `hop_size`, `a4_hz`, `debounce_frames`) **phải nằm trong struct `DspConfig`** (không hard-code) để hiệu chỉnh, benchmark và lưu vào `logs/dsp-accuracy-log.md`.

---

## 6 Lộ trình phát triển dài hạn (6 Phase & Definition of Done)

```mermaid
flowchart LR
    P0["Phase 0: Setup & POC (1-2 tuần)"] --> P1["Phase 1: Web Offline Note Detector (4-6 tuần)"]
    P1 --> P2["Phase 2: Chord & Theory Lab (4-6 tuần)"]
    P2 --> P3["Phase 3: Sheet / MIDI Analyzer (6-10 tuần)"]
    P3 --> P4["Phase 4: Practice + Polyphonic AI (8-12 tuần)"]
    P4 --> P5["Phase 5: Android App Native (6-8 tuần)"]
    P5 --> P6["Phase 6: Online DTW & Pro (8+ tuần)"]
```

| Phase | Thời lượng | Mục tiêu & Tính năng chính | Tiêu chí hoàn thành (Definition of Done) | Version mục tiêu |
| :--- | :---: | :--- | :--- | :---: |
| **Phase 0** — Setup & POC | 1–2 tuần | Cài đủ tool CachyOS/fish, dựng workspace `keylume/`, CLI đọc mic in ra `C4 / Hz / cents`, test đọc `.mid` bằng `midly`, thu bộ WAV piano cơ mẫu. | `just check-fast` xanh; nhận đúng `C3–C6` đơn âm trên CLI từ WAV mẫu. | `v0.0.2`–`v0.0.5` |
| **Phase 1** — MVP Web Offline | 4–6 tuần | Dioxus Web + `AudioWorklet` + `rtrb`, Calibration (`A4`, Noise Gate, Clarity), phím đàn ảo + Grand Staff SVG, Flashcard đọc nốt, Service Worker + IndexedDB offline. | Tắt mạng vẫn mở được PWA; đạt **≥ 97%** đúng nốt đơn `C3–C6`, độ trễ ≤ 100 ms. | `v0.1.0` |
| **Phase 2** — Chord & Theory Lab | 4–6 tuần | `chord_detector` (12-bin chromagram), chế độ Arpeggio ghép nốt qua `tonal_rs`, Chord/Scale Explorer, Interval Trainer, bậc La Mã. | Nhận đúng **≥ 85%** hợp âm cơ bản từ WAV fixture; hiển thị đảo hợp âm đúng. | `v0.2.0` |
| **Phase 3** — Sheet / MIDI Analyzer | 6–10 tuần | Import `.mid`/`.musicxml`/`.mxl` lưu IndexedDB/OPFS, render SVG bằng `acorde-render-svg`, Falling Notes + 88 keys, phân tích Key/Chord/Roman/Tách tay, phát lại `rustysynth` đổi tốc độ. | Render chính xác file MusicXML 2 tay mẫu; tua/loop và `0.5x` không lệch nhịp. | `v0.3.0` |
| **Phase 4** — Practice & Polyphonic AI | 8–12 tuần | Metronome + Count-in, Wait-Mode (piano cơ), A–B Loop, Hand Isolation, chấm điểm nhịp; tích hợp `basic-pitch-rs` (`tract`) chạy Web Worker + WASM SIMD (cache `nmp.onnx`). | Tách được hợp âm/đoạn polyphonic mẫu hoàn toàn offline; lưu lịch sử luyện tập. | `v0.4.0` |
| **Phase 5** — Android App | 6–8 tuần | Tái dùng 100% `keylume-*` & UI Dioxus; thay `AudioCapture` bằng `cpal` AAudio, `LocalStore` bằng SQLite/FS; `RECORD_AUDIO`, `wakelock`, layout landscape tablet. | APK cài trên máy thật, hoạt động offline, độ trễ mic ≤ 120 ms, ổn định 30 phút liên tục. | `v0.5.0` |
| **Phase 6** — Online DTW & Pro | 8+ tuần | Online DTW (`dtw-rs`) tự bám tốc độ rubato; import `.mp3`/`.wav` qua `symphonia` → Basic Pitch → lượng tử hóa sheet; gợi ý thế bấm ngón DP; heatmap ô nhịp hay sai. | Đánh nhanh/chậm tự do con trỏ vẫn bám đúng ô nhịp; toàn bộ `just verify-release` xanh. | `v0.6.0` → **`v1.0.0`** |

---

## 7 Sổ rủi ro kỹ thuật (Risk Register) & Phương án giảm thiểu

| Mã | Rủi ro | Mức độ | Dấu hiệu sớm | Phương án giảm thiểu |
| :---: | :--- | :---: | :--- | :--- |
| `R1` | Hài âm piano cơ gây nhảy nhầm quãng 8 (`C3` → `C4`) | **Cao** | Tỉ lệ lỗi quãng 8 > 5% ở nốt trầm forte | Dùng **HPS + sub-harmonic check** + **Onset Gate** + bộ WAV test riêng `C2–C4` mạnh/nhẹ. |
| `R2` | `basic-pitch-rs` quá nặng hoặc chậm trên Web/Android cũ | **Cao** | Frame time > 250 ms hoặc RAM > 600 MB | Chạy trong Web Worker với WASM SIMD, cho phép bật/tắt chế độ AI, dự phòng Chromagram nhẹ cho Wait-Mode. |
| `R3` | `acorde` chưa hỗ trợ đủ ký hiệu MusicXML nâng cao | **Trung bình** | Sai vị trí luyến, nốt hoa mỹ hoặc dấu quay lại ở bản nhạc khó | Làm POC sớm với 5 file MusicXML 2 tay thực tế trước Phase 3; giữ phương án dự phòng `musicxml` + renderer nội bộ hoặc `verovio`. |
| `R4` | Toolchain Android (`dx` / `cargo-ndk` / NDK r27+) lỗi build | **Trung bình** | Lỗi linker hoặc AAudio ABI mismatch | Ghim phiên bản NDK ổn định trong `docs/dev/06-android-packaging.md`, tách sạch `keylume-*` để luôn build độc lập. |
| `R5` | Trình duyệt chặn Microphone / Service Worker khi không HTTPS | **Thấp–TB** | `getUserMedia` báo `SecurityError` | Tài liệu hóa chạy `localhost` khi dev và triển khai tĩnh qua HTTPS (GitHub Pages/Cloudflare Pages) để cài PWA. |
| `R6` | Tiếng ồn phòng/tiếng dậm pedal gây nhận nhầm nốt | **Trung bình** | Bàn phím tự nhảy khi không đánh | Trang bị calibration wizard 10 giây đo nền ồn phòng + High-Pass Filter + slider Noise Gate trên UI. |

---

## 8 Git Workflow & Quy chuẩn đặt tên (Naming Conventions)

### 8.1 Chu trình làm việc tuần hoàn — Solo CI/CD Loop (PDCA + DevSecOps)

Dù chỉ có **1 người phát triển**, mọi công việc đều đi theo vòng lặp ngắn 7 bước có cổng kiểm tra rõ ràng (chi tiết đầy đủ & mẫu GitHub Actions CI/CD tại `docs/dev/08-solo-cicd-work-process.md`):

```mermaid
flowchart LR
    S1["1. PLAN (Task nhỏ)"] --> S2["2. DESIGN (Branch + Spec)"]
    S2 --> S3["3. BUILD (Template + Test)"]
    S3 --> S4["4. VERIFY LOCAL (just)"]
    S4 --> S5["5. CI GATE (Actions)"]
    S5 --> S6["6. MERGE & LOG (Changelog)"]
    S6 --> S7["7. RELEASE / RETRO (v0.0.x)"]
    S7 --> S1
```

- **Micro Loop (hàng ngày):** `PLAN → BUILD → just check-fast → commit`.
- **Feature Loop (2–5 ngày):** `Branch → BUILD (<=300–500 LOC) → just verify-pr → CI Gate → Squash Merge → cập nhật Document Changelog`.
- **Release Loop (1–3 tuần):** `just verify-release v0.0.x → test trên piano cơ thật → scripts/gen-changelog.sh → tag → ghi release-validation-log.md`.
- **Milestone Loop (1–2 tháng):** Xuất `.docx` snapshot, rà soát `Risk Register` và dọn dependency bằng `cargo machete`.
- **Nhánh chính:** `main` luôn xanh (build + test + docs pass). Khi lên `v1.0.0` mới tách nhánh `release/vX.Y` nếu cần hotfix.
- **Nhánh làm việc:** `feat/<scope>-<slug>`, `fix/<scope>-<slug>`, `docs/<slug>`, `perf/<scope>-<slug>`, `refactor/<scope>-<slug>`, `chore/<slug>`.
- **Conventional Commits** *(tự động sinh `CHANGELOG.md` qua `scripts/gen-changelog.sh`, SHA-256 safe)*:
  - Định dạng: `<type>(<scope>): <tóm tắt ngắn thể mệnh lệnh>`
  - Ví dụ: `feat(dsp): add A4 calibration and noise gate`, `fix(dsp): stop octave jump on forte C3`, `docs(plan): release master plan v0.0.2`.
  - Scopes chuẩn: `core`, `dsp`, `theory`, `score`, `practice`, `audio`, `storage`, `web`, `android`, `docs`, `ci`, `release`.
- **File nhị phân lớn:** Model `.onnx` và SoundFont `.sf2` quản lý qua **Git LFS** hoặc script tải có kiểm tra **SHA-256** (không nhồi file nặng vào lịch sử Git thường).
- **Định dạng object Git:** Cả local lẫn GitHub dùng **`SHA-256`** (`git init -b main --object-format=sha256`); không trộn SHA-1/SHA-256 trong cùng remote. Do `git-cliff 2.14.x` (libgit2) chưa hỗ trợ SHA-256, `CHANGELOG.md` được sinh bằng **`scripts/gen-changelog.sh`** (thuần `git log`, không phụ thuộc hash length).

### 8.2 Chuẩn Code Templates, Comment Sections & Quản lý LOC

Tất cả các file mã nguồn & tài liệu phải tuân thủ khung comment section cố định để quản lý LOC sạch sẽ (chi tiết copy-paste nằm trong `docs/dev/07-code-templates-and-loc-guide.md`):

| Loại file | Comment sections chuẩn | Ngưỡng LOC khuyến nghị | Ngưỡng cân nhắc tách |
| :--- | :--- | :---: | :---: |
| Rust Core (`keylume-core`) | `IMPORTS → CONSTANTS → PUBLIC TYPES → PUBLIC API → HELPERS → TESTS` | `80 – 250` | `> 400` |
| Rust DSP (`keylume-dsp`) | `IMPORTS → CONSTANTS → CONFIG STRUCT → ENGINE STATE → PROCESS → HELPERS → TESTS` | `120 – 350` | `> 500` |
| Dioxus UI Component | `IMPORTS → LAYOUT CONST → PROPS → COMPONENT (Signals/Handlers/Render) → SUB-COMPONENTS` | `60 – 200` | `> 300` |
| Integration / WAV Test | `IMPORTS → FIXTURES & THRESHOLDS → HELPERS → TEST CASES` | `80 – 300` | `> 500` |
| Tài liệu `.md` (`docs/**`) | `Metadata Header Table → Nội dung → Document Changelog (bắt buộc!)` | `100 – 450` | `> 700` |

### 8.3 Quy chuẩn đặt tên (Naming Conventions)

| Đối tượng | Quy tắc | Ví dụ đúng | Ví dụ tránh |
| :--- | :--- | :--- | :--- |
| **Repo & thư mục** | `kebab-case` *(gốc dự án giữ `Keylume` đã tạo)* | `apps/web/`, `docs/user/`, `fixtures/audio/` | `My App/`, `Temp Folder/` |
| **Tên Crate (Cargo)** | `kebab-case`, prefix `keylume-` | `keylume-dsp`, `keylume-score` | `dsp`, `KeylumeDSP` |
| **Module & file `.rs`** | `snake_case` | `pitch_tracker.rs`, `tempo_map.rs` | `PitchTracker.rs` |
| **Struct / Enum / Trait** | `UpperCamelCase` | `DspConfig`, `AudioCapture`, `NoteEvent` | `dsp_config`, `INoteEvent` |
| **Hàm, biến, tham số** | `snake_case` | `detect_pitch()`, `clarity_threshold` | `detectPitch()` |
| **Hằng số & static** | `SCREAMING_SNAKE_CASE` | `DEFAULT_A4_HZ`, `MAX_BUFFER_FRAMES` | `defaultA4Hz` |
| **Component UI (Dioxus)** | `UpperCamelCase` | `GrandStaff`, `VirtualKeyboard` | `grand_staff_ui` |
| **File test tích hợp** | `snake_case` + hành vi | `acoustic_pitch_regression.rs` | `test1.rs` |
| **File WAV mẫu (Fixture)** | `<instrument>_<note-or-chord>_<dyn>_<a4>.wav` | `upright_c4_mf_440.wav`, `upright_cmaj7_p_442.wav` | `rec_final_2.wav` |
| **Tài liệu Markdown** | `kebab-case` (+ số thứ tự) | `docs/dev/00-master-plan.md` | `Plan Final (1).md` |
| **ADR (Quyết định)** | `NNNN-<kebab-title>.md` | `docs/dev/adr/0001-acoustic-mic-first.md` | `decision.md` |
| **Bản xuất `.docx`** | `<doc-name>-v<version>.docx` *(không gắn timestamp; ngày nằm trong Changelog)* | `keylume-master-plan-v0.0.3.docx` | `plan-latest-2026-12-26.docx` |
| **Git branch / tag** | `<type>/<scope>-<slug>` / `vX.Y.Z[.W]` | `feat/dsp-hps-filter`, `v0.0.1`, `v0.0.1.1` | `dev2`, `release1` |

---

## 9 Quy định Versioning Chậm & Tỉ Mỉ (Slow Granular Versioning)

> **Nguyên tắc vàng:** **Không nhảy version vội vàng.** Mọi file, tài liệu và bản phát hành trong giai đoạn xây dựng đều bắt đầu nhỏ và tăng thật chậm, phản ánh đúng tiến độ thật.

### 9.1 Quy tắc 4 bậc cho Tài liệu & Snapshot (`vMAJOR.MINOR.PATCH[.TINY]`)

| Bậc | Dạng | Khi nào tăng? | Ví dụ thực tế |
| :---: | :--- | :--- | :--- |
| **TINY** | `v0.0.1.1`, `v0.0.1.2` | Bản vá siêu nhỏ: sửa chính tả, chỉnh câu chữ, sửa link hỏng, thêm ghi chú 1–2 dòng, định dạng lại bảng | Sửa lỗi đánh máy hoặc cập nhật 1 URL crate |
| **PATCH** | `v0.0.2`, `v0.0.3` | Cập nhật vừa: thêm/chỉnh một mục con, tinh chỉnh tham số thuật toán, cập nhật kết quả benchmark/test | Bổ sung 3 ca test WAV mới hoặc sửa mô tả NFR |
| **MINOR** | `v0.1.0`, `v0.2.0` | Hoàn thành hẳn một Phase lớn / nâng cấp toàn bộ cấu trúc tài liệu | Kết thúc Phase 1 MVP (`v0.1.0`), Phase 2 (`v0.2.0`) |
| **MAJOR** | `v1.0.0` | Chỉ dùng khi sản phẩm **chính thức hoàn thiện ổn định** (đủ Web Offline + Android) hoặc viết lại hoàn toàn kiến trúc | Phát hành công khai Keylume v1.0.0 |

### 9.2 Ánh xạ tương thích cho Cargo (`Cargo.toml`) & Android

Vì Cargo/Crates bắt buộc SemVer **3 phần (`MAJOR.MINOR.PATCH`)**:

- **Workspace `Cargo.toml`:** `0.0.1` → `0.0.2` → `0.0.3` ... (chỉ lên `0.1.0` khi xong Phase 1). Khi có bản vá cực nhỏ giữa 2 release mã nguồn, dùng Git tag `v0.0.1.1` hoặc build metadata `0.0.1+patch.1`.
- **Android (`AndroidManifest.xml`):**
  - `versionName` = `"X.Y.Z"` (hoặc `"X.Y.Z.W"` khi phân phối nội bộ test).
  - `versionCode` = số nguyên tăng đều mỗi lần build APK (công thức đề xuất: `MAJOR * 10_000_000 + MINOR * 100_000 + PATCH * 1_000 + TINY`, vd `0.0.1` → `1000`, `0.0.1.1` → `1001`).

### 9.3 Chính sách Markdown (`.md`) vs Word (`.docx`)

- **Markdown (`.md`)** trong Git luôn là **nguồn chuẩn duy nhất (Source of Truth)**. Tuyệt đối không sửa tay bên trong `.docx` rồi quên cập nhật `.md`.
- **Word (`.docx`)** là bản xuất chuyên nghiệp (có trang bìa, mục lục, header/footer, sơ đồ) được tạo bằng `pandoc` + script styling ở các mốc release tài liệu (ví dụ `v0.0.1`, `v0.0.2`, `v0.0.3`, `v0.1.0`).
- **Quy tắc đặt tên & lưu trữ (`ARCHIVES/`):** Không gắn timestamp vào tên file `.docx` (vì ngày đã được ghi trong `Document Changelog`). Thư mục `dist/docs/` **chỉ chứa bản mới nhất hiện hành**; khi phát hành bản mới, bản cũ được chuyển vào **`ARCHIVES/docs/`**.

---

## 10 Kế hoạch hệ thống Tài liệu & Logging (`USER Docs` vs `DEV Docs`)

> **Quy tắc bắt buộc cho TẤT CẢ tài liệu (`docs/user/`, `docs/dev/`, `adr/`, `logs/`):** Mọi file `.md` **phải có** bảng **Thông tin kiểm soát** ở đầu file (Document ID, Version theo Slow Versioning, Status, Owner, Last Updated) và mục **`Document Changelog`** ở cuối file để ghi nhận lịch sử sửa đổi rõ ràng.

### 10.1 Tài liệu dành cho **USER** (`docs/user/`)

| File | Nội dung chính | Cập nhật khi |
| :--- | :--- | :--- |
| `00-quick-start.md` | Mở app lần đầu, cấp quyền mic, đánh thử nốt `C4` & làm quen giao diện. | Phase 1 & khi đổi UI |
| `01-acoustic-mic-setup.md` | Vị trí đặt máy cạnh piano cơ, cách chỉnh `A4 = 440/442 Hz`, Noise Gate, lọc vang phòng. | Phase 1, P4 |
| `02-using-note-chord-trainer.md` | Dùng Flashcard đọc nốt, chuyển `C D E` ↔ `Do Re Mi`, luyện hợp âm/âm giai/quãng. | Phase 1–2 |
| `03-importing-sheet-and-midi.md` | Cách nhập `.musicxml`/`.mxl`/`.mid`, đọc nhãn hợp âm/bậc La Mã/màu tách tay. | Phase 3 |
| `04-practice-mode-guide.md` | Dùng Metronome, Wait-Mode, A–B Loop, giảm tốc độ, xem điểm & heatmap ô nhịp. | Phase 4, P6 |
| `05-offline-pwa-and-android.md` | Cài PWA dùng khi mất mạng, quản lý cache (ONNX/`.sf2`), cài APK & backup dữ liệu. | Phase 1, P5 |
| `06-faq-troubleshooting.md` | Xử lý lỗi hay gặp: nhảy quãng 8, mic không vào, độ trễ cao, chặn quyền mic HTTP. | Liên tục |

### 10.2 Tài liệu & Nhật ký dành cho **DEV** (`docs/dev/` & root)

| File | Nội dung chính & mục đích logging | Cập nhật khi |
| :--- | :--- | :--- |
| `README.md` / `CONTRIBUTING.md` / `SECURITY.md` | Giới thiệu repo, quy chuẩn dev/Git/naming, chính sách quyền riêng tư & bảo mật. | Khi có thay đổi quy trình |
| `CHANGELOG.md` | Lịch sử release (tự sinh bằng `scripts/gen-changelog.sh`). | Mỗi release |
| `docs/dev/00-master-plan.md` | Tài liệu kế hoạch tổng thể này. | Khi đổi scope / xong Phase |
| `docs/dev/01-architecture.md` | Sơ đồ crates, traits, luồng AudioWorklet / Web Worker / AAudio. | Khi đổi kiến trúc |
| `docs/dev/02-algorithms-and-dsp-spec.md` | Đặc tả `DspConfig`, công thức, edge cases piano cơ, ngưỡng chấp nhận. | Khi chỉnh thuật toán |
| `docs/dev/03-data-schemas-and-storage.md` | Schema IndexedDB/OPFS/SQLite, migration, format export backup. | Trước khi đổi schema |
| `docs/dev/04-testing-and-qa-strategy.md` | Tiêu chuẩn unit/integration/WASM test & bộ WAV chuẩn. | Phase 0 & mỗi Phase |
| `docs/dev/05-release-playbook.md` | Checklist từng bước trước/trong/sau khi tag release. | Khi thêm bước CI/CD |
| `docs/dev/06-android-packaging.md` | Setup NDK, keystore signing, `AndroidManifest.xml`, tuning AAudio. | Phase 5 |
| `docs/dev/07-code-templates-and-loc-guide.md` | **Code templates comment sections** cho Rust/DSP/UI/Test/`justfile`/Markdown + ngưỡng quản lý LOC. | Khi thêm loại file mới |
| `docs/dev/08-solo-cicd-work-process.md` | **Chu trình tuần hoàn Solo CI/CD 7 bước** (PDCA Loop), cadence & mẫu GitHub Actions `.github/workflows/ci.yml`. | Khi tinh chỉnh quy trình |
| `docs/dev/09-ui-and-typography-guide.md` | **UI Design System & Typography:** font ký hiệu **SMuFL**, font chữ theo thể loại, theme giá nhạc piano cơ & lệnh tải font. | Khi đổi theme / thêm font |
| `docs/dev/10-document-formatting-standard.md` | **Tiêu chuẩn trình bày DOCX & XLSX** (ISO 2145, Header/Footer tối giản, TOC & Excel clickable hyperlinks). | Khi đổi chuẩn tài liệu |
| `docs/dev/adr/NNNN-*.md` | **Architecture Decision Records** (bối cảnh, phương án, lý do chọn, hệ quả). | Mỗi quyết định lớn |
| `docs/dev/logs/dsp-accuracy-log.md` | **Log độ chính xác DSP:** % đúng nốt/hợp âm, lỗi quãng 8, ms latency theo từng version. | Sau mỗi PR DSP / Release |
| `docs/dev/logs/benchmark-log.md` | **Log hiệu năng & kích thước:** thời gian/frame, RAM, size `.wasm`/`.apk`. | Sau tối ưu / Release |
| `docs/dev/logs/release-validation-log.md` | **Biên bản tự xác thực (Self-Verify):** kết quả mọi cổng check cho từng tag. | Bắt buộc mỗi release |
| `docs/dev/logs/bug-postmortems.md` | **Nhật ký lỗi khó:** nguyên nhân gốc, cách tái hiện, fixture regression đã bổ sung. | Khi vá bug hồi quy |

### 10.3 Quản lý giấy phép (Third-Party Licensing)

- Mã nguồn Keylume dự kiến dùng giấy phép kép **`MIT OR Apache-2.0`** (chuẩn hệ sinh thái Rust).
- Mọi crate mới thêm vào workspace phải qua **`cargo-deny check`** (chặn GPL/AGPL không mong muốn hoặc nguồn lạ).
- File model **`nmp.onnx`** (Spotify Basic Pitch) có giấy phép **Apache-2.0** — ghi rõ nguồn & file `NOTICE` khi đóng gói.
- File **SoundFont `.sf2`** luôn chọn bản có giấy phép mở/rõ ràng cho phép đóng gói lại (kiểm tra kỹ trước khi phân phối APK).

### 10.4 Hệ thống Font (SMuFL + Text) & Định hướng UI

Chi tiết đầy đủ & lệnh tải font trên CachyOS/`fish` nằm ở `docs/dev/09-ui-and-typography-guide.md`:

- **Music Notation Fonts (chuẩn SMuFL):**
  - *Mã nguồn mở (`SIL OFL 1.1` — được nhúng offline vào Keylume):* **Leland** *(MuseScore Studio — mặc định)*, **Bravura** *(chuẩn tham chiếu SMuFL / Dorico)*, **Petaluma** & **MuseJazz** *(phong cách viết tay Jazz / Real Book)*, **Noto Music** *(Google — fallback ký hiệu web/docs)*.
  - *Độc quyền (chỉ tham khảo phong cách, không bundle):* `Opus`, `Helsinki` *(Sibelius)*, `Maestro`, `Petrucci` *(Finale)*, `Inkpen2` *(Sibelius Jazz)*.
- **Text Fonts (Tiêu đề, Lời & Diễn tấu) & UI:**
  - *Classical & Traditional:* tham khảo *Palatino*, *Century Schoolbook* (gốc Dorico *Academico*), *Times New Roman*, *Plantin* → ưu tiên bản mở **`TeX Gyre Pagella`**, **`TeX Gyre Schola`**, **`Noto Serif`** *(đủ dấu tiếng Việt)*.
  - *Jazz & Contemporary:* tham khảo *Inkpen2 Text*, *Petaluma Script*, *Finale Copyist Text* → dùng bản mở **`Petaluma Script` / `MuseJazz Text`**.
  - *Film, Games, Modern & UI:* tham khảo *Arial*, *Helvetica*, *Optima* → dùng **`Noto Sans`** *(rõ khi sight-reading)* + **`JetBrains Mono`** *(số đo Hz, cents, ms, BPM không bị giật)*.
- **Định hướng UI cho giá nhạc piano cơ:** Đọc rõ từ `50–80 cm`, có **Paper Light Mode** (`#FAF8F3`) và **Studio Dark Mode** (`#0B1224`), màu riêng **Tay phải (`#2563EB`) / Tay trái (`#0F766E`) / Keylume Glow (`#F59E0B`)**, layout **Landscape** tối ưu tablet & chạm ≥ `48 dp`.
- **Hiển thị nốt & hợp âm tức thì (`LiveStaffSvg` — xem `09-ui-and-typography-guide.md` §3.3 & `sketches/sketch_1.png`):** Ngay ở Phase 1, khuông nhạc SVG thuần Rust vẽ chính xác vị trí diatonic từng nốt đơn (kèm dòng kẻ phụ như `C4` dưới khóa Sol, dấu hóa `♯`/`♭`, đuôi nốt đen và nhãn `Do / C4` bên dưới) rồi mở rộng sang xếp chồng hợp âm (lệch ngang quãng 2) ở Phase 2 trước khi dùng `acorde-render-svg` cho bản nhạc đầy đủ ở Phase 3.
- **Kiến trúc 3 Trang Chính (`09-ui-and-typography-guide.md` §3.2):** (1) **Nhận diện Nốt** (chọn loại piano → 3 tầng: vị trí/tuner, khuông Sol/Fa `Do / C4`, Keys Layout sáng phím), (2) **Tải & Phân tích Sheet/MIDI**, (3) **Chơi đàn theo Nhịp** (**Tempo Maker**, **1 dòng sheet chạy theo nhịp** có tên nốt bên dưới + Keys Layout + 4 chế độ hiển thị *Falling / Lettered / Color-Coded / Standard*).

---

## 11 Tool Setup (CachyOS Linux + `fish` Shell) & Self-Verify 3 cấp

### 11.1 Cài đặt công cụ tự động (CachyOS/`fish` & Ubuntu/`bash`)

Dự án đã cung cấp sẵn **2 script setup** hỗ trợ cờ `--dry-run`, `--with-web`, `--with-android`:

**Trên CachyOS / Arch Linux (`fish`):**

```fish
./scripts/setup-cachyos.fish --dry-run          # Xem trước lệnh sẽ chạy
./scripts/setup-cachyos.fish --with-web         # Cài Core + Docs + Verify + WASM/Dioxus
# (Phase 5 thêm cờ --with-android)
```

**Trên Ubuntu / Debian (`bash`):**

```bash
./scripts/setup-ubuntu.sh --dry-run             # Xem trước lệnh sẽ chạy
./scripts/setup-ubuntu.sh --with-web            # Cài Core + Docs + Verify + WASM/Dioxus
# (Phase 5 thêm cờ --with-android)
```

Hoặc cài thủ công từng nhóm trên **Ubuntu / Debian**:

```bash
sudo apt-get update && sudo apt-get install -y \
  build-essential curl git git-lfs pkg-config cmake clang lld \
  libasound2-dev libudev-dev libssl-dev \
  pandoc librsvg2-bin python3 python3-lxml python3-pil
rustup component add clippy rustfmt llvm-tools-preview rust-analyzer rust-src
cargo binstall -y just cargo-watch cargo-nextest cargo-llvm-cov \
  cargo-deny cargo-audit cargo-machete lychee typos-cli rumdl
rustup target add wasm32-unknown-unknown
cargo binstall -y wasm-pack trunk
```

> Lưu ý: Ở lần quét máy CachyOS ngày `2026-12-26`, bạn **đã có sẵn** `git`, `git-lfs`, `rustup`, `rustc 1.100.1`, `cargo`, `cargo-watch`, `clippy`, `rustfmt`, `llvm-tools`, `rust-analyzer`, **`pandoc 3.11`**, `rsvg-convert`, `chromium`, `firefox`, `python3`, `pkg-config`, `clang`, `lld`, `cmake`, `alsa-lib`, `systemd-libs`, `openssl`, `paru`, `yay`.

### 11.2 Cấu hình môi trường Android trên `fish` (chỉ cần khi tới Phase 5)

```fish
# 1. Cài Android Studio (từ AUR bằng paru) -> SDK Manager cài API 34/35 + NDK (Side by side)
paru -S android-studio

# 2. Khai báo biến môi trường vĩnh viễn trong fish (thay đúng phiên bản NDK đã cài)
set -Ux ANDROID_HOME $HOME/Android/Sdk
set -Ux NDK_HOME $ANDROID_HOME/ndk/<phien-ban-ndk-da-cai>
fish_add_path $ANDROID_HOME/platform-tools $ANDROID_HOME/emulator

# 3. Cài Android targets cho Rust & cargo-ndk
rustup target add aarch64-linux-android armv7-linux-androideabi x86_64-linux-android i686-linux-android
cargo binstall cargo-ndk
dx doctor
```

### 11.3 Quy trình Tự Kiểm Tra & Xác Thực (Self-Verify & Validate Matrix)

| Cấp độ | Khi nào chạy? | Các bước kiểm tra bắt buộc | Lệnh `just` |
| :--- | :--- | :--- | :--- |
| **Tier 1 — Fast Gate** | Trước mỗi commit | `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo nextest run --workspace` | `just check-fast` |
| **Tier 2 — Large LOC / PR Gate** | Sau mỗi PR hoặc **> 300–500 LOC** thay đổi | Tier 1 + **Doc checks** (`rumdl`, `typos`, `lychee`, `cargo doc --no-deps`) + **`cargo machete`**, **`cargo deny check`** + **WASM compile check** + **DSP WAV Regression tests** | `just verify-pr` |
| **Tier 3 — Release Gate** | Trước mỗi tag (`v0.0.1`, `v0.0.2`, ...) | Tier 2 + **`cargo audit`** + **Coverage** (`cargo llvm-cov`) + **Benchmarks** (`criterion`) + **Build release Web PWA** (check size `.wasm` & offline SW) + **Build Android** (từ P5) + **`scripts/gen-changelog.sh`** + **Xuất `.docx`** + ghi `logs/release-validation-log.md` | `just verify-release v0.0.2` |

### 11.4 Hệ thống Script tự động & `justfile` (chạy toàn bộ Gate bằng 1 lệnh)

Thay vì nhớ từng lệnh rời rạc, mọi kiểm tra đã được gom vào `scripts/` và nối qua **`justfile`** ở gốc dự án:

| Lệnh `just` | Script gọi bên dưới | Chức năng tự động |
| :--- | :--- | :--- |
| `just check-fast` | `./scripts/verify-gate.sh fast` | **Tier 1:** `fmt`, `clippy -D warnings`, `nextest` (fallback `cargo test`). |
| `just check-docs` | `./scripts/check-docs.sh` | Governance (`ID`/`Version`/`Changelog`), cấm timestamp & check `ARCHIVES/docs/`, kiểm tra ZIP/XML `.docx`, `rumdl`, `typos`, `lychee`, `cargo doc`. |
| `just check-loc` | `./scripts/check-loc.sh` | Quét số dòng code đối chiếu Soft LOC Budget & cảnh báo file `.rs` thiếu comment section chuẩn. |
| `just verify-pr` | `./scripts/verify-gate.sh pr` | **Tier 2:** Chạy hết Tier 1 + `check-docs` + `check-loc` + `machete` + `deny` + `wasm32 check`. |
| `just verify-release vX.Y.Z` | `./scripts/verify-gate.sh release vX.Y.Z` | **Tier 3 (strict):** Chạy hết Tier 2 (bắt buộc đủ tool) + `cargo audit` + `llvm-cov` + `gen-changelog.sh` preview, lưu log tại `target/validation/`. |
| `just export-plan vX.Y.Z` | `scripts/build_docx.py` + auto-archive | Tự động chuyển `.docx` cũ sang `ARCHIVES/docs/` rồi xuất bản mới không gắn timestamp vào `dist/docs/`. |
| `just changelog` | `./scripts/gen-changelog.sh` | Xem trước `CHANGELOG.md` từ Conventional Commits (tương thích SHA-256). |

---

## 12 Những lỗi thường gặp nên tránh sớm

1. **Không bắt đầu bằng AI polyphonic ngay ngày đầu:** hoàn thiện đơn âm piano cơ + nhạc lý + sheet viewer trước; AI (`basic-pitch-rs`) tinh chỉnh ở Phase 4.
2. **Không cấp phát bộ nhớ / khóa `Mutex` trong audio callback:** luôn truyền buffer qua **`rtrb`** hoặc **`ringbuf`**.
3. **Không tách rời nhịp (`ticks/beats`) và giây (`seconds`):** xây `TempoMap` sớm trong `keylume-score`.
4. **Luôn cung cấp hiệu chỉnh mic trên UI ngay Phase 1:** `A4 Hz`, `Noise Gate`, `Clarity Threshold` là bắt buộc với piano cơ.
5. **Kiểm chứng `acorde` sớm với bản nhạc 2 tay:** chạy POC 5 file `.musicxml` thực tế trước khi khóa kiến trúc Phase 3.
6. **Không sửa tay `.docx` song song với `.md`:** giữ Markdown là nguồn chuẩn duy nhất để tránh lệch phiên bản.

---

## 13 Phụ lục A — Danh sách tên dự phòng đã khảo sát

| Phong cách | Gợi ý tên |
| :--- | :--- |
| **Top lựa chọn** | **Keylume** *(đã chốt)*, **Clefia** *(dự phòng #1)*, **Notebloom**, **IVORYA**, **PulseKey** |
| **Nhẹ nhàng / Thư giãn** | **Cadencea**, **Sonore**, **VelvetKey**, **Lullano**, **SoftClef** |
| **Hiện đại / Công nghệ** | **Keyscope**, **Pitchflow**, **Tonegrid**, **Resonex**, **Chordin** |
| **Học Sheet & Nhịp** | **Staffly**, **Measurely**, **Scorewise**, **Barline**, **Sightbeam** |
| **Ngắn gọn 1 từ** | **Klavio**, **Notica**, **Solfra**, **Melora**, **Aurelo** |

---

## 14 Phụ lục B — Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| **`v0.0.1`** | `2026-12-26` | `Initial Baseline` | Chốt phiên bản khởi đầu **`v0.0.1`** (theo chính sách tăng chậm `0.0.1` → `0.0.1.1` → `0.0.2`). Đầy đủ: Tầm nhìn & Non-Goals, NFR & Privacy-by-Design, Kiến trúc Offline-first Web PWA (Dioxus) → Android (piano cơ, 100% Rust), Website & Crates Rust, Danh mục thuật toán cốt lõi, Lộ trình 6 Phase kèm DoD, Sổ rủi ro (Risk Register), Git Workflow & Naming Conventions, Slow Versioning Policy, Kế hoạch tài liệu `USER`/`DEV` + Logs + Licensing, hướng dẫn Setup riêng cho **CachyOS + `fish`** và quy trình Self-Verify 3 cấp kèm `justfile`. |
| **`v0.0.2`** | `2026-12-26` | `PATCH` (Governance) | Bổ sung **Chu trình làm việc tuần hoàn Solo CI/CD 7 bước** (`08-solo-cicd-work-process.md`), **Code Templates comment sections & bảng ngưỡng LOC** (`07-code-templates-and-loc-guide.md`), và bắt buộc **Header kiểm soát + `Document Changelog`** ở cuối **mọi** tài liệu Markdown của dự án. |
| **`v0.0.3`** | `2026-12-26` | `PATCH` (Docs/UI/Fonts) | Tạo thư mục **`ARCHIVES/docs/`** lưu bản cũ và bỏ timestamp trong tên file tài liệu (chỉ giữ `<name>-v<version>.docx`); bổ sung hướng dẫn **UI Design System & Hệ thống Font SMuFL / Text Fonts** (`09-ui-and-typography-guide.md`, tách rõ font mã nguồn mở `SIL OFL` được nhúng vs font độc quyền tham khảo). |
| **`v0.0.4`** | `2026-12-26` | `PATCH` (Automation/Setup) | Bổ sung hướng dẫn setup cho **Ubuntu/Debian** và bộ **script tự động hóa hoàn chỉnh** (`scripts/setup-ubuntu.sh`, `scripts/setup-cachyos.fish`, `scripts/check-docs.sh`, `scripts/check-loc.sh`, `scripts/verify-gate.sh` + `justfile` gốc) sẵn sàng trước khi `git init`. |
| **`v0.0.5`** | `2026-12-26` | `PATCH` (Doc Standard/TOC) | Áp dụng tiêu chuẩn **ISO 2145** (bỏ dấu chấm sau số mục cuối), thêm **`10-document-formatting-standard.md`** (chuẩn DOCX & Excel component matrix có hyperlinks), tối giản **Header/Footer** (bỏ chữ thừa `(100% Rust)`), và nâng cấp **Mục lục `.docx` thành danh sách Hyperlink bấm nhảy trực tiếp + dot leaders + `PAGEREF`**. |
| **`v0.0.5.1`** | `2026-12-27` | `TINY` (Git SHA-256) | Chốt repo Git ở định dạng **`SHA-256`** khớp GitHub; thay `git-cliff 2.14.x` (libgit2 không hỗ trợ SHA-256) bằng **`scripts/gen-changelog.sh`** thuần `git log`, cập nhật `justfile`, CI Release Notes, setup scripts & tài liệu liên quan. |
| **`v0.0.5.2`** | `2026-12-28` | `TINY` (Live Staff SVG) | Bổ sung đặc tả vẽ khuông nhạc tức thì `LiveStaffSvg` cho 1 nốt & hợp âm theo `sketches/sketch_1.png` (`09-ui-and-typography-guide.md` §3.3) và tham chiếu từ Mục `10.4`. |
| **`v0.0.5.3`** | `2027-01-01` | `TINY` (3-Page UX Spec) | Chốt layout **3 Trang Chính** (`Note Detector` có chọn kích thước piano + nhãn `Do / C4` + Keys Layout; `Upload Sheet/MIDI`; `Play & Practice` có Tempo Maker + 1 dòng sheet chạy theo nhịp + 4 chế độ hiển thị). |
