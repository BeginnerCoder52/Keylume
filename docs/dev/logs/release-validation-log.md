# Keylume — Release Validation Log

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-LOG-001` |
| **Phiên bản tài liệu** | **`v0.0.5.4`** |
| **Trạng thái** | `Active` |
| **Đối tượng đọc** | `DEV` |
| **Nguồn chuẩn (SoT)** | `docs/dev/logs/release-validation-log.md` |
| **Cập nhật lần cuối** | `2027-01-01` |

Nhật ký tự kiểm tra & xác thực (Self-Verify & Validate) cho từng release tài liệu và mã nguồn.

---

## `v0.0.5.4` (3-Page Web Layout Spec `v0.0.5.3`) — `2027-01-01`

- **Phạm vi:** Chốt kiến trúc 3 trang chính (`Note Detector`, `Upload Sheet/MIDI`, `Play & Practice` với Tempo Maker + 1 dòng sheet + 4 chế độ hiển thị) trong `09-ui-and-typography-guide.md` (`v0.0.1.3`) và `00-master-plan.md` (`v0.0.5.3`); xuất `dist/docs/keylume-master-plan-v0.0.5.3.docx` và lưu `v0.0.5.2` vào `ARCHIVES/docs/`.
- **Kiểm tra tự động:** PASS (`just check-docs` + `just check-loc` + `pre-commit`).

## `v0.0.5.3` (Live Staff SVG Spec `v0.0.5.2` + Sketch Reference) — `2026-12-28`

- **Phạm vi:** Bổ sung đặc tả `LiveStaffSvg` (vẽ 1 nốt & xếp chồng hợp âm theo `sketches/sketch_1.png`) vào `09-ui-and-typography-guide.md` (`v0.0.1.2`) và `00-master-plan.md` (`v0.0.5.2`); xuất `dist/docs/keylume-master-plan-v0.0.5.2.docx` và lưu `v0.0.5.1` vào `ARCHIVES/docs/`.
- **Kiểm tra tự động:** `just check-docs` PASS (`7/7`, `16/16` files `rumdl`/`typos`/`lychee` sạch, DOCX `v0.0.5.2` `1,002,417 bytes` / `41` TOC links); `just check-loc` PASS (`36` files, `0` warnings).

## `v0.0.5.2` (Phase 0 Complete + 4 Excel Architecture Docs) — `2026-12-28`

- **Phạm vi:** Hoàn tất P0.4 (`apps/poc` CLI, `fixtures/`, `27/27` tests PASS) và phát hành 4 bảng Excel kiến trúc tại `dist/docs/` (`component-list`, `interface-list`, `api-list`, `data-dictionary`, đều ở `v0.0.1`).
- **Kiểm tra tự động:**
  - `just check-fast`: PASS (`27/27` tests, `clippy -D warnings`, `fmt`)
  - `just check-docs`: PASS (`12/12` Markdown governance, `rumdl`, `typos`, `lychee`, `cargo doc`)
  - `just check-loc`: PASS (`36+` files, `0` warnings)
  - `cargo machete` & `wasm32-unknown-unknown` & `cargo deny check`: PASS
  - `4/4 XLSX`: PASS (`00_INDEX` clickable hyperlinks, `A1` back-links, `99_CHANGELOG`, `freeze_panes`, `AutoFilter`)

## `v0.0.5.1` (Git SHA-256 Baseline & Changelog Generator) — `2026-12-27`

- **Phạm vi:** Đồng bộ local repo với GitHub ở định dạng **`SHA-256`** (`git init -b main --object-format=sha256`); phát hiện `git-cliff 2.14.2` lỗi `unknown object format 'sha256'` (libgit2) nên thay bằng **`scripts/gen-changelog.sh`** (thuần `git log`, không phụ thuộc độ dài hash). Cập nhật `justfile` (`just changelog`), `scripts/verify-gate.sh`, `.github/workflows/ci.yml`, `scripts/setup-*.sh`, `README.md`, `00-master-plan.md` (`v0.0.5.1`), `08-solo-cicd-work-process.md` (`v0.0.1.2`); xóa `cliff.toml`.
- **Snapshot phát hành:** `dist/docs/keylume-master-plan-v0.0.5.1.docx`
- **Kết quả kiểm tra thật (`./scripts/verify-gate.sh pr`):**
  - `git rev-parse --show-object-format`: **PASS** (`sha256`, khớp `object-format=sha256` của GitHub)
  - `./scripts/gen-changelog.sh --tag v0.0.5`: **PASS** (đúng định dạng Conventional Commits, `rumdl`/`typos` sạch, không nhúng commit hash)
  - `Doc Governance (ID + Version + Document Changelog)`: **PASS** (`6/6` file `.md`)
  - `DOCX Naming & ARCHIVES` + `TOC 41 hyperlink / Minimal H/F`: **PASS**
  - `rumdl`, `typos`, `lychee --offline`, `check-loc.sh`, `setup-*.sh`: **PASS**
  - **Ghi chú:** Xác thực HTTPS cần **PAT** làm password (GitHub không nhận password tài khoản) + `git config --global credential.helper store` để tránh hỏi lặp bởi `git push` và `git lfs pre-push`.

## `v0.0.5` (Document Formatting Standard, Clickable TOC & Minimal H/F) — `2026-12-26`

- **Phạm vi:** Thêm `docs/dev/10-document-formatting-standard.md` (`v0.0.1.1`, chuẩn ISO 2145 + Header/Footer tối giản + TOC/Excel hyperlinks); đồng bộ tiêu đề mục theo ISO 2145 ở `07` (`v0.0.1.2`), `08`, `09` (`v0.0.1.1`); nâng Master Plan lên **`v0.0.5`**; chuyển bản `v0.0.4` vào `ARCHIVES/docs/`; đưa bộ sinh `.docx` chuẩn vào `scripts/build_docx.py` và nối `just export-plan` với script này; bổ sung kiểm tra TOC/H-F vào `scripts/check-docs.sh`.
- **Snapshot phát hành:** `dist/docs/keylume-master-plan-v0.0.5.docx` (`1,000,332 bytes`)
- **Kết quả kiểm tra thật (`./scripts/verify-gate.sh pr`):**
  - `TOC clickable`: **PASS** (`41/41` mục H1/H2 có `<w:hyperlink w:anchor="_TocKeylume_NNN">` trỏ tới bookmark ASCII duy nhất, `41` dot leader, `41` trường `PAGEREF`, `0` gạch chân, bật `updateFields=true` — nhảy được ngay không cần `F9`).
  - `Minimal Running Head / Footer`: **PASS** (Header `KEYLUME — Kế hoạch dài hạn` + `v0.0.5`; Footer `KEYLUME-DOC-PLAN-001` + `Trang X / Y`; không còn `(100% Rust)`, `Acoustic Piano`, `Offline-first`; bìa không header/footer).
  - `ISO 2145 numbering`: **PASS** (heading `0`, `0.1`, `1`, `1.1`… không dấu chấm sau số cuối; `--shift-heading-level-by=-1` để TOC hiển thị đúng 2 cấp).
  - `Doc Governance (ID + Version + Document Changelog)`: **PASS** (`6/6` file `.md`)
  - `DOCX Naming & ARCHIVES`: **PASS** (`dist/docs/` chỉ `v0.0.5`; `ARCHIVES/docs/` giữ `v0.0.1`–`v0.0.4` không timestamp)
  - `DOCX ZIP/XML integrity`: **PASS** (`22` entries, `4/4` ảnh PNG nhúng, `0` Mermaid thô, `updateFields=true`)
  - `check-loc.sh`, `rumdl`, `typos`, `lychee --offline`, `setup-*.sh`: **PASS**
  - **Git baseline (`2026-12-27`):** `git init -b main`, `core.hooksPath=.githooks` (`pre-commit` Tier 1 / `pre-push` Tier 2 + Git LFS), `.gitignore`, `.gitattributes` (LFS cho `.onnx`, `.sf2`, WAV fixtures), `.github/workflows/ci.yml` (guard docs-only), commit gốc theo **Conventional Commits** và tag chú thích **`v0.0.5`** *(changelog generator được điều chỉnh ở `v0.0.5.1` do SHA-256)*.
  - **Ghi chú:** `Cargo.toml` chưa khởi tạo nên `cargo fmt`/`clippy`/`nextest`/`cargo doc` được skip có chủ đích (chờ Phase 0).

## `v0.0.4` (Ubuntu Setup + Automated Gate Scripts) — `2026-12-26`

- **Phạm vi:** Bổ sung hướng dẫn **Ubuntu/Debian** và 5 script tự động trong `scripts/` (`setup-ubuntu.sh`, `setup-cachyos.fish`, `check-docs.sh`, `check-loc.sh`, `verify-gate.sh`) + `justfile` gốc; nâng Master Plan lên **`v0.0.4`** và chuyển `v0.0.3` sang `ARCHIVES/docs/`.
- **Snapshot phát hành:** `dist/docs/keylume-master-plan-v0.0.4.docx` (`997,355 bytes`)
- **Kết quả kiểm tra thật (`./scripts/verify-gate.sh pr`):**
  - `rumdl check .`: PASS (`0` lỗi sau khi thêm `.rumdl.toml` tắt `MD013` & sửa 8 dòng trống)
  - `typos`: PASS (`0` lỗi sau khi thêm `_typos.toml` whitelist từ tiếng Việt)
  - `lychee --offline`: PASS (`41` links, `0` lỗi)
  - `Doc Governance (ID + Version + Document Changelog)`: PASS (`5/5` file `.md`)
  - `DOCX Naming & ARCHIVES`: PASS (`dist/docs/` chỉ có `v0.0.4`; `ARCHIVES/docs/` có `v0.0.1`–`v0.0.3` không timestamp)
  - `Active DOCX ZIP/XML integrity`: PASS (`22` entries, không lộ Mermaid thô)
  - `check-loc.sh`: PASS (`10` file quét, `0` cảnh báo vượt ngưỡng LOC)
  - `setup-ubuntu.sh` & `setup-cachyos.fish`: PASS (`bash -n`, `fish -n`, `--with-web --dry-run`)
  - **Ghi chú:** `Cargo.toml` chưa khởi tạo nên `cargo fmt`/`clippy`/`nextest`/`cargo doc` được skip có chủ đích (chờ `git init` & Phase 0).

## `v0.0.3` (ARCHIVES, No-Timestamp Naming & UI/Fonts) — `2026-12-26`

- **Phạm vi:** Tạo `ARCHIVES/docs/` lưu bản cũ (`v0.0.1`, `v0.0.2` đã chuyển & bỏ timestamp); thêm `09-ui-and-typography-guide.md` (`v0.0.1`); cập nhật `07-code-templates-and-loc-guide.md` (`v0.0.1.1`) và Master Plan **`v0.0.3`**.
- **Snapshot lưu trữ:** `ARCHIVES/docs/keylume-master-plan-v0.0.3.docx` (`996,522 bytes`)
- **Kết quả kiểm tra:**
  - `ZIP Integrity`: PASS (`0` entry lỗi)
  - `XML / Relationships validation`: PASS (`18/18` file XML/rels hợp lệ)
  - `Embedded Media`: PASS (`4/4` ảnh PNG: Cover emblem, Architecture, 6-Phase Roadmap, Solo CI/CD 7-Step Loop)
  - `Content Check (SMuFL / Leland / Bravura / v0.0.3)`: PASS
  - `Doc Governance Check (id + ver + Document Changelog)`: PASS (`5/5` file `.md` trong `docs/`)
  - `ARCHIVES Layout Check`: PASS (`dist/docs/` chỉ giữ `v0.0.3`; `ARCHIVES/docs/` giữ `v0.0.1`, `v0.0.2` không timestamp)

## `v0.0.2` (Document Governance Update) — `2026-12-26`

- **Phạm vi:** Bổ sung `07-code-templates-and-loc-guide.md` (`v0.0.1`), `08-solo-cicd-work-process.md` (`v0.0.1`), cập nhật Master Plan lên **`v0.0.2`** (chu trình tuần hoàn Solo CI/CD 7 bước, quy chuẩn comment sections/LOC, bắt buộc `Document Changelog` ở mọi `.md`).
- **Snapshot lưu trữ:** `ARCHIVES/docs/keylume-master-plan-v0.0.2.docx` (`994,523 bytes`)
- **Kết quả kiểm tra:**
  - `ZIP Integrity`: PASS (`0` entry lỗi)
  - `XML / Relationships validation`: PASS (`18/18` file XML/rels hợp lệ)
  - `Embedded Media`: PASS (`4/4` ảnh PNG: Cover emblem, Architecture diagram, 6-Phase Roadmap diagram, Solo CI/CD 7-Step Loop diagram)
  - `Raw Mermaid leakage`: PASS (không còn khối `flowchart LR` thô trong `.docx`)
  - `Doc Governance Check (id + ver + Document Changelog)`: PASS (`4/4` file `.md` trong `docs/`)

## `v0.0.1` (Document Baseline) — `2026-12-26`

- **Phạm vi:** Phát hành bản nền tảng Master Plan (`KEYLUME-DOC-PLAN-001` `v0.0.1`).
- **Nguồn chuẩn (SoT):** `docs/dev/00-master-plan.md` (`44 KB`)
- **Snapshot lưu trữ:** `ARCHIVES/docs/keylume-master-plan-v0.0.1.docx` (`846 KB`)
- **Công cụ build:** `pandoc 3.11` + `rsvg-convert` + Python `lxml`/`zipfile` (tùy chỉnh OpenXML bìa, header/footer, bảng, trang A4, font `Noto Sans` / `JetBrains Mono`).
- **Kết quả kiểm tra:**
  - `ZIP Integrity`: PASS (`0` entry lỗi)
  - `XML / Relationships validation`: PASS (`18/18` file XML/rels hợp lệ)
  - `Embedded Media`: PASS (`3/3` ảnh PNG: Cover emblem, Architecture diagram, 6-Phase Roadmap diagram)
  - `Raw Mermaid leakage`: PASS (không còn khối `flowchart LR` thô trong `.docx`)
  - `Sections / Headers / Footers`: PASS (Section 1 Cover không header/footer; Section 2 Body có header + footer + số trang động `PAGE / NUMPAGES`)
  - `Visual PNG check`: PASS (đã duyệt 3 hình, chữ tiếng Việt rõ, không đè nhau)
- **Ghi chú:** Máy chưa cài `libreoffice`, `rumdl`, `typos`, `lychee`, `git-cliff`, `just` nên các cổng doc-lint tự động sẽ kích hoạt ngay sau khi người dùng cài các gói ở hướng dẫn CachyOS/`fish`.

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.1` | `2026-12-26` | `Initial` | Ghi biên bản xác thực đầu tiên cho Master Plan `v0.0.1`. |
| `v0.0.2` | `2026-12-26` | `PATCH` | Áp dụng chuẩn Metadata Header + `Document Changelog` bắt buộc và mở mục validation cho `v0.0.2`. |
| `v0.0.3` | `2026-12-26` | `PATCH` | Cập nhật đường dẫn `ARCHIVES/docs/` không timestamp và mở mục validation cho `v0.0.3`. |
| `v0.0.4` | `2026-12-26` | `PATCH` | Ghi nhận bộ script tự động + setup Ubuntu/CachyOS và biên bản chạy thật `./scripts/verify-gate.sh pr`. |
| `v0.0.5` | `2026-12-26` | `PATCH` | Bổ sung biên bản xác thực `v0.0.5`: TOC 41 hyperlink bấm nhảy, Header/Footer tối giản, chuẩn ISO 2145 & `scripts/build_docx.py`. |
| `v0.0.5.1` | `2026-12-27` | `TINY` | Ghi nhận baseline Git **SHA-256**, thay `git-cliff` bằng `scripts/gen-changelog.sh` và kết quả self-verify sau điều chỉnh. |
| `v0.0.5.2` | `2026-12-28` | `TINY` | Ghi nhận hoàn tất Phase 0 P0.4 (`27/27` tests) và 4 tài liệu Excel kiến trúc `v0.0.1`. |
| `v0.0.5.3` | `2026-12-28` | `TINY` | Ghi nhận cập nhật đặc tả `LiveStaffSvg` từ `sketches/sketch_1.png` và xuất DOCX `v0.0.5.2`. |
| `v0.0.5.4` | `2027-01-01` | `TINY` | Ghi nhận cập nhật layout 3 trang chính (`09-ui-and-typography-guide.md` `v0.0.1.3`, Master Plan `v0.0.5.3`) & xuất DOCX `v0.0.5.3`. |
