#!/bin/bash
# Checks this Mac, then installs the tools into .venv in this folder. Downloads no models. Safe to run again.
set -euo pipefail
cd "$(dirname "$0")"
[ "$(uname -s)" = Darwin ] && [ "$(uname -m)" = arm64 ] || { echo "This needs a Mac with an Apple chip (M1 or later)."; exit 1; }
gb=$(( $(sysctl -n hw.memsize) / 1073741824 ))
[ "$gb" -ge 16 ] || { echo "This Mac has $gb GB of memory. These models were only tested with 16 GB."; exit 1; }
[ "$(sw_vers -productVersion | cut -d. -f1)" -ge 15 ] || { echo "This needs macOS 15 or later."; exit 1; }
command -v uv >/dev/null || { echo "uv is missing. Install it with: brew install uv   (or see https://docs.astral.sh/uv/)"; exit 1; }
[ -x .venv/bin/python ] || uv venv --quiet --python 3.12 .venv
uv pip install --quiet --python .venv/bin/python -r requirements.txt
.venv/bin/python -c 'import mflux' || { echo "A package did not install correctly. Run ./setup.sh again."; exit 1; }
.venv/bin/python -c 'import sys, mlx.core as mx; sys.exit(not mx.metal.is_available())' || { echo "The graphics chip is not available to MLX."; exit 1; }
echo "Ready. Memory: $gb GB. Next, download a model:"
echo "  .venv/bin/python local_images.py download z-image"
