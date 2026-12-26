# Keylume — Tiêu chuẩn trình bày tài liệu kỹ thuật (DOCX & XLSX)

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-STD-010` |
| **Phiên bản tài liệu** | **`v0.0.1.1`** |
| **Trạng thái** | `Baseline` |
| **Đối tượng đọc** | `DEV` |
| **Nguồn chuẩn (SoT)** | `docs/dev/10-document-formatting-standard.md` |
| **Cập nhật lần cuối** | `2026-12-26` |

> **Chuẩn tham chiếu:** Kết hợp quy tắc đánh số thập phân **ISO 2145**, bố cục tối giản kiểu tài liệu kỹ thuật **IEEE**, và nguyên tắc điều hướng số (clickable hyperlinks) cho tài liệu đọc trên màn hình (**DOCX / PDF / XLSX**).

---

## 1 Quy tắc đánh số mục & chương (ISO 2145)

1. **Dùng chữ số Ả Rập phân cấp thập phân:** `1`, `1.1`, `1.2`, `1.2.1` (giới hạn tối đa **3–4 cấp** để dễ đọc).
2. **Không đặt dấu chấm sau chữ số cuối** của tiêu đề:
   - *Đúng:* `1 Yêu cầu phi chức năng`, `1.1 Chỉ tiêu chất lượng`
   - *Tránh:* `1. Yêu cầu phi chức năng.`, `1.1. Chỉ tiêu chất lượng.`
3. **Mục mở đầu trước nội dung chính** đánh số **`0`** (ví dụ: `0 Tóm tắt điều hành, Tầm nhìn & Phạm vi`).
4. **Tham chiếu chéo trong văn bản** ghi rõ số mục (ví dụ: `xem mục 5.1`, không ghi "xem bên dưới").

---

## 2 Trang bìa, Header & Footer tối giản (Minimal Running Head)

| Vùng trang | Nội dung chuẩn | Ghi chú |
| :--- | :--- | :--- |
| **Trang bìa (Page 1)** | Tên dự án · Tiêu đề · Mã tài liệu · Version (`v0.0.x`) · Trạng thái · Ngày phát hành | **Không** có Header, **không** có Footer, **không** có số trang. |
| **Header (Trang 2+)** | Trái: **`KEYLUME — <Tên tài liệu ngắn>`** · Phải: **`v0.0.x`** | Tối giản 1 dòng, cỡ chữ nhỏ `8 pt` màu xám `#64748B`, gạch mảnh dưới. **Không** lặp tagline marketing (như `(100% Rust)`, `Acoustic Piano`...). |
| **Footer (Trang 2+)** | Trái: **`<Mã tài liệu>`** (vd `KEYLUME-DOC-PLAN-001`) · Phải: **`Trang X / Y`** | Tối giản, chỉ dùng dữ liệu định danh & số trang động OpenXML (`PAGE / NUMPAGES`). |

---

## 3 Mục lục (Table of Contents) & Hyperlinks (DOCX / PDF)

1. **Hiển thị tối đa cấp 2 (`H1`, `H2`)** để mục lục gọn gàng (tránh quá tải khi tài liệu dài).
2. **100% mục phải có Hyperlink nội bộ hoạt động ngay** (`<w:hyperlink w:anchor="...">` trỏ tới bookmark ASCII duy nhất `<w:bookmarkStart w:name="_TocKeylume_XXX"/>` trên heading đích) — mở bằng Word, LibreOffice, Google Docs hay xuất PDF đều bấm nhảy được ngay mà không cần nhấn `F9` trước.
3. **Định dạng sạch, không rối mắt:**
   - Bỏ gạch chân (no underline noise) cho liên kết nội bộ; phân biệt bằng màu/độ đậm (`#0F172A` đậm cho H1, `#334155` thụt lề cho H2).
   - Dùng **dot leader** (`..........`) nối tiêu đề với số trang (`PAGEREF` field).
   - Bật `<w:updateFields w:val="true"/>` trong `word/settings.xml` để trình đọc tự cập nhật số trang mới nhất.
4. **URL ngoài** dùng màu xanh lam `#2563EB` phân biệt rõ với hyperlink nội bộ.

---

## 4 Quy chuẩn Bảng biểu, Hình ảnh & Khối code

- **Bảng:** Lặp dòng tiêu đề nền navy `#0F172A` khi sang trang (`tblHeader`), ngăn tách dòng giữa trang (`cantSplit`), màu sọc xen kẽ `#F8FAFC` / `#FFFFFF`, căn trái chữ, căn giữa cột ngắn (Phase/Version/Status), căn phải cột số.
- **Hình / Sơ đồ:** Xuất PNG độ phân giải cao từ SVG (`rsvg-convert`), đặt chú thích nghiêng bên dưới; không để mã Mermaid thô trong `.docx`.
- **Khối code:** Nền `#F1F5F9`, font monospace **`JetBrains Mono`** (`7.5 pt`), viền trái mảnh `#3B82F6`.
- **Font chuẩn tiếng Việt:** `Noto Sans` (body/heading) + `JetBrains Mono` (code/số liệu).

---

## 5 Quy chuẩn cho tài liệu **Excel / Component Matrix (`.xlsx`)** sau này

Khi tạo bảng Excel liệt kê components, crates, thuật toán, test fixtures hoặc checklist:

1. **Tên file không gắn timestamp:** `<ten-bang>-v<version>.xlsx` (bản cũ chuyển vào **`ARCHIVES/docs/`**).
2. **Sheet đầu tiên bắt buộc là `00_INDEX`:**
   - Bảng điều khiển (Doc ID, Version, Status, Last Updated).

   - Danh sách tất cả các sheet kèm **clickable hyperlink công thức**:

     ```excel
     =HYPERLINK("#'01_Crates'!A1", "01 — Crates & Dependencies")
     ```

   - Liên kết quay về **`00_INDEX`** ở ô `A1` trên mọi sheet con (`=HYPERLINK("#'00_INDEX'!A1", "← Mục lục")`).
3. **Sheet cuối cùng là `99_CHANGELOG`** lưu lịch sử phiên bản (đồng bộ quy tắc Slow Versioning `v0.0.1` → `v0.0.1.1` → `v0.0.2`).
4. **Trình bày tối giản:** Cố định dòng tiêu đề (`Freeze Panes`), bật bộ lọc (`AutoFilter`), định dạng màu trạng thái nhất quán (`PASS` xanh lá, `WARN` vàng, `BLOCKED` đỏ, `PLANNED` xám), không gộp ô bừa bãi trong bảng dữ liệu.

---

## 6 Nguồn tham khảo chuẩn

- **ISO 2145:** *Documentation — Numbering of divisions and subdivisions in written documents.*
- **IEEE Technical Documentation & SRS Conventions:** phân tách trang bìa, minimal running head/footer, phân cấp chương mục rõ ràng.
- **Modern Digital DocOps Practices:** bỏ gạch chân liên kết nội bộ, clickable bookmarks + dot leaders, `updateFields` cho OpenXML.

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.1` | `2026-12-26` | `Initial` | Thiết lập tiêu chuẩn trình bày tài liệu kỹ thuật cho Keylume (ISO 2145 numbering, Header/Footer tối giản, TOC clickable hyperlinks, quy chuẩn bảng/sơ đồ và chuẩn Excel component matrix có hyperlink). |
| `v0.0.1.1` | `2026-12-26` | `TINY` | Đồng bộ chính tiêu đề tài liệu theo ISO 2145 (bỏ dấu chấm sau số mục cuối) và sửa lỗi `MD031` quanh khối code Excel để qua `rumdl`. |
