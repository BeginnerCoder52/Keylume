# Keylume — Chiến lược Kiểm thử & QA

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-DEV-004` |
| **Phiên bản tài liệu** | **`v0.0.1`** |
| **Trạng thái** | `Baseline` |
| **Đối tượng đọc** | `DEV` |
| **Nguồn chuẩn (SoT)** | `docs/dev/00-master-plan.md` §1.1, §6, §11.3, `docs/dev/07-code-templates-and-loc-guide.md` §5 |
| **Cập nhật lần cuối** | `2026-12-27` |

## 1 Kim tự tháp kiểm thử

| Cấp | Phạm vi | Công cụ / Lệnh | Giai đoạn |
| :--- | :--- | :--- | :--- |
| Unit | Từng module `#[cfg(test)]`: chuyển đổi Hz↔MIDI, `DspConfig`, edge cases | `cargo nextest run --workspace` | Mọi Phase |
| Integration / Golden WAV | Hồi quy nhận diện nốt & hợp âm trên `fixtures/audio/` | `tests/*_regression.rs` | Từ Phase 0 |
| WASM compile | Đảm bảo core/DSP biên dịch cho `wasm32-unknown-unknown` | `cargo check --target wasm32-unknown-unknown --workspace` | Từ Phase 0 |
| Gate docs & LOC | Governance `.md`, DOCX ZIP/XML, lint/spell/link, Soft LOC Budget | `just verify-pr` | Mọi Phase |
| Release | `cargo audit`, `cargo llvm-cov`, benchmark, build PWA/Android, test piano thật | `just verify-release vX.Y.Z` | Mỗi tag |

## 2 Bộ fixture WAV chuẩn

- Đặt tại `fixtures/audio/`, đặt tên `<instrument>_<note-or-chord>_<dyn>_<a4>.wav` (vd `upright_c4_mf_440.wav`, `upright_cmaj7_p_442.wav`) — `00-master-plan.md` §8.3.
- File `.wav` fixtures được quản lý qua **Git LFS** (`.gitattributes`).
- Bao phủ tối thiểu: `C3–C6` đơn âm; `C2–C4` mạnh/nhẹ để kiểm tra rủi ro `R1` (nhảy quãng 8).
- **Nguyên tắc 5** (`08-solo-cicd-work-process.md`): luôn test thật trên cây piano cơ ở cuối mỗi Release Loop, không tin 100% vào sine wave tổng hợp.

## 3 Ngưỡng pass theo Phase

| Pha | Chỉ tiêu | Nguồn |
| :--- | :--- | :--- |
| Phase 0 | CLI nhận đúng `C3–C6` đơn âm từ WAV mẫu; `just check-fast` xanh | `00-master-plan.md` §6 |
| Phase 1 | ≥ `97%` đúng nốt, lỗi quãng 8 ≤ `2%`, độ trễ ≤ `100 ms` (laptop), offline 100% | `00-master-plan.md` §1.1, §6 |
| Phase 2 | ≥ `85%` hợp âm cơ bản, hiển thị đúng thể đảo | `00-master-plan.md` §1.1, §6 |
| Phase 5 | Mic latency ≤ `120 ms`, ổn định 30 phút liên tục | `00-master-plan.md` §6 |

## 4 Template test tích hợp

Theo `07-code-templates-and-loc-guide.md` §5: `IMPORTS → FIXTURES & THRESHOLDS → HELPERS → TEST CASES`, tên test `<doi_tuong>_<dieu_kien>_<ket_qua_mong_doi>` (vd `upright_c4_mf_detects_within_25_cents`).

## 5 Ghi nhận kết quả

Mỗi lần chạy regression DSP hoặc release, ghi `% đúng nốt/hợp âm`, `lỗi quãng 8`, `ms latency` vào `docs/dev/logs/dsp-accuracy-log.md`; thời gian/frame, RAM, kích thước `.wasm`/`.apk` vào `docs/dev/logs/benchmark-log.md`.

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.1` | `2026-12-27` | `Initial` | Thiết lập kim tự tháp kiểm thử, quy ước fixture WAV/LFS, ngưỡng pass theo Phase và template test tích hợp. |
