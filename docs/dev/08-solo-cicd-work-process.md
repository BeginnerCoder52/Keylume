# Keylume — Chu trình làm việc tuần hoàn (Solo CI/CD Work Process)

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Mã tài liệu** | `KEYLUME-DOC-DEV-008` |
| **Phiên bản tài liệu** | **`v0.0.1.2`** |
| **Trạng thái** | `Baseline` |
| **Đối tượng đọc** | `DEV` |
| **Nguồn chuẩn (SoT)** | `docs/dev/08-solo-cicd-work-process.md` |
| **Cập nhật lần cuối** | `2026-12-26` |

> **Triết lý:** Dù làm việc **1 mình**, áp dụng **chu trình tuần hoàn ngắn chuẩn CI/CD** giúp không bao giờ bị "ngợp" khi dự án lớn dần, luôn có điểm quay lui an toàn, tài liệu không bị lỗi thời và mọi release đều được tự động xác thực.

---

## 1 Vòng lặp tuần hoàn 7 bước (Keylume Solo CI/CD Loop)

Áp dụng mô hình **PDCA + DevSecOps Loop** tinh gọn cho 1 người:

```mermaid
flowchart LR
    S1["1. PLAN<br/>(Chọn 1 task nhỏ)"] --> S2["2. DESIGN<br/>(Branch + Spec/ADR ngắn)"]
    S2 --> S3["3. BUILD<br/>(Code theo Template + Test)"]
    S3 --> S4["4. VERIFY LOCAL<br/>(just check-fast / verify-pr)"]
    S4 --> S5["5. CI GATE<br/>(GitHub Actions tự chạy)"]
    S5 --> S6["6. INTEGRATE & LOG<br/>(Squash Merge + Changelog)"]
    S6 --> S7["7. RELEASE / RETRO<br/>(Tag v0.0.x + Kiểm tra thực tế)"]
    S7 --> S1
```

---

## 2 Chi tiết từng bước & Tiêu chí qua cổng (Exit Criteria)

| Bước | Hành động cụ thể (1 người làm) | Thời lượng gợi ý | Tiêu chí qua cổng (Gate) |
| :--- | :--- | :---: | :--- |
| **1. PLAN** | Chọn **1 mục tiêu nhỏ nhất có thể test được** (vd: "thêm Noise Gate vào `keylume-dsp`"). Ghi vào task list / GitHub Issue ngắn gọn. | `5 – 15 phút` | Rõ đầu ra (1 câu), biết file nào sẽ chạm, biết tiêu chí xong. |
| **2. DESIGN** | Tạo branch `feat/<scope>-<slug>` từ `main`. Nếu đổi kiến trúc/thuật toán → viết nháp ngắn ở `02-algorithms-and-dsp-spec.md` hoặc `adr/`. | `10 – 30 phút` | Chốt interface (struct/trait/config) trước khi gõ code dài. |
| **3. BUILD** | Code đúng **Template comment section** (`07-code-templates-and-loc-guide.md`). Viết unit test đi kèm ngay trong module (`#[cfg(test)]`). Giữ mỗi lần thay đổi gọn (**≤ 300–500 LOC**). | `1 – 4 giờ` | Biên dịch sạch, không TODO bỏ ngỏ, có test cho đường chính & lỗi biên. |
| **4. VERIFY LOCAL** | Chạy **`just check-fast`** trước mỗi commit; chạy **`just verify-pr`** trước khi merge hoặc khi PR **> 300 LOC**. | `1 – 3 phút` | `fmt`, `clippy -D warnings`, `nextest`, `rumdl`, `typos`, `lychee`, `cargo doc`, `cargo deny`, `wasm check` đều xanh. |
| **5. CI GATE** | Đẩy branch lên remote (hoặc chạy mirror cục bộ nếu offline) để **CI tự động** chạy trong môi trường sạch (không dựa vào cache bẩn trên laptop). | `3 – 8 phút` | 100% job CI xanh (Native test + WASM check + Docs + Security). |
| **6. INTEGRATE & LOG** | **Squash Merge** vào `main`, xóa nhánh phụ. Cập nhật **`Document Changelog`** của mọi `.md` vừa chạm; nếu đổi DSP/hiệu năng thì ghi 1 dòng vào `logs/dsp-accuracy-log.md` / `benchmark-log.md`. | `5 phút` | `main` luôn xanh; tài liệu đồng bộ với code mới nhất. |
| **7. RELEASE / RETRO** | Khi gom đủ một mốc nhỏ (`v0.0.1` → `v0.0.2` hoặc `v0.0.1.1`): chạy **`just verify-release vX.Y.Z`** → `scripts/gen-changelog.sh` sinh `CHANGELOG.md` → xuất `.docx` (nếu đổi plan/mốc lớn) → gắn tag → ghi biên bản vào `logs/release-validation-log.md` → dành 10 phút rút kinh nghiệm cho vòng tiếp theo. | `15 – 30 phút` | Có tag Git, biên bản validation đầy đủ, và danh sách 1–3 việc cho vòng kế. |

---

## 3 Nhịp độ tuần hoàn thực tế cho 1 người (Cadence)

- **Vòng vi mô (Micro Loop — hàng ngày, 1–2 giờ):** `PLAN nhỏ → BUILD → just check-fast → commit`.
- **Vòng tính năng (Feature Loop — 2–5 ngày):** `Branch → BUILD → just verify-pr → CI Gate → Squash Merge → Cập nhật Doc Changelog`.
- **Vòng phát hành nhỏ (Release Loop — 1–3 tuần):** `just verify-release v0.0.x → Build PWA offline (test trên piano cơ thật!) → Log kết quả → Tag`.
- **Vòng rà soát Phase (Milestone Loop — 1–2 tháng):** Xuất snapshot `.docx`, cập nhật `00-master-plan.md`, rà soát Sổ rủi ro (`Risk Register`) và dọn dependency thừa (`cargo machete`).

> **Mẹo sống còn cho Solo Dev:** Nếu lỡ làm offline trên máy CachyOS không push GitHub được, **bước 4 (`just verify-pr`)** chính là **Local CI** thay thế tạm thời; hễ có mạng đẩy lên thì GitHub Actions xác nhận lại lần nữa!

---

## 4 Mẫu GitHub Actions CI/CD (`.github/workflows/ci.yml`)

Khi đẩy repo `Keylume/` lên GitHub, file workflow sau tự động thực thi **CI Gate** mỗi khi push/PR vào `main` và khi gắn tag `v*`:

```yaml
name: Keylume CI/CD

on:
  push:
    branches: [main]
    tags: ["v*"]
  pull_request:
    branches: [main]

env:
  CARGO_TERM_COLOR: always

jobs:
  verify-rust:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Install system audio libs
        run: sudo apt-get update && sudo apt-get install -y pkg-config libasound2-dev libudev-dev libssl-dev
      - uses: dtolnay/rust-toolchain@stable
        with:
          components: clippy, rustfmt
          targets: wasm32-unknown-unknown
      - uses: taiki-e/install-action@next
        with:
          tool: cargo-nextest,cargo-deny,cargo-audit,cargo-machete
      - run: cargo fmt --all -- --check
      - run: cargo clippy --workspace --all-targets -- -D warnings
      - run: cargo nextest run --workspace
      - run: cargo check --target wasm32-unknown-unknown --workspace
      - run: cargo deny check
      - run: cargo audit
      - run: RUSTDOCFLAGS="-D warnings" cargo doc --workspace --no-deps

  verify-docs:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: taiki-e/install-action@next
        with:
          tool: typos-cli,lychee,rumdl
      - run: rumdl check .
      - run: typos
      - run: lychee --offline "README.md" "docs/**/*.md"

  release-snapshot:
    if: startsWith(github.ref, 'refs/tags/v')
    needs: [verify-rust, verify-docs]
    runs-on: ubuntu-latest
    permissions:
      contents: write
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - name: Generate release notes (SHA-256 safe)
        run: ./scripts/gen-changelog.sh --tag "${GITHUB_REF_NAME}" --output RELEASE_NOTES.md
      - name: Create GitHub Release
        uses: softprops/action-gh-release@v2
        with:
          body_path: RELEASE_NOTES.md
```

*(Từ Phase 1 bổ sung thêm job build Web PWA & upload artifact; từ Phase 5 bổ sung job build Android APK).*

---

## 5 5 Nguyên tắc giữ chu trình nhẹ, không bị "hành chính hóa"

1. **Một lúc chỉ làm 1 branch tính năng** (WIP = 1).
2. **Không bao giờ tắt check (`--no-verify`)** để merge cho nhanh — nếu lỗi, sửa luôn ở bước 4.
3. **Mọi sửa đổi > 300 LOC đều phải dừng lại chạy `just verify-pr`**, kể cả chưa làm xong toàn bộ feature.
4. **Cập nhật `Document Changelog` ngay trong cùng commit sửa doc** (mất 15 giây, không dồn đến cuối tháng).
5. **Test thật trên cây piano cơ ở cuối mỗi vòng Release Loop** — không tin 100% vào synthetic sine wave!

---

## Document Changelog

| Version | Ngày | Loại | Tóm tắt thay đổi |
| :--- | :--- | :--- | :--- |
| `v0.0.1` | `2026-12-26` | `Initial` | Thiết lập chu trình làm việc tuần hoàn 7 bước (Solo CI/CD / PDCA Loop), nhịp độ theo ngày/tuần/tháng, mẫu GitHub Actions `.github/workflows/ci.yml` và 5 nguyên tắc giữ quy trình gọn nhẹ cho 1 người. |
| `v0.0.1.1` | `2026-12-26` | `TINY` | Đồng bộ tiêu đề mục theo chuẩn ISO 2145 (`KEYLUME-DOC-STD-010`): bỏ dấu chấm sau số mục cuối. |
| `v0.0.1.2` | `2026-12-27` | `TINY` | Chuyển sang repo Git **SHA-256** và thay `git-cliff` bằng `scripts/gen-changelog.sh` trong Step 7 & mẫu GitHub Actions (git-cliff 2.14.x không hỗ trợ SHA-256). |
