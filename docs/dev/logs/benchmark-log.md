# Keylume — Benchmark & Artifact Size Log

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-LOG-BENCH-001` |
| **Phiên bản tài liệu** | **`v0.0.1.1`** |
| **Trạng thái** | `Active` |
| **Đối tượng đọc** | `DEV` |
| **Nguồn chuẩn (SoT)** | `docs/dev/00-master-plan.md` §1.1, §10.2, §11.3 |
| **Cập nhật lần cuối** | `2026-12-27` |

Log hiệu năng & kích thước: thời gian/frame, RAM, kích thước `.wasm` / `.apk` sau mỗi tối ưu hoặc Release (`00-master-plan.md` §10.2).

## 1 Chỉ tiêu mục tiêu

| Chỉ tiêu | Ngưỡng | Giai đoạn | Nguồn |
| :--- | :--- | :--- | :--- |
| Shell WASM MVP | ≤ `5 MB` (chưa tính ONNX / `.sf2` cache) | Phase 1 | `00-master-plan.md` §1.1 |
| RAM | ≤ `250 MB` (P1–P3); ≤ `600 MB` (khi bật Basic Pitch) | P1–P4 | `00-master-plan.md` §1.1 |
| UI | `60 fps` (không block main thread) | Phase 1 | `00-master-plan.md` §1.1 |
| Audio callback | `0` lần `malloc`/`Mutex` | Mọi Phase | `00-master-plan.md` §1.1 |

## 2 Kết quả đo theo version

| Version | Thời gian / frame | RAM | Kích thước artifact | Ghi chú |
| :--- | :---: | :---: | :---: | :--- |
| `0.0.1` (Phase 0 POC) | `cargo nextest` 27/27 test chạy xong trong `~1.0 s` | — | CLI `keylume-poc` + core `keylume-core` + `keylume-dsp` biên dịch sạch cho cả native & `wasm32-unknown-unknown` | Phase 0 POC hoàn tất; đo frame time & size `.wasm` chi tiết từ Phase 1 |

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.1` | `2026-12-27` | `Initial` | Khởi tạo log hiệu năng & kích thước artifact theo Master Plan §1.1. |
| `v0.0.1.1` | `2026-12-27` | `TINY` (Phase 0 P0.4) | Ghi nhận thời gian chạy suite `cargo nextest` (27 tests) và kiểm tra biên dịch `wasm32-unknown-unknown`. |
