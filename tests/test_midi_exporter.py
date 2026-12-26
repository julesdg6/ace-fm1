"""Tests for MIDI exporter correctness.

Seam under test: MIDIExporter.create_midi() - public interface for creating MIDI from notes.
"""
import pytest
from pathlib import Path
from ace_fm1 import ABCParser, MIDIExporter


class TestMIDIExporterNoteCount:
    """Test that note counts are preserved correctly."""
    
    def test_single_channel_no_duplication(self):
        """With single channel firmware, each note appears exactly once."""
        abc = """X:1
T:Test
M:4/4
L:1/8
Q:1/4=120
K:C
c4d4e4f4 | g4a4b4c5 |
"""
        parser = ABCParser(abc)
        notes = parser.extract_notes()
        tempo = parser.get_tempo()
        
        # Use stock firmware (single channel)
        exporter = MIDIExporter('stock')
        midi_obj = exporter.create_midi(notes, tempo, "Test")
        
        # Save and reload to count notes
        test_path = Path('/tmp/test_single_channel.mid')
        exporter.save(midi_obj, test_path)
        
        import mido
        from io import BytesIO
        with open(test_path, 'rb') as f:
            midi_data = f.read()
        
        midi_file = mido.MidiFile(file=BytesIO(midi_data))
        
        # Count note_on events across all tracks
        note_on_count = 0
        for track in midi_file.tracks:
            for msg in track:
                if msg.type == 'note_on' and msg.velocity > 0:
                    note_on_count += 1
        
        test_path.unlink(missing_ok=True)
        
        # Should have exactly len(notes) note_on events, not more
        assert note_on_count == len(notes), \
            f"Expected {len(notes)} notes, got {note_on_count} (duplication detected)"
    
    def test_multi_channel_no_duplication(self):
        """With multi-channel firmware, each note appears exactly once on its assigned channel."""
        abc = """X:1
T:Test
M:4/4
L:1/8
Q:1/4=120
K:C
c4d4e4f4 | g4a4b4c5 |
"""
        parser = ABCParser(abc)
        notes = parser.extract_notes()
        tempo = parser.get_tempo()
        
        # Use felucca firmware (4 channels)
        exporter = MIDIExporter('felucca')
        midi_obj = exporter.create_midi(notes, tempo, "Test")
        
        # Save and reload to count notes
        test_path = Path('/tmp/test_multi_channel.mid')
        exporter.save(midi_obj, test_path)
        
        import mido
        from io import BytesIO
        with open(test_path, 'rb') as f:
            midi_data = f.read()
        
        midi_file = mido.MidiFile(file=BytesIO(midi_data))
        
        # Count note_on events across all tracks
        note_on_count = 0
        for track in midi_file.tracks:
            for msg in track:
                if msg.type == 'note_on' and msg.velocity > 0:
                    note_on_count += 1
        
        test_path.unlink(missing_ok=True)
        
        # Should have exactly len(notes) note_on events, not num_channels * len(notes)
        assert note_on_count == len(notes), \
            f"Expected {len(notes)} notes, got {note_on_count} (duplication detected)"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])