#!/bin/bash
# Launch ace-fm1 GUI

cd "$(dirname "$0")"
source .venv/bin/activate

# Set display if not set
export DISPLAY="${DISPLAY:-:0}"

# Run the GUI
exec python3 ace_fm1_gui.py "$@"