#!/usr/bin/env bash
# === 1. META ================================================================
# Keylume — Soft LOC Budget Scanner & Comment-Section Check
# Thresholds match docs/dev/07-code-templates-and-loc-guide.md
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

python3 - "$ROOT_DIR" <<'PY'
import pathlib, sys

root = pathlib.Path(sys.argv[1])
warnings = 0

def count_lines(path: pathlib.Path) -> int:
    return sum(1 for _ in path.open("r", encoding="utf-8", errors="replace"))

def limit_for(rel: str) -> int:
    if rel.endswith(".md"):
        return 700
    if "/tests/" in rel:
        return 500
    if "/components/" in rel:
        return 300
    if "keylume-dsp" in rel:
        return 500
    if "keylume-score" in rel or "keylume-theory" in rel:
        return 450
    if rel.endswith(".rs"):
        return 400
    return 250

candidates = []
for base in ("crates", "apps", "docs", "scripts"):
    d = root / base
    if not d.exists():
        continue
    for p in sorted(d.rglob("*")):
        if not p.is_file():
            continue
        if p.suffix in (".rs", ".md", ".sh", ".fish", ".toml"):
            rel = str(p.relative_to(root))
            if "/target/" in rel or "/ARCHIVES/" in rel:
                continue
            candidates.append((p, rel))

print("=== Keylume LOC Budget Report ===")
for p, rel in candidates:
    loc = count_lines(p)
    lim = limit_for(rel)
    flag = "WARN (split?)" if loc > lim else "OK"
    if loc > lim:
        warnings += 1
    print(f"  [{flag:13}] {loc:4d} / {lim:4d} LOC  {rel}")

    if p.suffix == ".rs":
        txt = p.read_text(encoding="utf-8", errors="replace")
        if "// === 1." not in txt:
            print(f"    [WARN] Missing template section header '// === 1.' in {rel}")
            warnings += 1

print(f"=== Total files scanned: {len(candidates)} | Soft warnings: {warnings} ===")
PY
