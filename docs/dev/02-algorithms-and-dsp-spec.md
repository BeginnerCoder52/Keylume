# Keylume — Đặc tả Thuật toán & DSP cho Piano cơ

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-DEV-002` |
| **Phiên bản tài liệu** | **`v0.0.1.1`** |
| **Trạng thái** | `Baseline` |
| **Đối tượng đọc** | `DEV` |
| **Nguồn chuẩn (SoT)** | `docs/dev/00-master-plan.md` §5, `docs/dev/07-code-templates-and-loc-guide.md` §3 |
| **Cập nhật lần cuối** | `2026-12-27` |

## 1 Mục đích & Cấu hình bắt buộc

Mọi ngưỡng nhạy cảm **phải nằm trong `DspConfig`** (không hard-code) để hiệu chỉnh, benchmark và lưu kết quả vào `logs/dsp-accuracy-log.md` (`00-master-plan.md` §5).

| Tham số | Giá trị mặc định | Ý nghĩa |
| :--- | :--- | :--- |
| `sample_rate` | `48_000` Hz | Tần số lấy mẫu đầu vào |
| `noise_gate_db` | `-45.0` dBFS | Ngưỡng RMS mở cổng âm thanh |
| `clarity_min` | `0.70` | Độ tin cậy tối thiểu của `f0` |
| `a4_hz` | `440.0` Hz | Chuẩn cao độ tham chiếu (cho phép `435–446 Hz`) |
| `window_size` | `2048` | Kích thước cửa sổ phân tích |
| `hop_size` | `512` | Bước trượt frame |
| `debounce_frames` | `3` | Số frame ổn định trước khi đổi nốt |
| `onset_flux_min` | `0.06` | Ngưỡng spectral flux tương đối báo onset |
| `hps_octave_ratio` | `1.25` | Tỉ lệ điểm HPS để chọn `f0/2` chống nhảy quãng 8 |

## 2 Tiền xử lý Mic Piano cơ (Phase 1, POC ở Phase 0)

1. **RMS/dBFS Noise Gate** + **High-Pass Filter 25 Hz**: lọc ồn phòng/quạt và rung hạ âm dưới `A0 (27.5 Hz)`; chỉ mở cổng khi `RMS > noise_gate_db`.
2. **Spectral Flux / Energy Onset Detection**: so sánh mức tăng năng lượng/phổ giữa frame `t` và `t-1` để tách nốt mới khỏi tiếng ngân (sustain).

## 3 Ánh xạ cao độ & Nhận diện đơn âm

- **Công thức:** `midi = 69 + 12 * log2(f / f_A4)`, `cents = 100 * (midi_f - round(midi_f))`.
- **YIN / McLeod Pitch Method (MPM)**: Normalized Square Difference Function tìm `f0` + `clarity ∈ [0..1]`. Ở Phase 0 (`keylume-dsp`), **YIN được tự cài đặt trên `rustfft`** (tương quan chéo FFT + CMNDF + nội suy parabol) để làm chủ toàn bộ buffer (không alloc mỗi frame); `pitch-detection` / `pyin-rs` giữ là lựa chọn mở rộng cho Phase 1.
- **Hann-Windowed FFT + Parabolic Interpolation**: giảm rò phổ, nội suy đỉnh parabol (`rustfft`).

## 4 Lọc hài âm — Chống nhảy quãng 8 (Rủi ro `R1`)

Dây piano phát hài âm bậc 2/3 mạnh dễ gây nhầm `C3 → C4`: dùng **HPS / Sub-harmonic Verification** — nhân phổ nén hệ số `2, 3, 4` và kiểm tra năng lượng tại `f0 / 2` để chọn đúng nốt gốc, kết hợp Onset Gate. Bộ fixture kiểm thử riêng `C2–C4` mạnh/nhẹ (`00-master-plan.md` §7 `R1`).

## 5 Lộ trình thuật toán theo Phase

| Nhóm | Thuật toán | Crate / Tự viết | Phase |
| :--- | :--- | :--- | :---: |
| Đơn âm | YIN / MPM, Hann FFT + Parabolic | `pitch-detection`, `pitch-detector`, `rustfft` | P1 |
| Hợp âm mic | 12-Bin Chromagram + Template Matching | `chord_detector` | P2 |
| Nhạc lý | Pitch-Class Set + Interval Matching, Krumhansl–Schmuckler | `tonal_rs`, `mt-rs` | P2–P3 |
| Đa âm AI | Basic Pitch (CQT + CNN) + `rubato` resample 22.05 kHz | `basic-pitch-rs` + `tract` | P4 |
| Wait-Mode | Event Window Matching + Hysteresis Debounce | Tự viết (`keylume-practice`) | P4 |
| Nhịp ↔ giây | Piecewise-Linear `TempoMap` | Tự viết (`keylume-score`) | P3 |
| Rubato | Online / Streaming DTW (Sakoe-Chiba / FastDTW) | `dtw-rs` / `Ledger-Donjon/dtw` | P6 |

## 6 Tiêu chí chấp nhận

- **Phase 0 (DoD):** nhận đúng `C3–C6` đơn âm trên CLI từ WAV mẫu (`00-master-plan.md` §6).
- **Phase 1 (NFR):** ≥ `97%` đúng nốt, lỗi quãng 8 ≤ `2%`, độ trễ ≤ `60–100 ms` (`00-master-plan.md` §1.1).
- **Phase 2:** ≥ `85%` hợp âm trưởng/thứ/7 cơ bản (`00-master-plan.md` §1.1).

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.1` | `2026-12-27` | `Initial` | Đặc tả `DspConfig`, tiền xử lý mic, YIN/MPM, HPS chống nhảy quãng 8 và lộ trình thuật toán theo Master Plan §5. |
| `v0.0.1.1` | `2026-12-27` | `PATCH` (Phase 0 P0.3) | Bổ sung `onset_flux_min`, `hps_octave_ratio`, `debounce_frames` vào `DspConfig`; ghi rõ YIN tự cài trên `rustfft` ở Phase 0 để giữ buffer pre-allocated. |
