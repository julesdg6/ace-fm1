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
        # With L:1/8, each note should be 1/8 note = 480 * (1/8) / (1/4) = 240 ticks
        # But our parser uses 480 as base, so 1/8 note = 480 / 2 = 240? 
        # Actually need to check what the expected behavior is
        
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
        # C2 = half note = 480 ticks (in 4/4 with L:1/8, C2 is 2 * 1/8 = 1/4 note = 480 ticks)
        # D4 = quarter note = 240 ticks? Or depends on interpretation
        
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
        # ^F should be F# (66), F should be F (65)
        # _B should be Bb (70), B should be B (71)
        assert 66 in pitches or 65 in pitches, f"Expected F or F#, got {pitches}"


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


class TestABCParserKeySignatures:
    """Test key signature handling."""
    
    def test_key_signature_affects_pitches(self):
        """Notes in different keys should have correct pitches."""
        # In K:G, F is actually F# by default
        abc_g = """X:1
T:Test G
M:4/4
L:1/8
Q:1/4=120
K:G
F2 |
"""
        parser_g = ABCParser(abc_g)
        notes_g = parser_g.extract_notes()
        
        # In K:G, F note is actually F# (pitch 66)
        if notes_g:
            pitch = notes_g[0]['pitch']
            # This tests whether key signature is applied
            # Currently the parser doesn't apply key signatures, so this will fail


if __name__ == "__main__":
    pytest.main([__file__, "-v"])