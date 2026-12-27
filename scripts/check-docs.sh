#!/usr/bin/env bash
# === 1. META & OPTIONS ======================================================
# Keylume — Documentation Governance, Lint, Spell, Link & DOCX Check Script
# Usage:
#   ./scripts/check-docs.sh           # Warns if optional tools are missing
#   ./scripts/check-docs.sh --strict  # Fails if required lint tools are missing
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

STRICT=0
for arg in "$@"; do
  case "$arg" in
    --strict) STRICT=1 ;;
    *) echo "Unknown option: $arg" >&2; exit 1 ;;
  esac
done

PASS=0
WARN=0
FAIL=0

ok()   { echo "[PASS] $*"; PASS=$((PASS + 1)); }
warn() { echo "[WARN] $*"; WARN=$((WARN + 1)); }
fail() { echo "[FAIL] $*"; FAIL=$((FAIL + 1)); }

run_optional() {
  local tool="$1"
  shift
  if command -v "$tool" >/dev/null 2>&1; then
    if "$@"; then
      ok "$tool check"
    else
      fail "$tool check failed"
    fi
  else
    if [[ "$STRICT" -eq 1 ]]; then
      fail "$tool is MISSING (--strict enabled)"
    else
      warn "$tool not installed yet — skipped"
    fi
  fi
}

# === 2. DOC GOVERNANCE CHECK (HEADER + VERSION + CHANGELOG) =================
echo "=== [1/5] Checking Markdown governance (ID, Version, Document Changelog) ==="
if python3 - "$ROOT_DIR" <<'PY'
import pathlib, re, sys
root = pathlib.Path(sys.argv[1])
docs_dir = root / "docs"
md_files = sorted(docs_dir.rglob("*.md")) if docs_dir.exists() else []
if not md_files:
    print("No markdown files found under docs/")
    sys.exit(0)
errors = 0
for md in md_files:
    text = md.read_text(encoding="utf-8")
    missing = []
    if "Mã tài liệu" not in text:
        missing.append("Mã tài liệu")
    if "Phiên bản tài liệu" not in text:
        missing.append("Phiên bản tài liệu")
    if "Document Changelog" not in text:
        missing.append("Document Changelog")
    if missing:
        print(f"  MISSING in {md.relative_to(root)}: {', '.join(missing)}")
        errors += 1
    else:
        print(f"  OK: {md.relative_to(root)}")
sys.exit(1 if errors else 0)
PY
then
  ok "Markdown governance headers & changelogs"
else
  fail "One or more Markdown docs missing required header/changelog"
fi

# === 3. ARCHIVES & NO-TIMESTAMP FILENAME CHECK ==============================
echo "=== [2/5] Checking DOCX/XLSX naming (no timestamps) & ARCHIVES layout ==="
if python3 - "$ROOT_DIR" <<'PY'
import pathlib, re, sys
root = pathlib.Path(sys.argv[1])
ts_re = re.compile(r"\d{4}-\d{2}-\d{2}")
bad = 0
for sub in ("dist/docs", "ARCHIVES/docs"):
    d = root / sub
    if not d.exists():
        continue
    docx_files = sorted(p for p in d.glob("*.docx"))
    if sub == "dist/docs" and len(docx_files) > 1:
        print(f"  WARN/FAIL: dist/docs has {len(docx_files)} docx files (expected <= 1 current snapshot)")
        bad += 1
    for p in sorted(list(d.glob("*.docx")) + list(d.glob("*.xlsx"))):
        if ts_re.search(p.name):
            print(f"  FAIL: Timestamp found in filename: {p.relative_to(root)}")
            bad += 1
        else:
            print(f"  OK: {p.relative_to(root)}")
sys.exit(1 if bad else 0)
PY
then
  ok "DOCX/XLSX naming & ARCHIVES layout"
else
  fail "DOCX/XLSX naming or ARCHIVES layout violation"
fi

# === 4. DOCX ZIP/XML INTEGRITY CHECK ========================================
echo "=== [3/5] Validating active DOCX integrity (if present) ==="
DOCX_FILES=(dist/docs/*.docx)
if [[ -e "${DOCX_FILES[0]}" ]]; then
  if python3 - "${DOCX_FILES[@]}" <<'PY'
import pathlib, sys, zipfile
from lxml import etree
for path in sys.argv[1:]:
    with zipfile.ZipFile(path, "r") as zf:
        assert zf.testzip() is None, f"Corrupt zip: {path}"
        names = set(zf.namelist())
        for n in names:
            if n.endswith(".xml") or n.endswith(".rels"):
                etree.fromstring(zf.read(n))
        W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        doc_tree = etree.fromstring(zf.read("word/document.xml"))
        doc_xml = zf.read("word/document.xml").decode("utf-8")
        assert "flowchart LR" not in doc_xml, f"Raw Mermaid leaked in {path}"

        # KEYLUME-DOC-STD-010: pre-populated clickable TOC + minimal header/footer
        bms = {b.get(W + "name") for b in doc_tree.findall(".//" + W + "bookmarkStart")
               if (b.get(W + "name") or "").startswith("_TocKeylume_")}
        toc_links = [h for h in doc_tree.findall(".//" + W + "hyperlink")
                     if (h.get(W + "anchor") or "").startswith("_TocKeylume_")]
        assert len(toc_links) > 0 and len(bms) > 0, f"No clickable TOC entries in {path}"
        assert all(h.get(W + "anchor") in bms for h in toc_links), f"Broken TOC anchor in {path}"
        assert len(doc_tree.findall(".//" + W + "tab[@" + W + 'leader="dot"]')) == len(toc_links), \
            f"Missing dot leaders in TOC of {path}"
        pref = sum(1 for x in doc_tree.findall(".//" + W + "instrText") if "PAGEREF" in (x.text or ""))
        assert pref == len(toc_links), f"Missing PAGEREF fields in TOC of {path}"

        ver = pathlib.Path(path).stem.split("-v")[-1]
        text_of = lambda root: "".join(t.text or "" for t in root.findall(".//" + W + "t"))
        hdr_names = [n for n in names if n.startswith("word/header")]
        ftr_names = [n for n in names if n.startswith("word/footer")]
        assert hdr_names and ftr_names, f"Missing header/footer part in {path}"
        hdr_txt = "".join(text_of(etree.fromstring(zf.read(n))) for n in hdr_names)
        ftr_txt = "".join(text_of(etree.fromstring(zf.read(n))) for n in ftr_names)
        assert "(100% Rust)" not in hdr_txt and "(100% Rust)" not in ftr_txt, \
            f"Redundant tagline in header/footer of {path}"
        assert ver in hdr_txt, f"Header version mismatch in {path}"
        assert "KEYLUME-DOC-PLAN-001" in ftr_txt, f"Doc ID missing in footer of {path}"
        settings = etree.fromstring(zf.read("word/settings.xml"))
        uf = settings.find(W + "updateFields")
        assert uf is not None and uf.get(W + "val") == "true", f"updateFields not enabled in {path}"
        print(f"  OK: {path} ({len(names)} entries, {len(toc_links)} clickable TOC links, minimal H/F {ver})")
PY
  then
    ok "Active DOCX ZIP/XML integrity"
  else
    fail "Active DOCX integrity check failed"
  fi
else
  warn "No active .docx in dist/docs/"
fi

# === 5. EXTERNAL DOC LINT / SPELL / LINK CHECKS =============================
echo "=== [4/5] Running Markdown lint, spell & link checks ==="
run_optional rumdl rumdl check .
run_optional typos typos
if [[ -d docs ]]; then
  run_optional lychee lychee --offline --no-progress "docs/**/*.md"
fi

# === 6. RUSTDOC CHECK (WHEN CARGO WORKSPACE EXISTS) =========================
echo "=== [5/5] Checking Rust API docs ==="
if [[ -f Cargo.toml ]]; then
  if RUSTDOCFLAGS="-D warnings" cargo doc --workspace --no-deps; then
    ok "cargo doc --workspace --no-deps"
  else
    fail "cargo doc failed"
  fi
else
  warn "Cargo.toml not initialized yet — skipping cargo doc (expected before Phase 0)"
fi

echo "=== SUMMARY: PASS=$PASS WARN=$WARN FAIL=$FAIL ==="
[[ "$FAIL" -eq 0 ]]
