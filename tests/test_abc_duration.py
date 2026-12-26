"""Tests for ABC duration and timing correctness.

Seam under test: ABCParser.extract_notes() - public interface for parsing ABC to notes.
"""
import pytest
from ace_fm1 import ABCParser


class TestABCDefaultLength:
    """Test that L: header produces correct default note lengths."""
    
    def test_l_1_8_gives_240_ticks(self):
        """With L:1/8, bare notes should be 240 ticks (eighth note at TPQ=480)."""
        abc = """X:1
T:Test Default Length
M:4/4
L:1/8
Q:1/4=120
K:C
C D |
"""
        parser = ABCParser(abc)
        notes = parser.extract_notes()
        
        assert len(notes) == 2, f"Expected 2 notes, got {len(notes)}"
        # L:1/8 means each unit is 1/8 of a whole note = 1920/8 = 240 ticks
        assert notes[0]['duration'] == 240, f"L:1/8 should give 240 ticks, got {notes[0]['duration']}"
    
    def test_l_1_4_gives_480_ticks(self):
        """With L:1/4, bare notes should be 480 ticks (quarter note at TPQ=480)."""
        abc = """X:1
T:Test Quarter Default
M:4/4
L:1/4
Q:1/4=120
K:C
C D |
"""
        parser = ABCParser(abc)
        notes = parser.extract_notes()
        
        assert len(notes) == 2
        # L:1/4 means each unit is 1/4 of a whole note = 1920/4 = 480 ticks
        assert notes[0]['duration'] == 480, f"L:1/4 should give 480 ticks, got {notes[0]['duration']}"


class TestABCDurationMultipliers:
    """Test that duration multipliers work correctly."""
    
    def test_c2_is_double_default(self):
        """C2 with L:1/8 should be 480 ticks (2 * 240)."""
        abc = """X:1
T:Test Multiplier
M:4/4
L:1/8
Q:1/4=120
K:C
C2 |
"""
        parser = ABCParser(abc)
        notes = parser.extract_notes()
        
        assert len(notes) == 1
        # C2 = 2 * default (240) = 480 ticks
        assert notes[0]['duration'] == 480, f"C2 with L:1/8 should be 480 ticks, got {notes[0]['duration']}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])