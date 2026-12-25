#!/bin/bash
# Launch ace-fm1 GUI (Dear PyGui)

cd "$(dirname "$0")"
source .venv/bin/activate

# Set display if not set
export DISPLAY="${DISPLAY:-:0}"

# Run the Dear PyGui UI
exec python3 run_gui_dpg.py "$@"
