# Keylume — Quy chuẩn Code Templates, Comment Sections & Quản lý LOC

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-DEV-007` |
| **Phiên bản tài liệu** | **`v0.0.1.2`** |
| **Trạng thái** | `Baseline` |
| **Đối tượng đọc** | `DEV` |
| **Nguồn chuẩn (SoT)** | `docs/dev/07-code-templates-and-loc-guide.md` |
| **Cập nhật lần cuối** | `2026-12-26` |

> **Mục tiêu:** Mỗi loại file trong Keylume dùng chung **một khung comment section cố định** để đọc nhanh, biết chính xác đoạn nào nằm ở đâu, dễ tách file khi vượt ngưỡng LOC, và **mọi tài liệu Markdown đều bắt buộc có header kiểm soát + `Document Changelog` ở cuối file**.

---

## 1 Ngưỡng LOC mục tiêu theo từng loại file (Soft LOC Budget)

*Nguyên tắc: Đây là ngưỡng cảnh báo để tách module sạch sẽ — không cắt file máy móc khi logic thực sự gắn kết.*

| Loại file | Khuyến nghị (LOC) | Ngưỡng cần xem xét tách | Quy tắc tách khi vượt ngưỡng |
| :--- | :---: | :---: | :--- |
| Rust core / model (`keylume-core/*.rs`) | `80 – 250` | `> 400` | Tách theo khái niệm (`note.rs`, `chord.rs`, `pitch_frame.rs`) |
| Rust DSP / thuật toán (`keylume-dsp/*.rs`) | `120 – 350` | `> 500` | Tách phần config/tiền xử lý khỏi thuật toán chính & post-processing |
| Rust Score / Theory (`keylume-score`, `theory`) | `100 – 300` | `> 450` | Tách `parser`, `model`, `analyzer`, `layout` |
| Dioxus UI component (`apps/*/components/*.rs`) | `60 – 200` | `> 300` | Tách sub-component (`key_cell.rs`, `staff_clef.rs`) và state hook |
| File test tích hợp (`tests/*.rs`) | `80 – 300` | `> 500` | Tách theo nhóm hành vi / fixture (`mono_pitch.rs`, `chords.rs`) |
| File cấu hình (`justfile`, `Cargo.toml`, `.toml`) | `40 – 150` | `> 250` | Nhóm theo khu vực rõ ràng, chú thích từng cờ quan trọng |
| Tài liệu hướng dẫn (`docs/user/*.md`, `docs/dev/*.md`) | `100 – 450` | `> 700` | Tách thành tài liệu con theo chủ đề, liên kết từ mục lục |

**Lệnh đo nhanh LOC trong `fish` (chỉ cần khi muốn kiểm tra):**

```fish
# Đếm dòng code Rust theo từng file (sắp xếp giảm dần)
find crates apps -name '*.rs' -print0 | xargs -0 wc -l | sort -nr | head -n 20
```

---

## 2 Template cho file Rust Core / Library (`.rs`)

```rust
//! # `<module_name>`
//!
//! Mô tả ngắn gọn 1–2 câu về trách nhiệm duy nhất của module này.
//!
//! - **Crate:** `keylume-<name>`
//! - **LOC target:** ~100–300 dòng
//! - **Real-time safe:** `Yes / No` (có cấp phát heap hoặc khóa mutex hay không)

// === 1. IMPORTS =============================================================
// Nhóm theo thứ tự: std -> external crates -> crate nội bộ
use std::fmt;

// === 2. CONSTANTS & DEFAULTS ================================================
/// Giá trị mặc định chuẩn cho tần số tham chiếu A4 (Hz).
pub const DEFAULT_A4_HZ: f32 = 440.0;

// === 3. PUBLIC TYPES & ERRORS ===============================================
/// Lỗi có thể phát sinh trong module này.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ModuleError {
    InvalidInput(&'static str),
}

impl fmt::Display for ModuleError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidInput(msg) => write!(f, "invalid input: {msg}"),
        }
    }
}

impl std::error::Error for ModuleError {}

// === 4. PUBLIC API ==========================================================
/// Mô tả ngắn hành vi, đơn vị đầu vào/đầu ra và điều kiện biên.
pub fn example_api(value: f32) -> Result<f32, ModuleError> {
    if !value.is_finite() || value <= 0.0 {
        return Err(ModuleError::InvalidInput("value must be finite and > 0"));
    }
    Ok(normalize_value(value))
}

// === 5. INTERNAL HELPERS ====================================================
fn normalize_value(value: f32) -> f32 {
    value
}

// === 6. UNIT TESTS ==========================================================
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rejects_non_positive_input() {
        assert!(example_api(0.0).is_err());
        assert!(example_api(-1.0).is_err());
    }
}
```

---

## 3 Template cho file Rust DSP / Thuật toán Piano cơ (`keylume-dsp/*.rs`)

```rust
//! # `<algo_name>`
//!
//! Thuật toán: `<YIN / MPM / HPS / Onset / Chromagram>`
//! Tham chiếu spec: `docs/dev/02-algorithms-and-dsp-spec.md`
//!
//! - **Input:** mono `f32` PCM (`[-1.0, 1.0]`), `sample_rate` (Hz)
//! - **Output:** `<PitchEstimate / OnsetEvent / ChromaFrame>`
//! - **Real-time safe:** Ghi rõ có allocate trong hàm `process()` hay không!

// === 1. IMPORTS =============================================================

// === 2. CONSTANTS ===========================================================
pub const DEFAULT_WINDOW_SIZE: usize = 2048;
pub const DEFAULT_HOP_SIZE: usize = 512;

// === 3. CONFIG STRUCT (KHÔNG HARD-CODE NGƯỠNG) ==============================
#[derive(Debug, Clone, Copy)]
pub struct AlgoConfig {
    pub sample_rate: u32,
    pub noise_gate_db: f32,
    pub clarity_min: f32,
    pub a4_hz: f32,
}

impl Default for AlgoConfig {
    fn default() -> Self {
        Self {
            sample_rate: 48_000,
            noise_gate_db: -45.0,
            clarity_min: 0.70,
            a4_hz: 440.0,
        }
    }
}

// === 4. ENGINE STATE (PRE-ALLOCATED BUFFERS) ================================
pub struct AlgoEngine {
    config: AlgoConfig,
    // Giữ buffer cấp phát 1 lần ở `new()` để tránh alloc trong vòng lặp audio
}

impl AlgoEngine {
    pub fn new(config: AlgoConfig) -> Self {
        Self { config }
    }

    // === 5. CORE PROCESSING PIPELINE ========================================
    /// Xử lý 1 frame âm thanh. Tuyệt đối không dùng Mutex/I/O/panic tại đây.
    pub fn process_frame(&mut self, _samples: &[f32]) -> Option<f32> {
        // Bước 1: Noise gate / RMS check
        // Bước 2: Windowing & phân tích (FFT / NSDF / HPS)
        // Bước 3: Lọc hài âm & kiểm tra clarity_min
        let _ = self.config;
        None
    }

    /// Cập nhật thông số hiệu chỉnh từ UI (A4 Hz, Noise Gate, Clarity).
    pub fn update_config(&mut self, config: AlgoConfig) {
        self.config = config;
    }
}

// === 6. DSP HELPERS =========================================================
#[inline]
pub fn hz_to_midi(freq_hz: f32, a4_hz: f32) -> f32 {
    69.0 + 12.0 * (freq_hz / a4_hz).log2()
}

// === 7. UNIT TESTS (SYNTHETIC SIGNALS) ======================================
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn maps_a4_reference_to_midi_69() {
        assert!((hz_to_midi(440.0, 440.0) - 69.0).abs() < 1e-4);
        assert!((hz_to_midi(442.0, 442.0) - 69.0).abs() < 1e-4);
    }
}
```

---

## 4 Template cho Dioxus UI Component (`apps/*/components/*.rs`)

```rust
//! # `<ComponentName>`
//!
//! Component giao diện `<mô tả ngắn, vd: Grand Staff SVG / Virtual Keyboard>`.
//! - **Pure UI:** Không đặt logic DSP hoặc I/O trực tiếp trong file này.

// === 1. IMPORTS =============================================================
use dioxus::prelude::*;

// === 2. STYLE / LAYOUT CONSTANTS ============================================
const DEFAULT_HEIGHT_PX: u32 = 160;

// === 3. PROPS ===============================================================
#[derive(Props, Clone, PartialEq)]
pub struct ExampleViewProps {
    pub title: String,
    #[props(default = DEFAULT_HEIGHT_PX)]
    pub height_px: u32,
}

// === 4. COMPONENT ===========================================================
#[component]
pub fn ExampleView(props: ExampleViewProps) -> Element {
    // === 4.1. Signals & Derived State =======================================
    let is_active = use_signal(|| false);

    // === 4.2. Event Handlers ================================================
    let on_toggle = {
        let mut is_active = is_active;
        move |_| is_active.toggle()
    };

    // === 4.3. Render ========================================================
    rsx! {
        section {
            class: "keylume-card",
            style: "min-height: {props.height_px}px;",
            button { onclick: on_toggle, "{props.title} ({is_active})" }
        }
    }
}

// === 5. SUB-COMPONENTS / HELPERS ============================================
// Tách ra file riêng nếu vượt quá 300 LOC.
```

---

## 5 Template cho Integration / Golden WAV Test (`tests/*.rs`)

```rust
//! # `<test_suite_name>`
//!
//! Kiểm tra hồi quy `<nốt đơn / hợp âm / MusicXML>` trên dữ liệu mẫu trong `fixtures/`.
//! - **Ngưỡng pass:** `<vd: >= 97% đúng nốt, <= 2% lỗi quãng 8>`

// === 1. IMPORTS =============================================================

// === 2. FIXTURES & THRESHOLDS ===============================================
// const MIN_ACCURACY: f32 = 0.97;
// const MAX_OCTAVE_ERROR: f32 = 0.02;

// === 3. TEST HELPERS ========================================================
// fn load_wav_mono(rel_path: &str) -> (Vec<f32>, u32) { ... }

// === 4. TEST CASES ==========================================================
// Tên test: <doi_tuong>_<dieu_kien>_<ket_qua_mong_doi>
#[test]
fn upright_c4_mf_detects_within_25_cents() {
    // Arrange -> Act -> Assert
    assert!(true);
}
```

---

## 6 Template cho `justfile` / File cấu hình (`.toml`)

```makefile
# === 1. META & DEFAULT ======================================================
# Keylume Task Runner — chạy `just` để xem danh sách lệnh.
default:
    @just --list

# === 2. FAST LOCAL CHECKS (TIER 1) ==========================================

# === 3. DOCS & QUALITY CHECKS (TIER 2) ======================================

# === 4. BENCHMARKS & COVERAGE ===============================================

# === 5. RELEASE & EXPORT (TIER 3) ===========================================
```

---

## 7 Template bắt buộc cho **MỌI tài liệu Markdown** (`docs/user/` & `docs/dev/`)

> **Quy tắc bắt buộc:** 100% file `.md` trong `docs/` (kể cả `USER Docs`, `DEV Docs`, `ADR`, và `logs/`) **phải có đủ**:
>
> 1. **Bảng thông tin kiểm soát** ngay dưới tiêu đề H1 (có `Mã tài liệu`, `Phiên bản v0.0.x`, `Trạng thái`, `Đối tượng`).
> 2. **Mục `Document Changelog`** ở cuối file để ghi lại mọi thay đổi theo Slow Versioning (`v0.0.1` → `v0.0.1.1` → `v0.0.2`).
> 3. **Đặt tên file không gắn timestamp** (`<ten>-v<version>.docx`); bản `.docx` cũ chuyển vào **`ARCHIVES/docs/`**.

```markdown
# <Tiêu đề tài liệu rõ ràng>

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-<USER/DEV/ADR/LOG>-<NNN>` |
| **Phiên bản tài liệu** | **`v0.0.1.1`** |
| **Trạng thái** | `Draft` / `Review` / `Baseline` / `Deprecated` |
| **Đối tượng đọc** | `USER` / `DEV` |
| **Nguồn chuẩn (SoT)** | `docs/<user|dev>/<ten-file>.md` |
| **Cập nhật lần cuối** | `YYYY-MM-DD` |

---

## 1 Mục đích & Phạm vi
...

## 2 Nội dung chính
...

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.1` | `YYYY-MM-DD` | `Initial` | Khởi tạo tài liệu. |
```

### Template nhanh cho mục trong `ADR` (`docs/dev/adr/NNNN-<slug>.md`)

```markdown
# ADR-0001: <Tiêu đề quyết định kiến trúc>

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-ADR-0001` |
| **Phiên bản tài liệu** | **`v0.0.1.1`** |
| **Trạng thái** | `Proposed` / `Accepted` / `Superseded` |
| **Đối tượng đọc** | `DEV` |
| **Cập nhật lần cuối** | `YYYY-MM-DD` |

## 1 Bối cảnh (Context)
## 2 Các phương án đã cân nhắc (Options)
## 3 Quyết định (Decision)
## 4 Hệ quả & Đánh đổi (Consequences)

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.1` | `YYYY-MM-DD` | `Initial` | Ghi nhận quyết định kiến trúc. |
```

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.1` | `2026-12-26` | `Initial` | Tạo quy chuẩn comment sections cho Rust core, DSP, Dioxus UI, tests, `justfile`, bảng ngưỡng LOC, template Markdown bắt buộc có `Document Changelog` và template ADR. |
| `v0.0.1.1` | `2026-12-26` | `TINY` | Bổ sung quy tắc đặt tên tài liệu không gắn timestamp và lưu bản cũ vào `ARCHIVES/docs/`. |
| `v0.0.1.2` | `2026-12-26` | `TINY` | Đồng bộ tiêu đề mục theo chuẩn ISO 2145 (`KEYLUME-DOC-STD-010`): bỏ dấu chấm sau số mục cuối. |
