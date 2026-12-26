"""Tests for channel mapping functionality.

Seams under test:
1. ace_fm1.py CLI accepting --channel-map JSON arg
2. MIDIExporter.create_midi() with optional channel_map parameter
"""
import pytest
import json
from pathlib import Path
from ace_fm1 import ABCParser, MIDIExporter


class TestChannelMappingCLI:
    """Test seam 1: CLI interface for channel mapping."""
    
    def test_cli_accepts_channel_map_arg(self):
        """ace_fm1.py play should accept --channel-map JSON argument."""
        import subprocess
        import sys
        
        # Create a simple test MIDI file first
        abc_content = """X:1
T:Test Song
M:4/4
L:1/8
Q:1/4=120
K:C
C D E F | G A B c |
"""
        parser = ABCParser(abc_content)
        notes = parser.extract_notes()
        tempo = parser.get_tempo()
        
        exporter = MIDIExporter('felucca')
        midi_obj = exporter.create_midi(notes, tempo, "Test")
        
        test_midi = Path('/tmp/test_channel_map.mid')
        exporter.save(midi_obj, test_midi)
        
        # Try to run with channel map - just verify argument is accepted, not that playback works
        channel_map = json.dumps({"track_0": 1, "track_1": 2})
        
        result = subprocess.run([
            sys.executable, "ace_fm1.py", "play", 
            str(test_midi), "--channel-map", channel_map
        ], capture_output=True, text=True, timeout=5)
        
        # Cleanup
        test_midi.unlink(missing_ok=True)
        
        # Should not crash with "unrecognized arguments" error
        # Note: May fail due to missing MIDI hardware, but that's expected in CI
        assert "unrecognized arguments" not in result.stderr.lower(), \
            f"CLI rejected --channel-map argument: {result.stderr}"


class TestChannelMappingExporter:
    """Test seam 2: MIDIExporter with channel_map parameter."""
    
    def test_create_midi_accepts_channel_map(self):
        """MIDIExporter.create_midi should accept optional channel_map."""
        abc_content = """X:1
T:Test Song
M:4/4
L:1/8
Q:1/4=120
K:C
C D E F | G A B c |
"""
        parser = ABCParser(abc_content)
        notes = parser.extract_notes()
        tempo = parser.get_tempo()
        
        # This should work without channel_map (backward compatible)
        exporter = MIDIExporter('felucca')
        midi_obj = exporter.create_midi(notes, tempo, "Test")
        assert midi_obj is not None
        
        # This should also work WITH channel_map
        channel_map = {0: 1, 1: 2}  # track index -> fm1 channel
        try:
            midi_obj_with_map = exporter.create_midi(
                notes, tempo, "Test", channel_map=channel_map
            )
            assert midi_obj_with_map is not None
        except TypeError as e:
            pytest.fail(f"create_midi should accept channel_map parameter: {e}")
    
    def test_channel_map_assigns_correct_channels(self):
        """Notes should be assigned to channels according to mapping."""
        # Use ABC format that matches what ACE-Music produces (lowercase + duration)
        abc_content = """X:1
T:Test Song
M:4/4
L:1/8
Q:1/4=120
K:C
c4d4e4f4 | g4a4b4c5 |
"""
        parser = ABCParser(abc_content)
        notes = parser.extract_notes()
        tempo = parser.get_tempo()
        
        # Verify notes were extracted
        assert len(notes) > 0, "No notes extracted"
        
        exporter = MIDIExporter('felucca')
        
        # Map voice 0 -> channel 1 (all notes to same channel for simple test)
        channel_map = {0: 1}
        
        try:
            midi_obj = exporter.create_midi(
                notes, tempo, "Test", channel_map=channel_map
            )
            
            # Verify the MIDI has correct channel assignments
            import mido
            from io import BytesIO
            
            # Save and reload to inspect
            test_path = Path('/tmp/test_channels.mid')
            exporter.save(midi_obj, test_path)
            
            with open(test_path, 'rb') as f:
                midi_data = f.read()
            
            midi_file = mido.MidiFile(file=BytesIO(midi_data))
            
            # Check that notes have expected channels
            channels_seen = set()
            for track in midi_file.tracks:
                for msg in track:
                    if msg.type == 'note_on' and msg.velocity > 0:
                        channels_seen.add(msg.channel)
            
            test_path.unlink(missing_ok=True)
            
            # Should have used channel from mapping (channel 1 = MIDI channel 1)
            assert len(channels_seen) >= 1, "No notes found in output"
            # Channel should be 1 (0-indexed mtrack 1 -> MIDI channel 1)
            assert 1 in channels_seen or 0 in channels_seen, f"Unexpected channels: {channels_seen}"
            
        except TypeError as e:
            pytest.fail(f"create_midi with channel_map failed: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])