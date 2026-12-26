# Keylume — Hướng dẫn UI Design System & Typography (SMuFL / Text Fonts)

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-DEV-009` |
| **Phiên bản tài liệu** | **`v0.0.1.1`** |
| **Trạng thái** | `Baseline` |
| **Đối tượng đọc** | `DEV` |
| **Nguồn chuẩn (SoT)** | `docs/dev/09-ui-and-typography-guide.md` |
| **Cập nhật lần cuối** | `2026-12-26` |

> **Mục tiêu:** Thiết lập hệ thống chữ (ký hiệu âm nhạc **SMuFL** + font chữ tiêu đề/lời/UI) hợp pháp **100% mã nguồn mở** để nhúng offline vào Web PWA & Android APK, đồng thời định hình giao diện **Keylume** dễ đọc khi đặt trên giá nhạc piano cơ ở khoảng cách `50 – 80 cm`.

---

## 1 Music Notation Fonts — Chuẩn SMuFL (Standard Music Font Layout)

Tất cả phần mềm khắc nhạc hiện đại dùng chuẩn **SMuFL** để ánh xạ nốt, dấu lặng, hóa biểu, kỹ thuật diễn tấu vào mã Unicode thống nhất.

### 1.1 Các font SMuFL **Mã nguồn mở** (được phép nhúng offline vào Keylume)

| Font | Nguồn / Đặc điểm | Giấy phép | Vai trò trong Keylume |
| :--- | :--- | :--- | :--- |
| **Leland** | Mặc định của **MuseScore Studio** — nét hiện đại, cân đối, rõ trên màn hình lẫn bản in ([MuseScoreFonts/Leland](https://github.com/MuseScoreFonts/Leland)). | `SIL OFL 1.1` | **Font ký hiệu chính (mặc định)** |
| **Bravura** | Font tham chiếu chuẩn của SMuFL, mặc định của **Dorico** — nét đậm kiểu châu Âu cổ điển, ~3.000 glyph ([steinbergmedia/bravura](https://github.com/steinbergmedia/bravura)). | `SIL OFL 1.1` | **Tùy chọn giao diện Cổ điển** |
| **Petaluma** | Phong cách viết tay Jazz / Real Book của Steinberg ([steinbergmedia/petaluma](https://github.com/steinbergmedia/petaluma)). | `SIL OFL 1.1` | **Tùy chọn giao diện Jazz** |
| **MuseJazz** | Phong cách viết tay Jazz thân thiện trong hệ MuseScore ([musescore/MuseScore](https://github.com/musescore/MuseScore)). | `SIL OFL 1.1` | Dự phòng Jazz theme |
| **Noto Music** | Font mã nguồn mở của Google hiển thị ký hiệu âm nhạc trong text/web/tài liệu ([notofonts/music](https://github.com/notofonts/music)). | `SIL OFL 1.1` | **Fallback ký hiệu trong UI & Docs** |

### 1.2 Các font ký hiệu **Độc quyền (Proprietary)** — CHỈ tham khảo phong cách

> **Cảnh báo giấy phép:** Không đóng gói hay phân phối các font sau vào APK / Web PWA của Keylume nếu không có giấy phép thương mại từ hãng sản xuất.

- **Opus & Helsinki** — font khắc nhạc truyền thống mặc định của **Sibelius**.
- **Maestro & Petrucci** — font cổ điển đi kèm **Finale**.
- **Inkpen2** — font viết tay Jazz của **Sibelius**.

*(Về mặt kỹ thuật, nếu sau này người dùng tự cài hợp pháp trên máy cá nhân, giao diện cài đặt vẫn có thể cho chọn fallback tên font cục bộ).*

---

## 2 Text Fonts (Tiêu đề, Lời bài hát, Ký hiệu diễn tấu & UI)

| Thể loại âm nhạc / Khu vực | Font thương mại / tham khảo kinh điển | Font mã nguồn mở đề xuất nhúng vào Keylume | Ghi chú sử dụng |
| :--- | :--- | :--- | :--- |
| **Classical & Traditional** *(Cổ điển)* | *Palatino* (Sibelius), *Century Schoolbook* (nền của Dorico *Academico*), *Times New Roman*, *Plantin* | **`TeX Gyre Pagella`** (dòng Palatino, GFL) · **`TeX Gyre Schola`** (dòng Century Schoolbook, GFL) · **`Noto Serif`** (`SIL OFL`) | Dùng cho tiêu đề bài hát, lời ca và chữ diễn tấu nghiêng (*dolce, espressivo, legato*). `Noto Serif` hỗ trợ tiếng Việt hoàn hảo. |
| **Jazz & Contemporary** *(Jazz / Hiện đại)* | *Inkpen2 Text*, *Petaluma Script*, *Finale Copyist Text* | **`Petaluma Script`** / **`MuseJazz Text`** *(kiểm tra `OFL.txt` trong repo khi tải)* | Tạo chất viết tay kiểu Real Book khi người dùng bật theme Jazz. |
| **Film, Games & Modern** *(Hiện đại / Sight-reading)* | *Arial*, *Helvetica*, *Optima* | **`Noto Sans`** (`SIL OFL`, đủ tiếng Việt) | Rõ ràng tối đa cho tên nốt, nhãn hợp âm (`Cmaj7/G`), bậc La Mã (`ii–V–I`) và menu. |
| **Số đo thời gian thực (UI)** | Monospace tabular | **`JetBrains Mono`** (`SIL OFL`) | Dùng cho **Hz (`440.0 Hz`)**, **cents (`-3¢`)**, **BPM**, **độ trễ (`42 ms`)** — tránh nhảy giật độ rộng khi số thay đổi. |

### Bộ cặp Font (Theme Presets) dự kiến cho Keylume

| Preset Theme | Notation Font (SMuFL) | Text Font (Sheet) | UI & Numeric Font |
| :--- | :--- | :--- | :--- |
| **Keylume Classic** *(Mặc định)* | `Leland` | `Noto Serif` / `TeX Gyre Pagella` | `Noto Sans` + `JetBrains Mono` |
| **Concert Engraving** | `Bravura` | `TeX Gyre Schola` | `Noto Sans` + `JetBrains Mono` |
| **Jazz Lead Sheet** | `Petaluma` (hoặc `MuseJazz`) | `Petaluma Script` | `Noto Sans` + `JetBrains Mono` |
| **Modern Sight-Read** | `Leland` | `Noto Sans` | `Noto Sans` + `JetBrains Mono` |

---

## 3 Định hướng UI / UX cho Piano cơ & Giá nhạc

### 3.1 Nguyên tắc thiết kế cốt lõi

1. **Đọc rõ từ xa (`50 – 80 cm`):** Khi đặt laptop/máy tính bảng trên giá nhạc piano cơ, nốt nhạc và nhãn hợp âm phải có độ tương phản cao, chữ tối thiểu `14–16 px` cho điều khiển và tỷ lệ phóng to sheet mượt (`75% – 200%`).
2. **Hai chế độ sáng tối ưu môi trường tập đàn:**
   - **Paper Light Mode** *(mặc định ban ngày)*: nền giấy kem dịu (`#FAF8F3`) thay vì trắng gắt `#FFFFFF`, chữ mực `#0F172A` — giảm mỏi mắt như đọc bản in thật.
   - **Studio Dark Mode** *(tập buổi tối)*: nền xanh đêm dịu (`#0B1224`), phím sáng rõ mà không chói mắt phản xạ lên nắp đàn sơn bóng.
3. **Bảng màu ngữ nghĩa cố định (Semantic Colors):**
   - **Tay phải (Treble Clef):** Xanh dương `#2563EB`
   - **Tay trái (Bass Clef):** Xanh ngọc `#0F766E`
   - **Đúng / Khớp nốt:** Xanh lá `#16A34A`
   - **Hơi lệch cao độ / Nhịp (sharp/flat/early/late):** Vàng hổ phách `#D97706`
   - **Sai / Nhắc chờ (Wait-Mode):** Đỏ dịu `#DC2626`
   - **Đang soi sáng (Keylume Glow / Con trỏ hiện tại):** Vàng kim `#F59E0B`
4. **Layout ưu tiên Landscape (màn hình ngang) cho Tablet & Web:**
   - **Thanh trên (Top Bar gọn):** Tên bài / Chế độ · `BPM` · `A4 Hz` · Đèn trạng thái Mic & `ms`.
   - **Vùng chính (~60%):** Khuông nhạc đôi **Grand Staff / Sheet SVG** (hoặc song song Falling Notes ở Phase 3).
   - **Vùng dưới (~30%):** **Bàn phím piano ảo** sáng phím đồng bộ theo nốt đang nghe/đang chờ.
   - **Mục tiêu chạm Android:** mọi nút điều khiển tối thiểu `48 × 48 dp` để bấm nhanh không bị nhầm khi đang gác tay trên phím.
5. **Chế độ tập không phân tâm (Focus Mode):** 1 nút ẩn toàn bộ menu phụ, chỉ giữ bản nhạc + con trỏ + bàn phím ảo + Metronome.

### 3.2 Cấu trúc màn hình MVP (Phase 1)

- **Live Note Detector:** Đồng hồ tuner (`cents` + `Hz`), tên nốt lớn (`C4` / `Đô 4`), Grand Staff 1 nốt, dải bàn phím ảo `C2–C6` (cho phép kéo mở rộng 88 phím).
- **Calibration Drawer:** Chỉnh nhanh `A4 (435–446 Hz)`, `Noise Gate (dB)`, `Clarity`, nút `Đo nền ồn phòng 5 giây`.
- **Flashcard Trainer:** Hiện nốt ngẫu nhiên trên khóa Sol/Fa → bấm đàn thật → đếm chuỗi đúng & tốc độ phản xạ.

---

## 4 Lệnh tải Font mã nguồn mở sau này (CachyOS / `fish`)

*(Chỉ cần chạy khi bắt đầu Phase 1–3; nhớ kiểm tra file `OFL.txt` đi kèm để ghi nhận vào `NOTICE` của dự án và ưu tiên định dạng `.woff2` khi đóng gói Web PWA cho nhẹ).*

```fish
# Tạo thư mục chứa font nội bộ của dự án
mkdir -p assets/fonts/{music,text}

# Cài Noto Serif / Noto Sans / Noto Music / JetBrains Mono trên CachyOS (nếu muốn dùng hệ thống)
sudo pacman -S --needed noto-fonts ttf-jetbrains-mono tex-gyre-fonts

# (Tùy chọn) Tải font SMuFL mới nhất từ GitHub Releases về assets/fonts/music/
# - Bravura:  https://github.com/steinbergmedia/bravura/releases
# - Leland:   https://github.com/MuseScoreFonts/Leland/releases
# - Petaluma: https://github.com/steinbergmedia/petaluma/releases
# - Noto Music: https://github.com/notofonts/music/releases
```

> **Lưu ý dung lượng Offline PWA:** Mỗi font SMuFL đầy đủ (`.otf`/`.woff2`) chỉ khoảng `0.3 – 1.2 MB`. Mặc định chỉ cache **1 font ký hiệu chính (`Leland`) + `Noto Sans` + `JetBrains Mono`**, các theme còn lại (`Bravura`, `Petaluma`) tải & lưu offline theo yêu cầu (on-demand caching).

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.1` | `2026-12-26` | `Initial` | Tổng hợp SMuFL notation fonts (phân tách Open Source SIL OFL vs Proprietary), Text fonts theo thể loại âm nhạc, 4 Preset Theme cho Keylume, định hướng UI/UX giá nhạc piano cơ và lệnh chuẩn bị font trên CachyOS/`fish`. |
| `v0.0.1.1` | `2026-12-26` | `TINY` | Đồng bộ tiêu đề mục theo chuẩn ISO 2145 (`KEYLUME-DOC-STD-010`): bỏ dấu chấm sau số mục cuối. |
