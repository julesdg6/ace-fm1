#!/usr/bin/env python3
"""
ace-fm1: ABC-to-MIDI converter and player for FM-1 firmwares, with MCP server.

Usage:
    ace-fm1 convert <input.abc> [options]     # Convert ABC to MIDI
    ace-fm1 play <midi-file> [options]        # Play MIDI file
    ace-fm1 serve                             # Run as MCP server
"""

import argparse
import asyncio
import json
import re
import sys
from pathlib import Path
from typing import Optional, Dict, List, Any

try:
    import mido
except ImportError:
    print("Error: mido not installed. Run: pip install mido")
    sys.exit(1)

# MCP imports (will fail gracefully if not available)
try:
    from mcp.server.mcpserver import MCPServer
    MCP_AVAILABLE = True
except ImportError:
    try:
        from mcp.server.fastmcp import FastMCP as MCPServer
        MCP_AVAILABLE = True
    except ImportError:
        MCP_AVAILABLE = False


# Firmware-specific MIDI configurations
FIRMWARE_PROFILES = {
    "stock": {
        "channel": 2,
        "program_change": True,
        "pitch_bend": True,
        "control_changes": [1, 64],
        "tempo_tracking": True,
    },
    "felucca": {
        "channels": [1, 2, 3, 4],
        "program_change": True,
        "pitch_bend": True,
        "control_changes": list(range(0, 128)),
        "tempo_tracking": True,
    },
    "optimist": {
        "channels": [1, 2, 3, 4],
        "program_change": True,
        "pitch_bend": True,
        "control_changes": list(range(0, 128)),
        "tempo_tracking": True,
        "song_position": True,
    },
    "fm1open": {
        "channel": 1,
        "program_change": True,
        "pitch_bend": True,
        "control_changes": list(range(0, 128)),
        "tempo_tracking": True,
        "song_position": True,
    },
}


class ABCParser:
    """Parse ABC notation files from ACE-Music exports."""

    def __init__(self, content: str):
        self.content = content
        self.lines = content.split('\n')
        self.header: Dict[str, str] = {}
        self.voices: List[Dict] = []
        self.body: List[str] = []
        self._parse()

    def _parse(self):
        """Parse the ABC file."""
        in_body = False  # Track whether we've entered the music body section
        
        for line in self.lines:
            line = line.strip()
            
            if not line or line.startswith('%'):
                continue
            
            # Check if this is a header field (single letter followed by colon)
            is_header_field = len(line) >= 2 and line[1] == ':' and line[0].isalpha()
            
            if is_header_field and not in_body:
                key, value = line[0], line[2:].strip()
                self.header[key] = value
                
                if key == 'V':
                    current_voice = {'id': value.split()[0] if value else 'unknown'}
                    self.voices.append(current_voice)
            else:
                # This is body content (music notation or inline V: marker)
                in_body = True
                self.body.append(line)

    def get_tempo(self) -> int:
        """Extract tempo from header."""
        tempo_str = self.header.get('Q', '1/4=120')
        match = re.search(r'=(\d+)', tempo_str)
        if match:
            return int(match.group(1))
        try:
            return int(tempo_str)
        except:
            return 120

    def get_key(self) -> str:
        """Extract key signature."""
        return self.header.get('K', 'C')

    def extract_notes(self) -> List[Dict[str, Any]]:
        """Extract note events from the body."""
        notes = []
        
        # Get default note length from L: header (e.g., "1/8" means 1/8 note)
        default_length = self._parse_default_length()
        
        # ABC note pattern: optional accidental (^ _ =), pitch letter, optional octave marks, 
        # optional duration (digits or fraction), optional rest marker
        # More permissive pattern that handles bare notes without explicit lengths
        note_pattern = r"([_^=]?)([a-gA-G])([,']*)(\d*(?:/\d+)?)?"
        
        current_voice = 0  # Track which voice we're in
        
        for line in self.body:
            if line.startswith('V:'):
                # Extract voice identifier and map to index
                voice_name = line[2:].strip().split()[0] if len(line) > 2 else 'unknown'
                # Map common voice names to indices
                voice_map = {'vocal': 0, 'ins': 1, 'melody': 0, 'bass': 1}
                current_voice = voice_map.get(voice_name.lower(), current_voice + 1)
                continue
            
            matches = re.finditer(note_pattern, line)
            for match in matches:
                accidental, pitch_letter, octave_marks, duration_str = match.groups()
                
                # Skip rests (z or Z) - they don't produce notes but we should handle them
                if pitch_letter.lower() == 'z':
                    continue
                
                # Build full pitch string including accidental
                pitch_str = (accidental or '') + pitch_letter + (octave_marks or '')
                
                # Calculate duration
                if duration_str:
                    duration_ticks = self._abc_duration_to_ticks(duration_str, default_length)
                else:
                    # No explicit duration - use default length
                    duration_ticks = default_length
                
                # Get base pitch from ABC notation (handles case, accidentals, octave marks)
                base_pitch = self._abc_pitch_to_midi(pitch_str)
                
                # Apply key signature if no explicit accidental was given
                # (explicit ^ _ = override key signature)
                has_explicit_accidental = accidental in ('^', '_', '=')
                if not has_explicit_accidental:
                    letter_lower = pitch_letter.lower()
                    base_pitch = self._apply_key_signature(base_pitch, letter_lower)
                
                notes.append({
                    'pitch': base_pitch,
                    'duration': duration_ticks,
                    'velocity': 100,
                    'voice': current_voice
                })
        
        return notes
    
    def _parse_default_length(self) -> int:
        """Parse L: header to get default note length in ticks.
        
        In ABC notation, L: specifies the default note length as a fraction of a WHOLE note.
        At TPQ=480, a whole note = 4 * 480 = 1920 ticks.
        
        Returns:
            Duration in ticks for the default note length
        """
        l_value = self.header.get('L', '1/4')  # Default to quarter note
        
        # Whole note duration at TPQ=480 (standard MIDI resolution)
        ticks_per_quarter = 480
        whole_note_ticks = 4 * ticks_per_quarter
        
        # Parse "1/8" or "1/4" etc.
        if '/' in l_value:
            num, den = l_value.split('/')
            # L:1/8 means each unit is 1/8 of a whole note = 1920/8 = 240 ticks
            return int(whole_note_ticks * int(num) / int(den))
        else:
            # Single number like "1" or "8" - treat as denominator of whole note
            # L:4 means 1/4 of whole note = quarter note = 480 ticks
            return int(whole_note_ticks / int(l_value))

    def _abc_pitch_to_midi(self, pitch_str: str) -> int:
        """Convert ABC pitch notation to MIDI note number.
        
        Handles:
        - Case-sensitive octaves: C=48, c=60 (middle C), c'=72, C,=36
        - Accidentals: ^ (sharp), _ (flat), = (natural)
        - Key signature from K: header (applied via _apply_key_signature)
        """
        base = 60  # Middle C reference
        if not pitch_str:
            return base
        
        # Parse accidental prefix
        accidental = 0
        idx = 0
        if pitch_str and pitch_str[0] in '^_=':
            acc_char = pitch_str[0]
            if acc_char == '^':
                accidental = 1  # Sharp
            elif acc_char == '_':
                accidental = -1  # Flat
            # '=' is natural, no change (overrides key signature)
            idx = 1
        
        if idx >= len(pitch_str):
            return base
        
        letter_char = pitch_str[idx]
        letter = letter_char.lower()
        offsets = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}
        
        # Determine octave based on case: uppercase is one octave below lowercase
        # In ABC: C = C3 (MIDI 48), c = C4/middle C (MIDI 60), c' = C5 (MIDI 72)
        if letter_char.isupper():
            midi = base - 12 + offsets.get(letter, 0)  # One octave below middle C
        else:
            midi = base + offsets.get(letter, 0)  # Middle C octave
        
        # Apply explicit accidental (overrides key signature)
        midi += accidental
        
        # Handle octave marks (remaining characters after letter)
        for char in pitch_str[idx+1:]:
            if char == ',':
                midi -= 12
            elif char == "'":
                midi += 12
        
        return max(0, min(127, midi))
    
    def _apply_key_signature(self, note_pitch: int, letter: str) -> int:
        """Apply key signature to a note pitch if no explicit accidental is present.
        
        Args:
            note_pitch: The MIDI pitch before key signature adjustment
            letter: The note letter (lowercase)
            
        Returns:
            Adjusted MIDI pitch with key signature applied
        """
        key = self.get_key()
        
        # Parse key signature for sharps/flats
        # Common patterns: "G" (1 sharp), "D" (2 sharps), "F" (1 flat), "Bb" (2 flats)
        key_upper = key.upper().strip()
        
        # Sharp keys: G, D, A, E, B, F#
        sharp_keys = {'G': ['f'], 'D': ['f', 'c'], 'A': ['f', 'c', 'g'], 
                      'E': ['f', 'c', 'g', 'd'], 'B': ['f', 'c', 'g', 'd', 'a']}
        
        # Flat keys: F, Bb, Eb, Ab, Db, Gb
        flat_keys = {'F': ['b'], 'B': ['b', 'e'], 'EB': ['b', 'e', 'a'],
                     'AB': ['b', 'e', 'a', 'd'], 'DB': ['b', 'e', 'a', 'd', 'g']}
        
        # Check if this letter should be sharpened by key
        for key_name, sharps in sharp_keys.items():
            if key_upper.startswith(key_name) and letter in sharps:
                return note_pitch + 1
        
        # Check if this letter should be flattened by key
        for key_name, flats in flat_keys.items():
            if key_upper.startswith(key_name) and letter in flats:
                return note_pitch - 1
        
        return note_pitch

    def _abc_duration_to_ticks(self, duration_str: str, default_length: int) -> int:
        """Convert ABC duration to MIDI ticks.
        
        Args:
            duration_str: Duration string like "2", "1/2", "/2", or empty for default
            default_length: Default note length in ticks from L: header
        """
        if not duration_str:
            return default_length
        
        # Handle fractions like "1/2" or "/2" (half of default)
        if '/' in duration_str:
            parts = duration_str.split('/')
            if len(parts) == 2:
                num, den = parts
                if not num:  # "/2" means 1/2
                    num = '1'
                # Duration is (num/den) * default_length
                return int(default_length * int(num) / int(den))
            elif len(parts) == 1 and duration_str.startswith('/'):
                # Just "/2" - half the default
                den = duration_str[1:]
                return int(default_length / int(den))
        
        # Handle multipliers like "2" (2x default), "4" (4x default)
        try:
            multiplier = int(duration_str)
            return default_length * multiplier
        except ValueError:
            # Fallback to default
            return default_length


class MIDIExporter:
    """Export parsed ABC data to MIDI for specific FM-1 firmware."""

    def __init__(self, firmware: str = "stock"):
        if firmware not in FIRMWARE_PROFILES:
            raise ValueError(f"Unknown firmware: {firmware}")
        
        self.firmware = firmware
        self.profile = FIRMWARE_PROFILES[firmware]
        self.ticks_per_quarter = 480

    def create_midi(self, notes: List[Dict], tempo: int, title: str = "ACE-Music Export", channel_map: Dict[int, int] = None) -> mido.MidiFile:
        """Create a MIDI file from parsed notes.
        
        Each note is assigned to exactly one channel/track based on its voice field.
        No duplication: total output note events == input note count.
        
        Args:
            notes: List of note dicts with pitch, duration, velocity, voice
            tempo: Tempo in BPM
            title: Track name for metadata
            channel_map: Optional dict mapping voice index to FM-1 channel (0-indexed).
                        If None, uses default firmware channel routing.
        """
        midi = mido.MidiFile(ticks_per_beat=self.ticks_per_quarter)
        
        if channel_map is not None:
            # Use custom channel mapping from GUI
            # Get distinct FM-1 channels (these are the actual MIDI channels to use)
            fm1_channels = sorted(set(channel_map.values()))
            num_tracks = len(fm1_channels)
            
            # Create one track per distinct FM-1 channel
            tracks = []
            for i, fm1_ch in enumerate(fm1_channels):
                track = mido.MidiTrack()
                midi.tracks.append(track)
                tracks.append(track)
                
                track.append(mido.MetaMessage('track_name', name=f"{title} - Ch{fm1_ch}", time=0))
                track.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(tempo), time=0))
                
                if i == 0:
                    track.append(mido.MetaMessage('time_signature', numerator=4, denominator=4, time=0))
                
                # Use the actual FM-1 channel value as MIDI channel (0-indexed)
                midi_channel = fm1_ch
                
                if self.profile.get('program_change', True):
                    track.append(mido.Message('program_change', channel=midi_channel, program=0, time=0))
            
            # Assign each note to the track matching its voice's mapped channel
            for note in notes:
                voice = note.get('voice', 0)
                fm1_channel = channel_map.get(voice, fm1_channels[0])
                
                # Find which track corresponds to this FM-1 channel
                try:
                    track_idx = fm1_channels.index(fm1_channel)
                except ValueError:
                    track_idx = 0
                
                target_track = tracks[track_idx]
                midi_channel = fm1_channel
                
                target_track.append(mido.Message(
                    'note_on',
                    channel=midi_channel,
                    note=note['pitch'],
                    velocity=note.get('velocity', 100),
                    time=0
                ))
                
                target_track.append(mido.Message(
                    'note_off',
                    channel=midi_channel,
                    note=note['pitch'],
                    velocity=0,
                    time=note['duration']
                ))
        else:
            # Default firmware routing (original behavior)
            if 'channel' in self.profile:
                channels = [self.profile['channel']]
            else:
                channels = self.profile.get('channels', [1])
            num_channels = len(channels)
            
            tracks = []
            for i, channel in enumerate(channels):
                track = mido.MidiTrack()
                midi.tracks.append(track)
                tracks.append(track)
                
                track.append(mido.MetaMessage('track_name', name=title, time=0))
                track.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(tempo), time=0))
                
                if i == 0:
                    track.append(mido.MetaMessage('time_signature', numerator=4, denominator=4, time=0))
                
                midi_channel = channel - 1
                
                if self.profile.get('program_change', True):
                    track.append(mido.Message('program_change', channel=midi_channel, program=0, time=0))
            
            for note in notes:
                voice = note.get('voice', 0)
                track_idx = voice % num_channels
                target_track = tracks[track_idx]
                midi_channel = channels[track_idx] - 1
                
                target_track.append(mido.Message(
                    'note_on',
                    channel=midi_channel,
                    note=note['pitch'],
                    velocity=note.get('velocity', 100),
                    time=0
                ))
                
                target_track.append(mido.Message(
                    'note_off',
                    channel=midi_channel,
                    note=note['pitch'],
                    velocity=0,
                    time=note['duration']
                ))
        
        # Add end_of_track to all tracks
        for track in midi.tracks:
            track.append(mido.MetaMessage('end_of_track', time=0))
        
        return midi

    def save(self, midi: mido.MidiFile, output_path: Path):
        """Save MIDI file to disk."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        midi.save(output_path)


class MIDIPlayer:
    """Play MIDI files using system MIDI output or software synth."""

    def __init__(self):
        self.output = None

    def play(self, midi_path: Path, tempo_override: Optional[int] = None):
        """Play a MIDI file to the FM-1 via its MIDI output port."""
        print(f"Playing: {midi_path}")
        
        # Find available MIDI output ports (handle backend initialization errors)
        try:
            outputs = mido.get_output_names()
        except Exception as e:
            print(f"❌ MIDI backend error: {e}")
            print("No MIDI output ports found.")
            print("Available options:")
            print("  1. Connect the FM-1 via USB/MIDI interface")
            print("  2. Install a virtual MIDI synth (e.g., fluidsynth, timidity)")
            print("  3. Use --analyze flag to just inspect the file")
            return
        
        if not outputs:
            print("No MIDI output ports found.")
            print("Available options:")
            print("  1. Connect the FM-1 via USB/MIDI interface")
            print("  2. Install a virtual MIDI synth (e.g., fluidsynth, timidity)")
            print("  3. Use --analyze flag to just inspect the file")
            return
        
        # Prefer FM-1 ports (Felucca, FM-1, etc), fall back to first available
        port_name = None
        for name in outputs:
            if any(kw in name.lower() for kw in ['felucca', 'fm-1', 'fm1', 'optimist']):
                port_name = name
                break
        if port_name is None:
            port_name = outputs[0]
        
        print(f"Using MIDI output: {port_name}")
        
        try:
            midi = mido.MidiFile(midi_path)
            
            with mido.open_output(port_name) as out:
                for message in midi.play():
                    out.send(message)
                    
            print("✅ Playback complete")
            
        except Exception as e:
            print(f"Playback error: {e}")

    def analyze(self, midi_path: Path):
        """Analyze MIDI file without playing."""
        midi = mido.MidiFile(midi_path)
        
        print(f"\n=== MIDI Analysis: {midi_path.name} ===")
        print(f"Tracks: {len(midi.tracks)}")
        print(f"Ticks/quarter: {midi.ticks_per_beat}")
        
        for i, track in enumerate(midi.tracks):
            print(f"\nTrack {i}:")
            note_count = 0
            tempo = None
            
            for msg in track:
                if msg.type == 'set_tempo':
                    tempo = mido.tempo2bpm(msg.tempo)
                elif msg.type == 'note_on' and msg.velocity > 0:
                    note_count += 1
            
            print(f"  Notes: {note_count}")
            if tempo:
                print(f"  Tempo: {tempo:.1f} BPM")


def convert_abc_to_midi(input_path: Path, firmware: str, output_path: Optional[Path] = None) -> Path:
    """Convert ABC file to MIDI for specified firmware."""
    content = input_path.read_text()
    parser = ABCParser(content)
    
    tempo = parser.get_tempo()
    notes = parser.extract_notes()
    
    if not notes:
        raise ValueError("No notes found in ABC file")
    
    exporter = MIDIExporter(firmware)
    midi = exporter.create_midi(notes, tempo, title=input_path.stem)
    
    if output_path is None:
        output_path = input_path.with_suffix('.mid')
    
    exporter.save(midi, output_path)
    return output_path


if MCP_AVAILABLE:
    mcp = MCPServer("ace-fm1")
    
    @mcp.tool()
    def convert_abc_tool(input_path: str, firmware: str = "stock", output_path: str = None) -> str:
        """Convert ACE-Music ABC file to MIDI for FM-1 firmware."""
        try:
            result = convert_abc_to_midi(Path(input_path), firmware, Path(output_path) if output_path else None)
            return f"Converted to: {result}"
        except Exception as e:
            return f"Error: {e}"
    
    @mcp.tool()
    def play_midi_tool(midi_path: str) -> str:
        """Play a MIDI file."""
        try:
            player = MIDIPlayer()
            player.play(Path(midi_path))
            return "Playback started"
        except Exception as e:
            return f"Error: {e}"
    
    @mcp.tool()
    def analyze_midi_tool(midi_path: str) -> str:
        """Analyze MIDI file structure."""
        try:
            player = MIDIPlayer()
            player.analyze(Path(midi_path))
            return "Analysis complete"
        except Exception as e:
            return f"Error: {e}"
    
    @mcp.tool()
    def list_firmwares_tool() -> str:
        """List available FM-1 firmware targets."""
        return "\n".join([
            f"{name}: channels {profile.get('channel') or profile.get('channels')}"
            for name, profile in FIRMWARE_PROFILES.items()
        ])

async def run_mcp_server():
    """Run as MCP server."""
    if not MCP_AVAILABLE:
        print("Error: MCP not available. Install with: pip install mcp")
        sys.exit(1)
    
    mcp.run(transport='stdio')


def main():
    parser = argparse.ArgumentParser(description="ace-fm1: ABC-to-MIDI for FM-1 firmwares")
    subparsers = parser.add_subparsers(dest='command')
    
    # convert command
    convert_parser = subparsers.add_parser('convert', help='Convert ABC to MIDI')
    convert_parser.add_argument('input', type=Path)
    convert_parser.add_argument('--firmware', '-f', default='stock', choices=list(FIRMWARE_PROFILES.keys()))
    convert_parser.add_argument('--output', '-o', type=Path)
    
    # play command
    play_parser = subparsers.add_parser('play', help='Play MIDI file')
    play_parser.add_argument('midi', type=Path)
    play_parser.add_argument('--analyze', action='store_true', help='Analyze instead of play')
    play_parser.add_argument('--channel-map', type=str, default=None, 
                           help='JSON channel mapping (e.g. {"0": 1, "1": 2})')
    
    # serve command (MCP)
    subparsers.add_parser('serve', help='Run as MCP server')
    
    args = parser.parse_args()
    
    if args.command == 'convert':
        result = convert_abc_to_midi(args.input, args.firmware, args.output)
        print(f"✓ Converted: {result}")
    
    elif args.command == 'play':
        player = MIDIPlayer()
        if args.analyze:
            player.analyze(args.midi)
        else:
            player.play(args.midi)
    
    elif args.command == 'serve':
        if MCP_AVAILABLE:
            mcp.run(transport='stdio')
        else:
            print("Error: MCP not available. Install with: pip install mcp")
            sys.exit(1)
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()