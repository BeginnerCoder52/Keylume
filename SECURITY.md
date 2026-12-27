# Keylume — Chính sách Bảo mật & Quyền riêng tư (SECURITY)

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-SECURITY-001` |
| **Phiên bản tài liệu** | **`v0.0.1`** |
| **Trạng thái** | `Baseline` |
| **Đối tượng đọc** | `USER` / `DEV` |
| **Nguồn chuẩn (SoT)** | `docs/dev/00-master-plan.md` §1.2, §10.3 |
| **Cập nhật lần cuối** | `2026-12-27` |

## 1 Quyền riêng tư theo thiết kế

- **100% On-Device Processing:** Tín hiệu microphone được xử lý trong RAM của thiết bị; **không ghi âm nền, không gửi audio lên máy chủ, không telemetry/SDK theo dõi**.
- **Quyền tối thiểu:** Chỉ xin `RECORD_AUDIO` khi người dùng chủ động bấm *Bắt đầu nghe*, luôn hiển thị trạng thái mic.
- **Dữ liệu cục bộ:** Sheet nhạc, bản thu test và lịch sử tập luyện nằm trên thiết bị; có chức năng xóa sạch / xuất sao lưu một chạm.
- **Bản quyền:** Ứng dụng không phát tán sheet nhạc có bản quyền; người dùng tự nhập file hợp pháp.

## 2 Phụ thuộc & Giấy phép

- Mã nguồn: `MIT OR Apache-2.0`; mọi dependency mới phải qua `cargo deny check` (chặn GPL/AGPL & nguồn lạ).
- Model `nmp.onnx` (Spotify Basic Pitch): `Apache-2.0`, ghi rõ nguồn & `NOTICE` khi đóng gói.
- Font nhúng: chỉ dùng font `SIL OFL 1.1` / `GFL` theo `docs/dev/09-ui-and-typography-guide.md` §1.1; font độc quyền chỉ tham khảo.
- SoundFont `.sf2`: chỉ chọn bản có giấy phép mở rõ ràng trước khi phân phối APK.

## 3 Báo cáo lỗ hổng

- Chạy `cargo audit` & `cargo deny check` ở mỗi Release Gate (`just verify-release vX.Y.Z`).
- Nếu phát hiện lỗ hổng bảo mật, mở **GitHub Security Advisory** riêng tư tại repo `BeginnerCoder52/Keylume` thay vì issue công khai; không đính kèm dữ liệu âm thanh hay thông tin cá nhân.

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.1` | `2026-12-27` | `Initial` | Thiết lập chính sách quyền riêng tư on-device, kiểm soát giấy phép/phụ thuộc và kênh báo cáo lỗ hổng. |
