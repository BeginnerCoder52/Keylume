# Keylume — DSP Accuracy Log

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-LOG-DSP-001` |
| **Phiên bản tài liệu** | **`v0.0.1`** |
| **Trạng thái** | `Active` |
| **Đối tượng đọc** | `DEV` |
| **Nguồn chuẩn (SoT)** | `docs/dev/00-master-plan.md` §1.1, §5, §10.2, `docs/dev/02-algorithms-and-dsp-spec.md` |
| **Cập nhật lần cuối** | `2026-12-27` |

Log độ chính xác DSP: `% đúng nốt/hợp âm`, `tỉ lệ lỗi quãng 8`, `độ trễ ms` theo từng version (`00-master-plan.md` §10.2). Cập nhật sau mỗi PR DSP hoặc Release.

## 1 Chỉ tiêu mục tiêu

| Chỉ tiêu | Ngưỡng | Phase | Nguồn |
| :--- | :--- | :---: | :--- |
| Đúng nốt đơn `C3–C6` (phòng yên tĩnh vừa) | ≥ `97%` | P1 | `00-master-plan.md` §1.1 |
| Lỗi nhảy quãng 8 | ≤ `2%` | P1 | `00-master-plan.md` §1.1 |
| Hợp âm trưởng/thứ/7 cơ bản | ≥ `85%` | P2 | `00-master-plan.md` §1.1 |
| Độ trễ nhận diện đơn âm | ≤ `60–100 ms` (Web), ≤ `120 ms` (Android) | P1 / P5 | `00-master-plan.md` §1.1 |

## 2 Kết quả đo theo version

| Version | Fixture / Điều kiện | Đúng nốt | Lỗi quãng 8 | Độ trễ | Ghi chú |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `0.0.1` (Phase 0 POC) | Chưa đo — chờ `fixtures/audio/` WAV piano cơ (P0.5) | — | — | — | Phase 0 DoD: CLI nhận đúng `C3–C6` từ WAV mẫu |

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.1` | `2026-12-27` | `Initial` | Khởi tạo log độ chính xác DSP với bảng chỉ tiêu mục tiêu theo Master Plan §1.1. |
