#!/usr/bin/env bash
# Clone the U-Boot source used by this handbook into ./u-boot (git-ignored).
# Usage: scripts/setup-uboot.sh [version]   (default: the version pinned in UBOOT_VERSION)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="${1:-$(tr -d '[:space:]' < "$ROOT/UBOOT_VERSION")}"
UPSTREAM="https://git.u-boot-project.org/u-boot/u-boot.git"   # official repo, not a mirror
DEST="$ROOT/u-boot"

if [ ! -d "$DEST/.git" ]; then
    git clone "$UPSTREAM" "$DEST"
else
    git -C "$DEST" fetch --tags origin
fi

git -C "$DEST" -c advice.detachedHead=false checkout "$VERSION"
echo "u-boot is at $(git -C "$DEST" describe --tags) ($(git -C "$DEST" rev-parse --short HEAD))"
