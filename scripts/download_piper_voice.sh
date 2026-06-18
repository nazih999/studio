#!/usr/bin/env bash
set -euo pipefail

VOICE_DIR="models/piper"
BASE_URL="https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_GB/northern_english_male/medium"
VOICE="en_GB-northern_english_male-medium.onnx"

mkdir -p "$VOICE_DIR"
curl -L "${BASE_URL}/${VOICE}" -o "${VOICE_DIR}/${VOICE}"
curl -L "${BASE_URL}/${VOICE}.json" -o "${VOICE_DIR}/${VOICE}.json"

echo "Voice downloaded to ${VOICE_DIR}/${VOICE}"
