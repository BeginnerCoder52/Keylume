#!/usr/bin/env bash
# === 1. META & OPTIONS ======================================================
# Keylume — Unified 3-Tier Self-Verify & Validate Gate Runner
# Usage:
#   ./scripts/verify-gate.sh fast                    # Tier 1: Pre-commit
#   ./scripts/verify-gate.sh pr [--strict]           # Tier 2: PR / >300 LOC
#   ./scripts/verify-gate.sh release <vX.Y.Z>        # Tier 3: Release Gate
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

MODE="${1:-fast}"
shift || true
VERSION=""
STRICT=0

for arg in "$@"; do
  case "$arg" in
    --strict) STRICT=1 ;;
    v*)       VERSION="$arg" ;;
    *)        echo "Unknown argument: $arg" >&2; exit 1 ;;
  esac
done

# Release gate is always strict (every required tool must be installed & pass)
if [[ "$MODE" == "release" ]]; then
  STRICT=1
fi

REPORT_DIR="target/validation"
mkdir -p "$REPORT_DIR"
STAMP="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
LOG_FILE="$REPORT_DIR/gate-${MODE}.log"
exec > >(tee "$LOG_FILE") 2>&1

PASS=0; WARN=0; FAIL=0
ok()   { echo "[PASS] $*"; PASS=$((PASS + 1)); }
warn() { echo "[WARN] $*"; WARN=$((WARN + 1)); }
fail() { echo "[FAIL] $*"; FAIL=$((FAIL + 1)); }

run_step() {
  local label="$1"; shift
  echo ">>> [$label] $*"
  if "$@"; then
    ok "$label"
  else
    fail "$label"
  fi
}

run_opt_tool() {
  local tool="$1"; local label="$2"; shift 2
  if command -v "$tool" >/dev/null 2>&1; then
    run_step "$label" "$@"
  elif [[ "$STRICT" -eq 1 ]]; then
    fail "$label ($tool missing in --strict mode)"
  else
    warn "$label ($tool not installed yet — skipped)"
  fi
}

echo "================================================================"
echo "KEYLUME SELF-VERIFY GATE: mode=${MODE} strict=${STRICT} ${VERSION}"
echo "UTC: ${STAMP}"
echo "================================================================"

# === 2. TIER 1 — FAST GATE (CODE QUALITY & UNIT TESTS) ======================
echo "--- TIER 1: Fast Gate ---"
if [[ -f Cargo.toml ]]; then
  run_step "cargo fmt --check" cargo fmt --all -- --check
  run_step "cargo clippy" cargo clippy --workspace --all-targets -- -D warnings
  if command -v cargo-nextest >/dev/null 2>&1; then
    run_step "cargo nextest" cargo nextest run --workspace
  else
    warn "cargo-nextest missing — falling back to cargo test"
    run_step "cargo test" cargo test --workspace
  fi
else
  warn "Cargo.toml not found yet (pre-Phase 0 docs-only stage)"
fi

# === 3. TIER 2 — PR / LARGE LOC GATE ========================================
if [[ "$MODE" == "pr" || "$MODE" == "release" ]]; then
  echo "--- TIER 2: PR / Large LOC Gate ---"
  DOC_ARGS=()
  [[ "$STRICT" -eq 1 ]] && DOC_ARGS+=(--strict)
  run_step "check-docs.sh" ./scripts/check-docs.sh "${DOC_ARGS[@]}"
  run_step "check-loc.sh" ./scripts/check-loc.sh

  if [[ -f Cargo.toml ]]; then
    run_opt_tool cargo-machete "cargo machete" cargo machete
    run_opt_tool cargo-deny "cargo deny check" cargo deny check
    if rustup target list --installed | grep -q '^wasm32-unknown-unknown$'; then
      run_step "wasm32 compile check" cargo check --target wasm32-unknown-unknown --workspace
    elif [[ "$STRICT" -eq 1 ]]; then
      fail "wasm32-unknown-unknown target missing"
    else
      warn "wasm32-unknown-unknown target not installed yet"
    fi
  fi
fi

# === 4. TIER 3 — RELEASE GATE ===============================================
if [[ "$MODE" == "release" ]]; then
  echo "--- TIER 3: Release Gate ---"
  if [[ -z "$VERSION" ]]; then
    fail "Release mode requires a version tag (e.g. ./scripts/verify-gate.sh release v0.0.5)"
  fi
  if [[ -f Cargo.toml ]]; then
    run_opt_tool cargo-audit "cargo audit" cargo audit
    run_opt_tool cargo-llvm-cov "cargo llvm-cov summary" cargo llvm-cov nextest --workspace --summary-only
  fi
  if [[ -n "$VERSION" ]]; then
    run_step "gen-changelog.sh preview" bash -c "./scripts/gen-changelog.sh --tag '$VERSION' | head -n 20"
  else
    warn "Version missing — skipping changelog preview"
  fi
  echo "NOTE: Record this report into docs/dev/logs/release-validation-log.md before tagging ${VERSION:-<version>}."
fi

# === 5. FINAL SUMMARY =======================================================
echo "================================================================"
echo "GATE SUMMARY [${MODE}]: PASS=${PASS} WARN=${WARN} FAIL=${FAIL}"
echo "Log saved to: ${LOG_FILE}"
echo "================================================================"
[[ "$FAIL" -eq 0 ]]
