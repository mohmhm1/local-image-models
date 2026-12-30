#!/bin/bash
# Double-click to make pictures or change photos. Everything happens on this Mac.
cd "$(dirname "$0")"
[ -x .venv/bin/python ] || { echo "Run setup.sh first."; exit 1; }
exec .venv/bin/python local_images.py ask
