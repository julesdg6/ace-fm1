"""Piano roll visualization component for Dear PyGui UI.

Renders MIDI notes as coloured rectangles on a pitch/time grid using
DPG's drawlist API. Supports zoom, pan, and FM-1 channel mapping.
"""
import dearpygui.dearpygui as dpg
from gui_dpg.theme import COLORS, SPACING, get_color
from gui_dpg.components.styling import create_section_header, style_button, create_label


class PianoRoll:
    """Manages piano roll visualization with GPU-accelerated rendering."""
    
    # Visible pitch range (C1 to C6 = MIDI 24-84)
    PITCH_MIN = 24
    PITCH_MAX = 84
    
    def __init__(self):
        self.notes = []  # List of note dicts: pitch, start, duration, velocity, channel
        self.zoom_level = 1.0
        self.pan_x = 0.0
        self.pan_y = 0.0
        self.is_playing = False
        self.current_position = 0.0
        self.tag_prefix = "piano_roll"
        self.drawlist_tag = None
        self.canvas_width = 800
        self.canvas_height = 400
        self.total_duration = 0.0  # seconds
        self.tempo_bpm = 120
        
    def create_widget(self):
        """Create the piano roll widget with drawlist canvas."""
        
        # Section header
        create_section_header("Piano Roll", level=1)
        
        # Main canvas area - use a simple child window as the drawing surface
        # Drawlists work best when they're direct children of windows
        self.drawlist_tag = dpg.add_drawlist(
            tag=f"{self.tag_prefix}_drawlist",
            width=-1,
            height=300
        )
        
        dpg.add_separator()
        
        # Control buttons row 1 - File operations and zoom
        with dpg.group(horizontal=True):
            btn_load = f"{self.tag_prefix}_btn_load"
            dpg.add_button(label="Load Selected Track", tag=btn_load, width=160,
                         callback=self._on_load_selected)
            style_button(btn_load, variant="primary")
            
            btn_zoom_in = f"{self.tag_prefix}_btn_zoom_in"
            dpg.add_button(label="Zoom +", tag=btn_zoom_in, width=70,
                         callback=self._on_zoom_in)
            style_button(btn_zoom_in, variant="secondary")
            
            btn_zoom_out = f"{self.tag_prefix}_btn_zoom_out"
            dpg.add_button(label="Zoom -", tag=btn_zoom_out, width=70,
                         callback=self._on_zoom_out)
            style_button(btn_zoom_out, variant="secondary")
            
            btn_reset = f"{self.tag_prefix}_btn_reset_view"
            dpg.add_button(label="Reset View", tag=btn_reset, width=90,
                         callback=self._on_reset_view)
            style_button(btn_reset, variant="secondary")
        
        dpg.add_spacer(height=SPACING['sm'])
        
        # Playback controls row
        with dpg.group(horizontal=True):
            btn_play = f"{self.tag_prefix}_btn_play"
            dpg.add_button(label="▶ Play", tag=btn_play, width=70,
                         callback=self._on_play)
            style_button(btn_play, variant="success")
            
            btn_stop = f"{self.tag_prefix}_btn_stop"
            dpg.add_button(label="⏹ Stop", tag=btn_stop, width=70,
                         callback=self._on_stop)
            style_button(btn_stop, variant="error")
            
            # Position display
            dpg.add_text("Position: 0:00", tag=f"{self.tag_prefix}_position_text",
                        color=get_color('text_secondary'))
        
        dpg.add_spacer(height=SPACING['sm'])
        
        # Status bar
        with dpg.child_window(tag=f"{self.tag_prefix}_info_panel", height=30):
            dpg.add_text("No track loaded | Zoom: 100%",
                        tag=f"{self.tag_prefix}_status_text",
                        color=get_color('text_secondary'))
    
    def load_from_midi(self, midi_data: bytes, tempo: int = 120):
        """Load and parse MIDI file data into notes for rendering.
        
        Args:
            midi_data: MIDI file bytes
            tempo: Tempo in BPM (used if not embedded in MIDI)
        """
        import mido
        from io import BytesIO
        
        self.notes.clear()
        self.tempo_bpm = tempo
        
        try:
            midi_file = mido.MidiFile(file=BytesIO(midi_data))
            
            # Try to get tempo from first track's set_tempo message
            for track in midi_file.tracks:
                for msg in track:
                    if msg.type == 'set_tempo':
                        self.tempo_bpm = round(mido.tempo2bpm(msg.tempo))
                        break
                else:
                    continue
                break
            
            ticks_per_beat = midi_file.ticks_per_beat
            seconds_per_tick = (60.0 / self.tempo_bpm) / ticks_per_beat
            
            # Track active notes per (channel, pitch) for computing durations
            active_notes = {}  # (channel, pitch) -> {start_tick, velocity}
            
            for track in midi_file.tracks:
                current_tick = 0
                for msg in track:
                    current_tick += msg.time
                    
                    if msg.type == 'note_on' and msg.velocity > 0:
                        key = (msg.channel, msg.note)
                        active_notes[key] = {
                            'start_tick': current_tick,
                            'velocity': msg.velocity
                        }
                    elif msg.type == 'note_off' or (msg.type == 'note_on' and msg.velocity == 0):
                        key = (msg.channel, msg.note)
                        if key in active_notes:
                            note_info = active_notes.pop(key)
                            start_sec = note_info['start_tick'] * seconds_per_tick
                            dur_ticks = current_tick - note_info['start_tick']
                            dur_sec = dur_ticks * seconds_per_tick
                            
                            self.notes.append({
                                'pitch': msg.note,
                                'start': start_sec,
                                'duration': max(dur_sec, 0.05),
                                'velocity': note_info['velocity'],
                                'channel': msg.channel
                            })
            
            # Handle notes that never got a note_off
            for (ch, pitch), info in active_notes.items():
                start_sec = info['start_tick'] * seconds_per_tick
                self.notes.append({
                    'pitch': pitch,
                    'start': start_sec,
                    'duration': 0.2,
                    'velocity': info['velocity'],
                    'channel': ch
                })
            
            # Sort by start time for rendering order
            self.notes.sort(key=lambda n: n['start'])
            
            # Calculate total duration
            if self.notes:
                self.total_duration = max(n['start'] + n['duration'] for n in self.notes)
            else:
                self.total_duration = 0
            
            self._update_status()
            self.render()
            print(f"✓ Loaded {len(self.notes)} notes from MIDI ({self.total_duration:.1f}s, {self.tempo_bpm} BPM)")
            
        except Exception as e:
            print(f"✗ Error parsing MIDI: {e}")
            import traceback
            traceback.print_exc()
    
    def load_from_midi_file(self, file_path: str):
        """Load MIDI from a file path."""
        try:
            with open(file_path, 'rb') as f:
                midi_data = f.read()
            self.load_from_midi(midi_data)
        except Exception as e:
            print(f"✗ Error reading MIDI file: {e}")
    
    def render(self):
        """Render all notes onto the drawlist canvas."""
        if not self.drawlist_tag or not dpg.does_item_exist(self.drawlist_tag):
            print("⚠ Render: drawlist doesn't exist")
            return
        
        # Clear previous drawing
        dpg.delete_item(self.drawlist_tag, children_only=True)
        
        if not self.notes:
            print("⚠ Render: no notes to draw")
            return
        
        # Get canvas dimensions
        try:
            canvas_rect = dpg.get_item_rect_size(self.drawlist_tag)
            cw, ch = canvas_rect[0], canvas_rect[1]
            print(f"✓ Render: canvas size {cw}x{ch}, {len(self.notes)} notes")
        except Exception as e:
            print(f"⚠ Render: failed to get canvas size ({e}), using defaults")
            cw, ch = self.canvas_width, self.canvas_height
        
        if cw <= 0 or ch <= 0:
            print(f"⚠ Render: invalid canvas dimensions ({cw}, {ch})")
            return
        
        # Calculate layout parameters
        pitch_range = self.PITCH_MAX - self.PITCH_MIN + 1
        row_height = (ch / pitch_range) * self.zoom_level
        
        # Time scale: fit total_duration into canvas width with zoom
        if self.total_duration > 0:
            pixels_per_second = (cw / self.total_duration) * self.zoom_level
        else:
            pixels_per_second = 100
        
        # Pitch-to-Y mapping (top = high pitch)
        def pitch_to_y(pitch):
            offset = self.PITCH_MAX - pitch
            y = offset * row_height + self.pan_y
            return y
        
        # Time-to-X mapping
        def time_to_x(t):
            x = t * pixels_per_second - self.pan_x
            return x
        
        # Channel colours for FM-1 (up to 4 channels)
        channel_colors = [
            get_color('accent_primary'),   # Channel 0 - blue
            get_color('accent_success'),   # Channel 1 - green  
            (255, 165, 0, 255),           # Channel 2 - orange
            (255, 69, 58, 255),           # Channel 3 - red
        ]
        
        # Draw grid lines (every beat)
        if self.total_duration > 0:
            beat_duration = 60.0 / self.tempo_bpm
            num_beats = int(self.total_duration / beat_duration) + 1
            for beat in range(min(num_beats, 200)):  # Cap at 200 grid lines
                x = time_to_x(beat * beat_duration)
                if -1 <= x <= cw + 1:
                    dpg.draw_line((x, 0), (x, ch), color=(60, 60, 60, 100), parent=self.drawlist_tag)
        
        # Draw horizontal pitch lines (octave boundaries)
        for pitch in range(self.PITCH_MIN, self.PITCH_MAX + 1):
            if pitch % 12 == 0:  # C notes = octave boundary
                y = pitch_to_y(pitch)
                if -1 <= y <= ch + 1:
                    dpg.draw_line((0, y), (cw, y), color=(80, 80, 80, 150), parent=self.drawlist_tag)
        
        # Draw notes as filled rectangles
        note_height = max(row_height * 0.8, 2)
        for note in self.notes:
            x = time_to_x(note['start'])
            y = pitch_to_y(note['pitch'])
            
            # Skip if outside visible area
            if x > cw or x + note['duration'] * pixels_per_second < 0:
                continue
            if y > ch or y + note_height < 0:
                continue
            
            width = max(note['duration'] * pixels_per_second, 3)
            
            # Colour by channel, alpha by velocity
            ch_idx = note.get('channel', 0) % len(channel_colors)
            base_color = channel_colors[ch_idx]
            alpha = int(128 + (note['velocity'] / 127) * 127)
            color = (*base_color[:3], min(alpha, 255))
            
            dpg.draw_rectangle(
                (x, y), (x + width, y + note_height),
                fill=color,
                parent=self.drawlist_tag
            )
    
    def _on_load_selected(self):
        """Load the currently selected track into the piano roll."""
        try:
            from gui_dpg.components.track_list import get_track_list
            track_list = get_track_list()
            
            if track_list.selected_index < 0:
                self._set_status("⚠ Click a track in the Track List first, then click this button")
                return
            
            track = track_list.tracks[track_list.selected_index]
            midi_path = track.get('midi_path')
            midi_data = track.get('midi_data')
            
            import os
            if midi_path and os.path.exists(midi_path):
                self.load_from_midi_file(midi_path)
                self._set_status(f"✅ Loaded '{track['name']}' ({len(self.notes)} notes)")
            elif midi_data:
                self.load_from_midi(midi_data)
                self._set_status(f"✅ Loaded '{track['name']}' ({len(self.notes)} notes)")
            else:
                self._set_status(f"⚠ '{track['name']}' has no MIDI data — import from ACE-Music first")
                
        except Exception as e:
            self._set_status(f"❌ Error: {e}")
    
    def _on_zoom_in(self):
        """Handle Zoom In button click."""
        self.zoom_level = min(self.zoom_level * 1.25, 8.0)
        self._update_status()
        self.render()
    
    def _on_zoom_out(self):
        """Handle Zoom Out button click."""
        self.zoom_level = max(self.zoom_level / 1.25, 0.1)
        self._update_status()
        self.render()
    
    def _on_reset_view(self):
        """Reset zoom and pan to defaults."""
        self.zoom_level = 1.0
        self.pan_x = 0.0
        self.pan_y = 0.0
        self._update_status()
        self.render()
    
    def _on_play(self):
        """Handle Play button click."""
        self.is_playing = True
        print("▶ Playback started (note: audio playback not yet implemented)")
        self._set_status("Playback controls active (audio output pending implementation)")
    
    def _on_stop(self):
        """Handle Stop button click."""
        self.is_playing = False
        self.current_position = 0.0
        print("⏹ Stopped playback")
        self._update_status()
    
    def _set_status(self, message: str):
        """Set the status text directly."""
        status_tag = f"{self.tag_prefix}_status_text"
        if dpg.does_item_exist(status_tag):
            dpg.set_value(status_tag, message)
    
    def _update_status(self):
        """Update the status text display."""
        note_count = len(self.notes)
        zoom_percent = int(self.zoom_level * 100)
        duration_str = f"{self.total_duration:.1f}s" if self.total_duration > 0 else "0s"
        
        status_text = f"Notes: {note_count} | Duration: {duration_str} | Zoom: {zoom_percent}% | {self.tempo_bpm} BPM"
        
        status_tag = f"{self.tag_prefix}_status_text"
        if dpg.does_item_exist(status_tag):
            dpg.set_value(status_tag, status_text)
    
    def add_note(self, pitch: int, start_time: float, duration: float, velocity: int = 100, channel: int = 0):
        """Add a single note to the piano roll."""
        note = {
            'pitch': pitch,
            'start': start_time,
            'duration': duration,
            'velocity': velocity,
            'channel': channel
        }
        self.notes.append(note)
        self._update_status()
    
    def clear_notes(self):
        """Clear all notes from the piano roll."""
        self.notes.clear()
        self.total_duration = 0
        self._update_status()
        if self.drawlist_tag and dpg.does_item_exist(self.drawlist_tag):
            dpg.delete_item(self.drawlist_tag, children_only=True)


# Global instance for use throughout the application
_piano_roll_instance = None


def get_piano_roll() -> PianoRoll:
    """Get or create the global piano roll instance."""
    global _piano_roll_instance
    if _piano_roll_instance is None:
        _piano_roll_instance = PianoRoll()
    return _piano_roll_instance