#!/usr/bin/env python3
"""Test ace-fm1 functionality."""

import subprocess
import sys
from pathlib import Path

def run_cmd(cmd, description):
    """Run a command and report success/failure."""
    print(f"\n{'='*60}")
    print(f"TEST: {description}")
    print(f"CMD: {cmd}")
    print('='*60)
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"✓ PASS")
        if result.stdout:
            print(result.stdout[:500])
    else:
        print(f"✗ FAIL (exit code {result.returncode})")
        if result.stderr:
            print(result.stderr[:500])
    
    return result.returncode == 0

def main():
    print("ace-fm1 Functionality Test Suite")
    print("="*60)
    
    tests = [
        ("python3 ace_fm1.py --help", "Help command"),
        ("python3 ace_fm1.py convert test_rome.abc --firmware stock", "Convert ABC to MIDI (stock)"),
        ("python3 ace_fm1.py play test_rome.mid --analyze", "Analyze MIDI file"),
        ("python3 ace_fm1.py convert test_rome.abc --firmware felucca -o test_felucca.mid", "Convert for Felucca"),
    ]
    
    passed = 0
    failed = 0
    
    for cmd, desc in tests:
        if run_cmd(cmd, desc):
            passed += 1
        else:
            failed += 1
    
    print("\n" + "="*60)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("="*60)
    
    return 0 if failed == 0 else 1

if __name__ == '__main__':
    sys.exit(main())