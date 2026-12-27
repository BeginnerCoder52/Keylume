# Keylume — DSP Accuracy Log

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-LOG-DSP-001` |
| **Phiên bản tài liệu** | **`v0.0.1.1`** |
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
| `0.0.1` (Phase 0 POC) | `fixtures/audio/synth_{c2,c3,c4,d4,a5,c6}_mf_440.wav` (48 kHz mono, 6 hài âm + inharmonicity) | `100%` (`6/6` mẫu `C2–C6`, vd `C4`: `262.31 Hz`, `+4.6 cents`, `clarity=1.00`) | `0%` (`0/6` nhảy quãng 8, gồm `C2` R1) | — *(đo live ở P1)* | Phase 0 DoD đạt trên bộ WAV tổng hợp piano-like; sẽ bổ sung WAV piano cơ thu thật ở P1 |

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.1` | `2026-12-27` | `Initial` | Khởi tạo log độ chính xác DSP với bảng chỉ tiêu mục tiêu theo Master Plan §1.1. |
| `v0.0.1.1` | `2026-12-27` | `TINY` (Phase 0 P0.4) | Ghi nhận kết quả chạy CLI & bộ fixture WAV `synth_{c2,c3,c4,d4,a5,c6}_mf_440.wav`. |
