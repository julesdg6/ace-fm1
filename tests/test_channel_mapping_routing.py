"""Tests for MIDI exporter channel mapping correctness.

Seam under test: MIDIExporter.create_midi() with channel_map parameter.
"""
import pytest
from pathlib import Path
from ace_fm1 import ABCParser, MIDIExporter


class TestChannelMappingRouting:
    """Test that channel_map routes notes to correct MIDI channels."""
    
    def test_single_channel_mapping(self):
        """With channel_map={0: 2}, voice 0 should emit on MIDI channel 2 (0-indexed)."""
        abc = """X:1
T:Test Channel Map
M:4/4
L:1/8
Q:1/4=120
K:C
c4 |
"""
        parser = ABCParser(abc)
        notes = parser.extract_notes()
        tempo = parser.get_tempo()
        
        exporter = MIDIExporter('felucca')
        # Map voice 0 to FM-1 channel 2 (which is MIDI channel 1 in 0-indexed terms)
        midi_obj = exporter.create_midi(notes, tempo, "Test", channel_map={0: 2})
        
        test_path = Path('/tmp/test_channel_map_single.mid')
        exporter.save(midi_obj, test_path)
        
        import mido
        from io import BytesIO
        with open(test_path, 'rb') as f:
            midi_data = f.read()
        
        midi_file = mido.MidiFile(file=BytesIO(midi_data))
        
        # Find the note_on event and check its channel
        found_channels = []
        for track in midi_file.tracks:
            for msg in track:
                if msg.type == 'note_on' and msg.velocity > 0:
                    found_channels.append(msg.channel)
        
        test_path.unlink(missing_ok=True)
        
        # Should have emitted on channel 2 (the mapped value), not 0
        assert len(found_channels) > 0, "No note_on events found"
        assert 2 in found_channels, f"Expected channel 2, got {found_channels}"
    
    def test_multiple_nonconsecutive_channels(self):
        """With channel_map={0: 1, 1: 3}, voices should emit on channels 1 and 3."""
        # Use notes with explicit voice fields via separate ABC lines
        abc = """X:1
T:Test Multi Channel
M:4/4
L:1/8
Q:1/4=120
K:C
c4 | e4 |
"""
        parser = ABCParser(abc)
        notes = parser.extract_notes()
        # Manually assign voices for testing (since ABC voice parsing is complex)
        if len(notes) >= 2:
            notes[0]['voice'] = 0
            notes[1]['voice'] = 1
        tempo = parser.get_tempo()
        
        exporter = MIDIExporter('felucca')
        # Map voice 0 -> channel 1, voice 1 -> channel 3 (nonconsecutive)
        midi_obj = exporter.create_midi(notes, tempo, "Test", channel_map={0: 1, 1: 3})
        
        test_path = Path('/tmp/test_channel_map_multi.mid')
        exporter.save(midi_obj, test_path)
        
        import mido
        from io import BytesIO
        with open(test_path, 'rb') as f:
            midi_data = f.read()
        
        midi_file = mido.MidiFile(file=BytesIO(midi_data))
        
        # Collect all channels used
        found_channels = set()
        for track in midi_file.tracks:
            for msg in track:
                if msg.type == 'note_on' and msg.velocity > 0:
                    found_channels.add(msg.channel)
        
        test_path.unlink(missing_ok=True)
        
        # Should have channels 1 and 3, not reduced to 0,1 or similar
        assert 1 in found_channels, f"Expected channel 1, got {found_channels}"
        assert 3 in found_channels, f"Expected channel 3, got {found_channels}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])