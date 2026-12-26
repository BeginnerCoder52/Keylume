# ADR-0001: Microphone-first cho Piano cơ, Web Offline PWA trước Android

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-ADR-0001` |
| **Phiên bản tài liệu** | **`v0.0.1`** |
| **Trạng thái** | `Accepted` |
| **Đối tượng đọc** | `DEV` |
| **Nguồn chuẩn (SoT)** | `docs/dev/00-master-plan.md` §0, §2, §6 |
| **Cập nhật lần cuối** | `2026-12-27` |

## 1 Bối cảnh (Context)

Người dùng chơi **piano cơ** (không có cổng MIDI), muốn nhận diện nốt/hợp âm, xem khuông nhạc và luyện tập theo nhịp ngay tại đàn, **không phụ thuộc Internet hay cloud** (`00-master-plan.md` §0.1, §1.2).

## 2 Các phương án đã cân nhắc (Options)

| Phương án | Ưu điểm | Nhược điểm |
| :--- | :--- | :--- |
| **A. Mic-first + Web PWA (Dioxus/WASM) → Android** | Dùng được ngay trên laptop/tablet đặt giá nhạc; 100% Rust dùng chung core & UI; không cần cài đặt trước khi thử | Cần xử lý hài âm/độ ngân và độ trễ AudioWorklet; mic HTTPS/localhost |
| B. MIDI keyboard trước | Nhận diện chính xác 100%, độ trễ gần 0 | Không phù hợp đàn cơ (không có MIDI), làm sai bài toán gốc |
| C. Android native trước | AAudio độ trễ thấp, có `RECORD_AUDIO` | Chậm vòng lặp thử nghiệm, cần NDK/SDK từ đầu, khó thử trên giá nhạc laptop |
| D. Cloud AI transcription | Đa âm mạnh | Vi phạm privacy-by-design, có phí, không offline |

## 3 Quyết định (Decision)

Chọn **Phương án A**:

- **Microphone-first**, giữ `trait AudioCapture` mở để sau này mở rộng MIDI (`00-master-plan.md` §0.2, §2).
- **Web Offline-first PWA (Dioxus + WASM)** trước (Phase 1–4), sau đó đóng gói **Android** dùng chung `keylume-*` & UI (Phase 5).
- **100% on-device processing**, không cloud/telemetry.

## 4 Hệ quả & Đánh đổi (Consequences)

- Phải giải quyết sớm rủi ro `R1` (hài âm gây nhảy quãng 8) bằng **Onset Gate + HPS/Sub-harmonic Check** và bộ WAV `C2–C4` mạnh/nhẹ (`00-master-plan.md` §7).
- Phải thiết kế `DspConfig` (A4 Hz, Noise Gate, Clarity) ngay từ Phase 0–1, không hard-code (`00-master-plan.md` §12.4).
- Audio callback luôn lock-free qua `rtrb`/`ringbuf`, không `malloc`/`Mutex` (`00-master-plan.md` §1.1, §12.2).
- Tách sạch `keylume-core`/`keylume-dsp` khỏi nền tảng để Phase 5 chỉ thay implementation của `AudioCapture` + `LocalStore`.

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.1` | `2026-12-27` | `Initial` | Ghi nhận quyết định microphone-first cho piano cơ, Web Offline PWA trước Android và các hệ quả kỹ thuật đi kèm. |
