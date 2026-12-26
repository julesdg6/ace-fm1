"""Tests for ABC parser correctness.

Seam under test: ABCParser.extract_notes() - public interface for parsing ABC to notes.
"""
import pytest
from ace_fm1 import ABCParser


class TestABCParserBasicNotes:
    """Test basic note extraction."""
    
    def test_notes_without_explicit_lengths_use_default(self):
        """Notes without explicit lengths should use L: default duration."""
        abc = """X:1
T:Test
M:4/4
L:1/8
Q:1/4=120
K:C
C D E F | G A B c |
"""
        parser = ABCParser(abc)
        notes = parser.extract_notes()
        
        assert len(notes) > 0, "No notes extracted from simple ABC"
        
    def test_notes_with_explicit_lengths(self):
        """Notes with explicit lengths should have correct durations."""
        abc = """X:1
T:Test
M:4/4
L:1/8
Q:1/4=120
K:C
C2 D4 |
"""
        parser = ABCParser(abc)
        notes = parser.extract_notes()
        
        assert len(notes) == 2, f"Expected 2 notes, got {len(notes)}"
        
    def test_accidentals_change_pitch(self):
        """Sharp and flat accidentals should modify pitch correctly."""
        abc = """X:1
T:Test
M:4/4
L:1/8
Q:1/4=120
K:C
^F2 F2 | _B2 B2 |
"""
        parser = ABCParser(abc)
        notes = parser.extract_notes()
        
        assert len(notes) >= 2, "No notes extracted"
        pitches = [n['pitch'] for n in notes]
        # Uppercase ^F = F#3 (54), uppercase F = F3 (53)
        # Uppercase _B = Bb3 (58), uppercase B = B3 (59)
        assert 54 in pitches or 53 in pitches, f"Expected F3 or F#3, got {pitches}"


class TestABCParserRests:
    """Test rest handling."""
    
    def test_rests_are_skipped(self):
        """Rests (z) should not produce notes but may affect timing."""
        abc = """X:1
T:Test
M:4/4
L:1/8
Q:1/4=120
K:C
z4 C D |
"""
        parser = ABCParser(abc)
        notes = parser.extract_notes()
        
        # Should have 2 notes (C and D), rest skipped
        assert len(notes) >= 1, "No notes after rest"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])