"""Tests for ABC pitch parsing correctness.

Seam under test: ABCParser.extract_notes() - public interface for parsing ABC to notes.
"""
import pytest
from ace_fm1 import ABCParser


class TestABCPitchCaseOctaves:
    """Test that uppercase/lowercase notes produce correct octave differences."""
    
    def test_uppercase_vs_lowercase_octave_difference(self):
        """Uppercase C should be one octave below lowercase c (middle C)."""
        abc = """X:1
T:Test Octaves
M:4/4
L:1/8
Q:1/4=120
K:C
C2 c2 |
"""
        parser = ABCParser(abc)
        notes = parser.extract_notes()
        
        assert len(notes) == 2, f"Expected 2 notes, got {len(notes)}"
        
        # Uppercase C should be MIDI 48 (C3), lowercase c should be MIDI 60 (C4/middle C)
        pitches = [n['pitch'] for n in notes]
        assert pitches[0] == 48, f"Uppercase C should be MIDI 48, got {pitches[0]}"
        assert pitches[1] == 60, f"Lowercase c should be MIDI 60, got {pitches[1]}"
    
    def test_double_apostrophe_two_octaves_up(self):
        """c'' should be two octaves above middle C."""
        abc = """X:1
T:Test Double Octave
M:4/4
L:1/8
Q:1/4=120
K:C
c''2 |
"""
        parser = ABCParser(abc)
        notes = parser.extract_notes()
        
        assert len(notes) == 1
        # c = 60, c' = 72, c'' = 84
        assert notes[0]['pitch'] == 84, f"c'' should be MIDI 84, got {notes[0]['pitch']}"


class TestABCKeySignature:
    """Test that key signatures affect note pitches."""
    
    def test_key_of_g_sharp_f(self):
        """In K:G, bare F should be F# (sharpened by key signature)."""
        abc = """X:1
T:Test Key G
M:4/4
L:1/8
Q:1/4=120
K:G
F2 |
"""
        parser = ABCParser(abc)
        notes = parser.extract_notes()
        
        assert len(notes) == 1
        # Uppercase F = F3 (MIDI 53), in G major it's sharpened -> F#3 = MIDI 54
        assert notes[0]['pitch'] == 54, f"In K:G, uppercase F should be F#3 (54), got {notes[0]['pitch']}"
    
    def test_key_of_f_flat_b(self):
        """In K:F, bare B should be Bb (flattened by key signature)."""
        abc = """X:1
T:Test Key F
M:4/4
L:1/8
Q:1/4=120
K:F
B2 |
"""
        parser = ABCParser(abc)
        notes = parser.extract_notes()
        
        assert len(notes) == 1
        # Uppercase B = B3 (MIDI 59), in F major it's flattened -> Bb3 = MIDI 58
        assert notes[0]['pitch'] == 58, f"In K:F, uppercase B should be Bb3 (58), got {notes[0]['pitch']}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])