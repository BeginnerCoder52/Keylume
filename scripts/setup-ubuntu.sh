#!/usr/bin/env bash
# === 1. META & STRICT MODE ==================================================
# Keylume — Ubuntu/Debian Development Environment Setup Script
# Usage:
#   ./scripts/setup-ubuntu.sh                 # Core + Docs + Self-Verify tools
#   ./scripts/setup-ubuntu.sh --with-web      # + wasm32 target, wasm-pack, trunk, dx
#   ./scripts/setup-ubuntu.sh --with-android  # + Android Rust targets & cargo-ndk
#   ./scripts/setup-ubuntu.sh --dry-run       # Print commands without installing
set -euo pipefail

DRY_RUN=0
WITH_WEB=0
WITH_ANDROID=0

for arg in "$@"; do
  case "$arg" in
    --dry-run)      DRY_RUN=1 ;;
    --with-web)     WITH_WEB=1 ;;
    --with-android) WITH_ANDROID=1 ;;
    -h|--help)
      sed -n '2,8p' "$0"
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      exit 1
      ;;
  esac
done

run() {
  if [[ "$DRY_RUN" -eq 1 ]]; then
    printf '[dry-run] %s\n' "$*"
  else
    echo ">>> $*"
    "$@"
  fi
}

# === 2. SYSTEM DEPENDENCIES (APT) ===========================================
echo "=== [1/5] Installing Ubuntu system dependencies ==="
run sudo apt-get update
run sudo apt-get install -y \
  build-essential curl git git-lfs pkg-config cmake clang lld \
  libasound2-dev libudev-dev libssl-dev \
  pandoc librsvg2-bin python3 python3-lxml python3-pil

# === 3. RUST TOOLCHAIN ======================================================
echo "=== [2/5] Checking Rust toolchain ==="
if ! command -v rustup >/dev/null 2>&1; then
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y"
  else
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
    # shellcheck disable=SC1091
    source "$HOME/.cargo/env"
  fi
fi

run rustup component add clippy rustfmt llvm-tools-preview rust-analyzer rust-src

# === 4. DOC CHECK, TASK RUNNER & SELF-VERIFY TOOLS ==========================
echo "=== [3/5] Installing cargo-binstall and Rust quality/doc tools ==="
if ! command -v cargo-binstall >/dev/null 2>&1; then
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] curl -L --proto '=https' --tlsv1.2 -sSf https://raw.githubusercontent.com/cargo-bins/cargo-binstall/main/install-from-binstall-release.sh | bash"
  else
    curl -L --proto '=https' --tlsv1.2 -sSf \
      https://raw.githubusercontent.com/cargo-bins/cargo-binstall/main/install-from-binstall-release.sh | bash
  fi
fi

run cargo binstall -y \
  just cargo-watch cargo-nextest cargo-llvm-cov cargo-deny cargo-audit \
  cargo-machete lychee typos-cli rumdl

# === 5. OPTIONAL WEB (WASM) & ANDROID TOOLCHAINS ============================
if [[ "$WITH_WEB" -eq 1 ]]; then
  echo "=== [4/5] Installing Web / WASM tools ==="
  run rustup target add wasm32-unknown-unknown
  run cargo binstall -y wasm-pack trunk
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] curl -sSL https://dioxus.dev/install.sh | bash"
  else
    curl -sSL https://dioxus.dev/install.sh | bash
  fi
else
  echo "=== [4/5] Skipping Web/WASM tools (pass --with-web to install) ==="
fi

if [[ "$WITH_ANDROID" -eq 1 ]]; then
  echo "=== [5/5] Installing Android Rust targets & cargo-ndk ==="
  run rustup target add \
    aarch64-linux-android armv7-linux-androideabi \
    x86_64-linux-android i686-linux-android
  run cargo binstall -y cargo-ndk
  echo "NOTE: Install Android Studio + SDK API 34/35 + NDK (Side by side), then export ANDROID_HOME and NDK_HOME."
else
  echo "=== [5/5] Skipping Android targets (pass --with-android to install) ==="
fi

echo "=== DONE: Ubuntu setup complete! Run ./scripts/check-docs.sh to verify. ==="
