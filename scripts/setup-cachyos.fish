#!/usr/bin/env fish
# === 1. META ================================================================
# Keylume — CachyOS / Arch Linux (fish shell) Setup Script
# Usage:
#   ./scripts/setup-cachyos.fish                 # Core + Docs + Self-Verify tools
#   ./scripts/setup-cachyos.fish --with-web      # + wasm32 target, wasm-pack, trunk, dx
#   ./scripts/setup-cachyos.fish --with-android  # + Android Rust targets & cargo-ndk
#   ./scripts/setup-cachyos.fish --dry-run       # Print commands without installing

set DRY_RUN 0
set WITH_WEB 0
set WITH_ANDROID 0

for arg in $argv
    switch $arg
        case --dry-run
            set DRY_RUN 1
        case --with-web
            set WITH_WEB 1
        case --with-android
            set WITH_ANDROID 1
        case -h --help
            sed -n '2,8p' (status filename)
            exit 0
        case '*'
            echo "Unknown option: $arg" >&2
            exit 1
    end
end

function run_cmd
    if test $DRY_RUN -eq 1
        echo "[dry-run] $argv"
    else
        echo ">>> $argv"
        $argv
        or exit $status
    end
end

# === 2. PACMAN PACKAGES =====================================================
echo "=== [1/4] Installing Arch/CachyOS packages ==="
run_cmd sudo pacman -S --needed \
    git git-lfs rustup pkg-config clang lld cmake \
    alsa-lib systemd-libs openssl \
    pandoc librsvg python python-lxml python-pillow \
    just lychee typos cargo-binstall \
    cargo-nextest cargo-deny cargo-audit cargo-llvm-cov wasm-pack

# === 3. RUST COMPONENTS & EXTRA CARGO TOOLS =================================
echo "=== [2/4] Ensuring Rust components & cargo-binstall tools ==="
run_cmd rustup component add clippy rustfmt llvm-tools-preview rust-analyzer rust-src
run_cmd cargo binstall -y cargo-machete trunk rumdl

# === 4. OPTIONAL WEB & ANDROID ==============================================
if test $WITH_WEB -eq 1
    echo "=== [3/4] Installing Web / WASM target & Dioxus CLI ==="
    run_cmd rustup target add wasm32-unknown-unknown
    if test $DRY_RUN -eq 1
        echo "[dry-run] curl -sSL https://dioxus.dev/install.sh | bash"
    else
        curl -sSL https://dioxus.dev/install.sh | bash
        or exit $status
    end
else
    echo "=== [3/4] Skipping Web/WASM extras (pass --with-web to install) ==="
end

if test $WITH_ANDROID -eq 1
    echo "=== [4/4] Installing Android targets & cargo-ndk ==="
    run_cmd rustup target add \
        aarch64-linux-android armv7-linux-androideabi \
        x86_64-linux-android i686-linux-android
    run_cmd cargo binstall -y cargo-ndk
    echo "NOTE: Set ANDROID_HOME / NDK_HOME via 'set -Ux' in fish after installing Android Studio."
else
    echo "=== [4/4] Skipping Android targets (pass --with-android to install) ==="
end

echo "=== DONE: CachyOS (fish) setup complete! Run ./scripts/check-docs.sh to verify. ==="
