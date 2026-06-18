#!/usr/bin/env bash
set -euo pipefail

python3 -m studio.cli run \
  "Did James Webb Really Find Signs of Life? The K2-18 b Debate Explained" \
  --research-file examples/k2_18b_research_notes.md \
  --target-minutes 10.5 \
  "$@"
