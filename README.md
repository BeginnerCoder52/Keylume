# Keylume — Piano cơ, Nhận diện nốt & Học Sheet Music (100% Rust)

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-README-001` |
| **Phiên bản tài liệu** | **`v0.0.5.1`** |
| **Trạng thái** | `Baseline` |
| **Đối tượng đọc** | `USER` / `DEV` |
| **Nguồn chuẩn (SoT)** | `docs/dev/00-master-plan.md` |
| **Cập nhật lần cuối** | `2026-12-27` |

**Keylume** là ứng dụng học piano cơ chạy **100% on-device bằng Rust**: nghe nốt bạn đánh qua microphone, hiển thị phím đàn & vị trí nốt trên khuông nhạc, phân tích Sheet Music / MIDI và luyện tập theo từng nhịp. Kiến trúc: **Web Offline-first (PWA + WASM/Dioxus)** trước, sau đó đóng gói **Android** dùng chung core.

## 1 Điều hành & Quyết định cốt lõi

- **Tên ứng dụng:** Keylume (*Key* + *Lume*), workspace crate prefix `keylume-`.
- **Đàn mục tiêu:** Piano cơ (microphone-first, có calibration A4, noise gate, HPS lọc hài âm).
- **Versioning:** Slow Granular `v0.0.1` → `v0.0.1.1` → `v0.0.2` → ... → `v1.0.0`.
- **Tài liệu chuẩn:** `docs/dev/00-master-plan.md` (Markdown là nguồn chuẩn duy nhất); bản Word phát hành tại `dist/docs/`, bản cũ tại `ARCHIVES/docs/`.

## 2 Cấu trúc thư mục

| Đường dẫn | Nội dung |
| :--- | :--- |
| `docs/user/` | Tài liệu hướng dẫn người dùng (sẽ tạo từ Phase 1) |
| `docs/dev/` | Master Plan, chuẩn code/UI/định dạng tài liệu, ADR & logs |
| `dist/docs/` | Snapshot `.docx` hiện hành |
| `ARCHIVES/docs/` | Snapshot `.docx` các phiên bản cũ (không timestamp) |
| `scripts/` | Setup CachyOS/Ubuntu, sinh `.docx`, kiểm tra docs/LOC & self-verify gate |
| `justfile` | Task runner gom mọi lệnh kiểm tra & phát hành |
| `.githooks/` | Local CI Gate (`pre-commit` Tier 1, `pre-push` Tier 2 + Git LFS) |

## 3 Git Workflow tóm tắt

- Nhánh chính `main` luôn xanh; làm việc trên `feat/<scope>-<slug>`, `fix/...`, `docs/...`, `chore/...`.
- **Conventional Commits** (`<type>(<scope>): <tóm tắt>`) để `scripts/gen-changelog.sh` sinh `CHANGELOG.md` (tương thích repo **SHA-256**).
- Trước commit: `just check-fast`; trước merge/push: `just verify-pr`; trước tag: `just verify-release vX.Y.Z`.
- Không dùng `--no-verify`; mọi tài liệu `.md` có Metadata Header + `Document Changelog`.
- Chi tiết: `docs/dev/08-solo-cicd-work-process.md` & Master Plan mục 8.

## 4 Lệnh nhanh

```bash
git config core.hooksPath .githooks   # đã thiết lập khi init repo
just --list                           # xem mọi task
just verify-pr                        # Local CI Gate (docs + LOC + lint)
just export-plan v0.0.5.1             # xuất lại Master Plan .docx chuẩn
just changelog                        # xem trước CHANGELOG.md (SHA-256 safe)
```

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.5` | `2026-12-27` | `Initial` | Khởi tạo README gốc cùng mốc baseline tài liệu `v0.0.5` và hạ tầng Git (hooks, CI, changelog, Git LFS). |
| `v0.0.5.1` | `2026-12-27` | `TINY` | Ghi nhận repo Git **SHA-256** và bộ sinh changelog thay thế `git-cliff` (`scripts/gen-changelog.sh`). |
