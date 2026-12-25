#!/usr/bin/env python3
"""Test if downloaded files can be played as MIDI on FM-1."""

import mido
from pathlib import Path

def test_midi_playback():
    """Test if we can play MIDI files on the FM-1."""
    
    print("=== Testing MIDI Playback Capability ===\n")
    
    # Check available MIDI output ports
    print("Available MIDI output ports:")
    outputs = mido.get_output_names()
    for i, port in enumerate(outputs):
        print(f"  {i}: {port}")
    
    if not outputs:
        print("❌ No MIDI output ports found. Cannot play MIDI files.")
        return False
    
    # Look for FM-1 related ports
    fm1_ports = [port for port in outputs if 'felucca' in port.lower() or 'fm1' in port.lower()]
    if fm1_ports:
        print(f"\n✅ Found FM-1 related ports: {fm1_ports}")
    else:
        print(f"\n⚠ No obvious FM-1 ports found. Using first available: {outputs[0]}")
    
    # Check downloaded files
    downloads_dir = Path.home() / 'Downloads' / 'ace-fm1'
    if not downloads_dir.exists():
        print(f"\n❌ Downloads directory doesn't exist: {downloads_dir}")
        return False
    
    flac_files = list(downloads_dir.glob('*.flac'))
    print(f"\nFound {len(flac_files)} FLAC files in downloads:")
    for f in flac_files:
        size_mb = f.stat().st_size / (1024 * 1024)
        print(f"  - {f.name} ({size_mb:.1f} MB)")
    
    if not flac_files:
        print("❌ No FLAC files found to test.")
        return False
    
    # Test the first file as MIDI
    test_file = flac_files[0]
    print(f"\nTesting MIDI analysis of: {test_file.name}")
    
    try:
        midi = mido.MidiFile(test_file)
        print("✅ File is valid MIDI!")
        print(f"  Tracks: {len(midi.tracks)}")
        print(f"  Ticks/quarter: {midi.ticks_per_beat}")
        
        # Count note events
        note_count = 0
        for track in midi.tracks:
            for msg in track:
                if msg.type in ['note_on', 'note_off']:
                    note_count += 1
        
        print(f"  Note events: {note_count}")
        
        if note_count > 0:
            print("\n✅ This file contains MIDI data and could potentially be played!")
            return True
        else:
            print("\n⚠ File is valid MIDI but contains no notes.")
            return False
            
    except Exception as e:
        print(f"❌ Not a valid MIDI file: {e}")
        print("This suggests the downloaded files are FLAC audio, not MIDI data.")
        return False

if __name__ == "__main__":
    success = test_midi_playback()
    print(f"\n=== Test Result: {'SUCCESS' if success else 'FAILED'} ===")