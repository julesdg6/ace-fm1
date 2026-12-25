#!/usr/bin/env python3
"""Test MIDI download functionality."""

from gui_dpg.utils.ace_music_client import AceMusicClient
from pathlib import Path
import time
import mido

def test_midi_download():
    """Test if we can download MIDI files instead of FLAC."""
    
    print("=== Testing MIDI Download ===\n")
    
    client = AceMusicClient('http://192.168.1.64:23766/')
    
    # Test connection
    info = client.get_info()
    print(f"Server ready: {info.get('readiness') == 'ready'}")
    
    if info.get('readiness') != 'ready':
        print("❌ Server not ready")
        return False
    
    songs = client.list_songs()
    print(f"Songs available: {len(songs)}")
    
    if not songs:
        print("❌ No songs available")
        return False
    
    # Test MIDI download with first song
    song = songs[0]
    title = song.get('title', 'Unknown')
    song_id = song.get('id')
    
    print(f"\nTesting MIDI download for: {title}")
    
    downloads_dir = Path.home() / 'Downloads' / 'ace-fm1-midi-test'
    downloads_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = int(time.time())
    safe_title = ''.join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
    filename = f'{safe_title}_{timestamp}.mid'
    output_path = downloads_dir / filename
    
    # Test actual MIDI download
    success = client.download_midi(song_id, output_path)
    
    if not success:
        print("❌ MIDI download failed")
        return False
    
    file_size_kb = output_path.stat().st_size / 1024
    print(f"✅ MIDI download successful: {file_size_kb:.1f} KB")
    
    # Test if it's a valid MIDI file
    try:
        midi = mido.MidiFile(output_path)
        print(f"✅ Valid MIDI file! Tracks: {len(midi.tracks)}")
        
        # Count note events
        note_count = 0
        for track in midi.tracks:
            for msg in track:
                if msg.type in ['note_on', 'note_off']:
                    note_count += 1
        
        print(f"✅ Contains {note_count} note events - ready for FM-1 playback!")
        
        # Test MIDI output ports
        outputs = mido.get_output_names()
        fm1_ports = [port for port in outputs if 'felucca' in port.lower() or 'fm1' in port.lower()]
        
        if fm1_ports:
            print(f"✅ Found FM-1 MIDI ports: {fm1_ports}")
            print("🎵 This file can be played on the FM-1!")
        else:
            print(f"⚠ No obvious FM-1 ports found. Available ports: {outputs}")
        
        return True
        
    except Exception as e:
        print(f"❌ Not a valid MIDI file: {e}")
        return False

if __name__ == "__main__":
    success = test_midi_download()
    print(f"\n=== Test Result: {'SUCCESS' if success else 'FAILED'} ===")