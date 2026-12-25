#!/bin/bash
# Test script to debug GUI launch issues

echo "=== ACE-FM1 GUI Launch Debug ==="
echo "Current directory: $(pwd)"
echo "Python version: $(python3 --version)"
echo "Python executable: $(which python3)"

echo ""
echo "Testing imports..."
python3 -c "
import sys
import os
sys.path.insert(0, os.getcwd())

print('1. Testing basic imports...')
try:
    import dearpygui.dearpygui as dpg
    print('   ✓ dearpygui imported')
except ImportError as e:
    print('   ✗ dearpygui failed:', e)

try:
    import requests
    print('   ✓ requests imported') 
except ImportError as e:
    print('   ✗ requests failed:', e)

try:
    from gui_dpg.utils.ace_music_client import AceMusicClient
    print('   ✓ ace_music_client imported')
except ImportError as e:
    print('   ✗ ace_music_client failed:', e)

try:
    from gui_dpg.screens.main_window import run
    print('   ✓ main_window imported')
except ImportError as e:
    print('   ✗ main_window failed:', e)
"

echo ""
echo "If all imports succeeded, the GUI should work."
echo "Try running: python3 run_gui_dpg.py"