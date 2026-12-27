# === 1. META & DEFAULT ======================================================
# Keylume Task Runner — run `just` to list all commands.
default:
    @just --list

# === 2. FAST LOCAL CHECKS (TIER 1) ==========================================
check-fast:
    ./scripts/verify-gate.sh fast

# === 3. DOCS, LOC & PR GATE (TIER 2) ========================================
check-docs:
    ./scripts/check-docs.sh

check-loc:
    ./scripts/check-loc.sh

verify-pr:
    ./scripts/verify-gate.sh pr

verify-pr-strict:
    ./scripts/verify-gate.sh pr --strict

# === 4. BENCHMARKS & COVERAGE ===============================================
coverage:
    cargo llvm-cov nextest --workspace --html

bench-dsp:
    cargo bench -p keylume-dsp

# === 5. RELEASE & EXPORT (TIER 3) ===========================================
export-plan version:
    mkdir -p dist/docs ARCHIVES/docs
    @if ls dist/docs/keylume-master-plan-*.docx >/dev/null 2>&1; then mv dist/docs/keylume-master-plan-*.docx ARCHIVES/docs/; fi
    python3 scripts/build_docx.py {{version}}

export-excel:
    python3 scripts/build_excel_docs.py

verify-release version:
    ./scripts/verify-gate.sh release "{{version}}"

# === 6. CHANGELOG (SHA-256 SAFE) =============================================
changelog:
    ./scripts/gen-changelog.sh
