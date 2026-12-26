#!/usr/bin/env bash
# === 1. META & OPTIONS ======================================================
# Keylume — SHA-256-safe CHANGELOG generator from Conventional Commits.
# Replaces git-cliff 2.14.x (libgit2 does not support SHA-256 object format).
# Usage:
#   ./scripts/gen-changelog.sh                          # stdout, all commits
#   ./scripts/gen-changelog.sh --tag v0.0.5             # stdout, commits up to tag
#   ./scripts/gen-changelog.sh --tag v0.0.5 --output CHANGELOG.md
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

TAG=""
OUT_FILE=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --tag)    TAG="${2:-}"; shift 2 ;;
    --output) OUT_FILE="${2:-}"; shift 2 ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

# === 2. RANGE & METADATA =====================================================
if [[ -n "$TAG" ]]; then
  git rev-parse --verify "refs/tags/$TAG" >/dev/null 2>&1 || {
    echo "Tag not found: $TAG" >&2; exit 1;
  }
  RANGE="$TAG"
  DATE="$(git log -1 --format=%ad --date=short "$TAG")"
  VERSION="${TAG#v}"
else
  RANGE="HEAD"
  DATE="$(date -u +%Y-%m-%d)"
  VERSION="Unreleased"
fi

# === 3. EMIT CHANGELOG ======================================================
emit() {
  cat <<'HEADER'
# Keylume — Changelog

All notable changes to this project are generated from Conventional Commits via `scripts/gen-changelog.sh` (SHA-256 safe).

HEADER

  if [[ "$VERSION" == "Unreleased" ]]; then
    echo "## [Unreleased]"
  else
    echo "## [$VERSION] - $DATE"
  fi

  git log --format='%s%x1f%ad' --date=short "$RANGE" | awk -F '\x1f' '
    BEGIN {
      n = split("feat:Features|fix:Bug Fixes|perf:Performance|refactor:Refactoring|docs:Documentation|test:Testing|ci:CI / Build|chore:Chores", defs, "|")
      for (i = 1; i <= n; i++) {
        split(defs[i], kv, ":")
        order[++m] = kv[1]
        label[kv[1]] = kv[2]
      }
    }
    {
      subj = $1
      if (match(subj, /^(feat|fix|perf|refactor|docs|test|ci|chore)(\([^)]+\))?!?: /)) {
        prefix_len = RLENGTH
        match(subj, /^[a-z]+/)
        type = substr(subj, 1, RLENGTH)
        if (type == "chore" && subj ~ /^chore\(release\):/) next
        msg = substr(subj, prefix_len + 1)
        msg = toupper(substr(msg, 1, 1)) substr(msg, 2)
        scope = ""
        if (match(subj, /\([^)]+\)/)) scope = substr(subj, RSTART + 1, RLENGTH - 2)
        entry[type] = (seen[type] ? entry[type] "\n" : "") "- " (scope != "" ? "**" scope ":** " : "") msg
        seen[type] = 1
      }
    }
    END {
      for (i = 1; i <= m; i++) {
        t = order[i]
        if (seen[t]) {
          printf "\n### %s\n\n", label[t]
          print entry[t]
        }
      }
    }
  '
}

if [[ -n "$OUT_FILE" ]]; then
  emit > "$OUT_FILE"
else
  emit
fi
