#!/bin/sh
# De uitgave op Linux: bash tools/uitgave.sh [--proef] [--takken]. De uitleg staat in uitgave.py.
cd "$(dirname "$0")/.." && exec python3 tools/uitgave.py "$@"
