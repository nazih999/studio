#!/usr/bin/env bash
set -euo pipefail

VERSION="${PIPER_VERSION:-2023.11.14-2}"
ARCHIVE="piper_linux_x86_64.tar.gz"
URL="https://github.com/rhasspy/piper/releases/download/${VERSION}/${ARCHIVE}"

mkdir -p tools
curl -L "$URL" -o "/tmp/${ARCHIVE}"
tar -xzf "/tmp/${ARCHIVE}" -C tools
chmod +x tools/piper/piper

echo "Piper installed at tools/piper/piper"
