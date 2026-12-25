"""Entry point for ACE-FM1 Dear PyGui UI."""
import sys
import os

# Add project root to path so gui_dpg can be imported
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui_dpg.screens.main_window import run

if __name__ == "__main__":
    run()