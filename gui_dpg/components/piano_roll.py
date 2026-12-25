"""Piano roll visualization component for Dear PyGui UI.

Provides GPU-accelerated piano roll rendering foundation with note display,
zoom/pan controls, and playback integration points.
"""
import dearpygui.dearpygui as dpg
from gui_dpg.theme import COLORS, SPACING, get_color
from gui_dpg.components.styling import create_section_header, style_button, create_label


class PianoRoll:
    """Manages piano roll visualization with GPU acceleration foundation."""
    
    def __init__(self):
        self.notes = []  # List of note dictionaries (pitch, start, duration, velocity)
        self.zoom_level = 1.0
        self.pan_x = 0.0
        self.pan_y = 0.0
        self.is_playing = False
        self.current_position = 0.0
        self.tag_prefix = "piano_roll"
        
    def create_widget(self):
        """Create the piano roll widget."""
        
        # Section header
        create_section_header("Piano Roll Visualization", level=1)
        
        # Main canvas area - placeholder for GPU-accelerated rendering
        with dpg.child_window(tag=f"{self.tag_prefix}_canvas", height=-121):
            # Empty state message
            dpg.add_text("Piano roll will render here with GPU acceleration...",
                        tag=f"{self.tag_prefix}_empty_message",
                        color=get_color('text_disabled'))
            
            # Note: In production implementation, this would use Dear PyGui's draw API
            # or external rendering surface for true GPU acceleration
        
        dpg.add_separator()
        
        # Control buttons row 1 - File operations and zoom
        with dpg.group(horizontal=True):
            btn_download = f"{self.tag_prefix}_btn_download"
            dpg.add_button(label="Download MIDI", tag=btn_download, width=130,
                         callback=self._on_download_midi)
            style_button(btn_download, variant="primary")
            
            btn_low_to_track = f"{self.tag_prefix}_btn_low_to_track"
            dpg.add_button(label="Low to Current Track", tag=btn_low_to_track, width=150,
                         callback=self._on_low_to_current_track)
            style_button(btn_low_to_track, variant="secondary")
            
            btn_zoom_in = f"{self.tag_prefix}_btn_zoom_in"
            dpg.add_button(label="Zoom In", tag=btn_zoom_in, width=80,
                         callback=self._on_zoom_in)
            style_button(btn_zoom_in, variant="secondary")
            
            btn_zoom_out = f"{self.tag_prefix}_btn_zoom_out"
            dpg.add_button(label="Zoom Out", tag=btn_zoom_out, width=85,
                         callback=self._on_zoom_out)
            style_button(btn_zoom_out, variant="secondary")
        
        dpg.add_spacer(height=SPACING['sm'])
        
        # Playback controls row
        with dpg.group(horizontal=True):
            btn_play = f"{self.tag_prefix}_btn_play"
            dpg.add_button(label="▶ Play", tag=btn_play, width=70,
                         callback=self._on_play)
            style_button(btn_play, variant="success")
            
            btn_pause = f"{self.tag_prefix}_btn_pause"
            dpg.add_button(label="⏸ Pause", tag=btn_pause, width=75,
                         callback=self._on_pause)
            style_button(btn_pause, variant="warning")
            
            btn_stop = f"{self.tag_prefix}_btn_stop"
            dpg.add_button(label="⏹ Stop", tag=btn_stop, width=70,
                         callback=self._on_stop)
            style_button(btn_stop, variant="error")
            
            # Position display
            create_label("Position: 0:00", secondary=True)
        
        dpg.add_spacer(height=SPACING['sm'])
        
        # Additional info/status area
        with dpg.child_window(tag=f"{self.tag_prefix}_info_panel", height=60):
            dpg.add_text("Notes: 0 | Zoom: 100% | Ready",
                        tag=f"{self.tag_prefix}_status_text",
                        color=get_color('text_secondary'))
    
    def _on_download_midi(self):
        """Handle Download MIDI button click."""
        print("✓ Would download current piano roll as MIDI file")
        # TODO: Implement actual MIDI export using existing ace_fm1.py functionality
    
    def _on_low_to_current_track(self):
        """Handle Low to Current Track button click."""
        print("✓ Would transpose notes down one octave to current track")
        # TODO: Implement transposition logic
    
    def _on_zoom_in(self):
        """Handle Zoom In button click."""
        self.zoom_level = min(self.zoom_level * 1.25, 4.0)  # Max 4x zoom
        self._update_status()
        print(f"✓ Zoomed in to {self.zoom_level:.1f}x")
    
    def _on_zoom_out(self):
        """Handle Zoom Out button click."""
        self.zoom_level = max(self.zoom_level / 1.25, 0.25)  # Min 0.25x zoom
        self._update_status()
        print(f"✓ Zoomed out to {self.zoom_level:.1f}x")
    
    def _on_play(self):
        """Handle Play button click."""
        self.is_playing = True
        print("▶ Started playback")
        # TODO: Integrate with actual MIDI playback system
    
    def _on_pause(self):
        """Handle Pause button click."""
        self.is_playing = False
        print("⏸ Paused playback")
    
    def _on_stop(self):
        """Handle Stop button click."""
        self.is_playing = False
        self.current_position = 0.0
        print("⏹ Stopped playback, reset position")
    
    def add_note(self, pitch: int, start_time: float, duration: float, velocity: int = 100):
        """Add a note to the piano roll.
        
        Args:
            pitch: MIDI note number (0-127)
            start_time: Start time in seconds
            duration: Duration in seconds  
            velocity: Note velocity (0-127)
        """
        note = {
            'pitch': pitch,
            'start': start_time,
            'duration': duration,
            'velocity': velocity
        }
        self.notes.append(note)
        self._update_status()
    
    def clear_notes(self):
        """Clear all notes from the piano roll."""
        self.notes.clear()
        self._update_status()
        print("✓ Cleared all notes")
    
    def load_from_midi(self, midi_data: bytes):
        """Load notes from MIDI file data.
        
        Args:
            midi_data: MIDI file bytes
            
        Note: This is a placeholder - actual implementation would parse MIDI
        and populate self.notes with parsed note events.
        """
        # TODO: Implement MIDI parsing using mido library
        print(f"✓ Would load {len(midi_data)} bytes of MIDI data")
    
    def _update_status(self):
        """Update the status text display."""
        note_count = len(self.notes)
        zoom_percent = int(self.zoom_level * 100)
        
        status_parts = [f"Notes: {note_count}", f"Zoom: {zoom_percent}%"]
        
        if self.is_playing:
            status_parts.append("Playing")
        else:
            status_parts.append("Ready")
        
        status_text = " | ".join(status_parts)
        
        # Update status element if it exists
        status_tag = f"{self.tag_prefix}_status_text"
        if dpg.does_item_exist(status_tag):
            dpg.set_value(status_tag, status_text)
    
    def get_note_count(self):
        """Get total number of notes in the piano roll."""
        return len(self.notes)
    
    def get_zoom_level(self):
        """Get current zoom level (1.0 = 100%)."""
        return self.zoom_level


# Global instance for use throughout the application
_piano_roll_instance = None


def get_piano_roll() -> PianoRoll:
    """Get or create the global piano roll instance.
    
    Returns:
        PianoRoll instance (singleton pattern)
    """
    global _piano_roll_instance
    if _piano_roll_instance is None:
        _piano_roll_instance = PianoRoll()
    return _piano_roll_instance


def add_note_to_piano_roll(pitch: int, start_time: float, duration: float, velocity: int = 100):
    """Convenience function to add a note to the global piano roll.
    
    Args:
        pitch: MIDI note number (0-127)
        start_time: Start time in seconds
        duration: Duration in seconds
        velocity: Note velocity (0-127)
    """
    piano_roll = get_piano_roll()
    piano_roll.add_note(pitch, start_time, duration, velocity)