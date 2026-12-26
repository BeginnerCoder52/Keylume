# Keylume — Hướng dẫn đóng góp (CONTRIBUTING)

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-CONTRIBUTING-001` |
| **Phiên bản tài liệu** | **`v0.0.1`** |
| **Trạng thái** | `Baseline` |
| **Đối tượng đọc** | `DEV` |
| **Nguồn chuẩn (SoT)** | `docs/dev/00-master-plan.md`, `docs/dev/07-code-templates-and-loc-guide.md`, `docs/dev/08-solo-cicd-work-process.md` |
| **Cập nhật lần cuối** | `2026-12-27` |

## 1 Nguyên tắc chung

- **100% Rust** cho toàn bộ logic & DSP; on-device, không telemetry, không cloud (`00-master-plan.md` §0.2, §1.2).
- **Markdown là nguồn chuẩn duy nhất**; không sửa tay `.docx` (`00-master-plan.md` §9.3).
- **Slow Versioning:** `v0.0.1` → `v0.0.1.1` → `v0.0.2`; Cargo SemVer 3 phần (`00-master-plan.md` §9).

## 2 Chu trình làm việc (Solo CI/CD 7 bước)

Xem chi tiết tại `docs/dev/08-solo-cicd-work-process.md` §1–§2:

1. `PLAN` (1 task nhỏ)
2. `DESIGN` (branch `feat/<scope>-<slug>`)
3. `BUILD` (template + unit test, ≤ 300–500 LOC)
4. `VERIFY LOCAL`
5. `CI GATE`
6. `INTEGRATE & LOG` (Squash Merge)
7. `RELEASE / RETRO`

- **Conventional Commits:** `<type>(<scope>): <tóm tắt>` với scope chuẩn `core`, `dsp`, `theory`, `score`, `practice`, `audio`, `storage`, `web`, `android`, `docs`, `ci`, `release`.
- **Không dùng `--no-verify`**; mọi `.md` có Metadata Header + `Document Changelog` trong cùng commit.

## 3 Cổng kiểm tra trước khi commit / push / tag

| Lệnh | Cổng |
| :--- | :--- |
| `just check-fast` | Tier 1: `fmt`, `clippy -D warnings`, `nextest` — trước mỗi commit |
| `just verify-pr` | Tier 2: Tier 1 + docs/LOC/lint + `machete` + `deny` + `wasm32 check` |
| `just verify-release vX.Y.Z` | Tier 3 (strict): Tier 2 + `audit` + `llvm-cov` + changelog preview |

## 4 Code template & đặt tên

- Comment sections cố định, bắt đầu bằng `// === 1.` (`docs/dev/07-code-templates-and-loc-guide.md` §2–§5).
- Naming: crate `keylume-kebab-case`, module `snake_case`, type `UpperCamelCase`, const `SCREAMING_SNAKE_CASE` (`00-master-plan.md` §8.3).
- Mọi tham số DSP nằm trong `DspConfig`, không hard-code; không alloc/Mutex trong audio callback (`00-master-plan.md` §5, §12).

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.1` | `2026-12-27` | `Initial` | Khởi tạo hướng dẫn đóng góp theo Solo CI/CD Loop, Conventional Commits, cổng Self-Verify 3 cấp và quy chuẩn code/đặt tên. |
