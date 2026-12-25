#!/usr/bin/env python3
"""Piano roll visualization widget for ace-fm1."""

import tkinter as tk
from tkinter import ttk
import mido


class PianoRollWidget(ttk.Frame):
    """Piano roll display for MIDI files."""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.midi_file = None
        self.notes = []
        self.canvas_width = 800
        self.canvas_height = 400
        
        # Build UI
        self.build_ui()
    
    def build_ui(self):
        """Build the piano roll UI."""
        # Canvas for piano roll
        self.canvas = tk.Canvas(
            self,
            width=self.canvas_width,
            height=self.canvas_height,
            bg='#1e1e1e',
            highlightthickness=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Scrollbars
        h_scroll = ttk.Scrollbar(self, orient=tk.HORIZONTAL, command=self.canvas.xview)
        v_scroll = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=h_scroll.set, yscrollcommand=v_scroll.set)
        
        h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Info label
        self.info_label = ttk.Label(self, text="No MIDI file loaded", font=('TkDefaultFont', 9))
        self.info_label.pack(pady=2)
    
    def load_midi(self, midi_path):
        """Load and display a MIDI file."""
        try:
            self.midi_file = mido.MidiFile(midi_path)
            self._extract_notes()
            self._draw_piano_roll()
            self.info_label.config(
                text=f"{midi_path.name} — {len(self.notes)} notes, "
                     f"{self.midi_file.length:.1f}s"
            )
        except Exception as e:
            self.info_label.config(text=f"Error loading MIDI: {e}")
    
    def _extract_notes(self):
        """Extract note events from MIDI file."""
        self.notes = []
        
        if not self.midi_file:
            return
        
        # Track absolute time for each note
        current_time = 0
        active_notes = {}  # (channel, note) -> start_time
        
        for track in self.midi_file.tracks:
            track_time = 0
            for msg in track:
                track_time += msg.time
                
                if msg.type == 'note_on' and msg.velocity > 0:
                    key = (msg.channel, msg.note)
                    active_notes[key] = track_time
                elif msg.type == 'note_off' or (msg.type == 'note_on' and msg.velocity == 0):
                    key = (msg.channel, msg.note)
                    if key in active_notes:
                        start_time = active_notes.pop(key)
                        duration = track_time - start_time
                        self.notes.append({
                            'pitch': msg.note,
                            'start': start_time,
                            'duration': duration,
                            'velocity': msg.velocity,
                            'channel': msg.channel
                        })
        
        # Sort by start time
        self.notes.sort(key=lambda n: n['start'])
    
    def _draw_piano_roll(self):
        """Draw the piano roll visualization."""
        self.canvas.delete("all")
        
        if not self.notes:
            return
        
        # Calculate dimensions
        max_time = max(n['start'] + n['duration'] for n in self.notes)
        min_pitch = min(n['pitch'] for n in self.notes)
        max_pitch = max(n['pitch'] for n in self.notes)
        
        pitch_range = max_pitch - min_pitch + 1
        if pitch_range == 0:
            pitch_range = 1
        
        # Drawing parameters
        margin_left = 60
        margin_top = 20
        draw_width = self.canvas_width - margin_left - 20
        draw_height = self.canvas_height - margin_top - 40
        
        note_height = max(2, draw_height / pitch_range)
        time_scale = draw_width / max_time if max_time > 0 else 1
        
        # Draw grid lines (octaves)
        for pitch in range(min_pitch, max_pitch + 1):
            if pitch % 12 == 0:  # C notes
                y = margin_top + (max_pitch - pitch) * note_height
                self.canvas.create_line(
                    margin_left, y, self.canvas_width - 20, y,
                    fill='#333333', dash=(2, 2)
                )
        
        # Draw notes
        colors = ['#4a90e2', '#e24a4a', '#4ae24a', '#e2e24a']  # Channel colors
        
        for note in self.notes:
            x1 = margin_left + note['start'] * time_scale
            x2 = margin_left + (note['start'] + note['duration']) * time_scale
            y = margin_top + (max_pitch - note['pitch']) * note_height
            
            # Velocity affects brightness
            velocity_factor = note['velocity'] / 127.0
            color = colors[note['channel'] % len(colors)]
            
            # Draw note rectangle
            self.canvas.create_rectangle(
                x1, y, x2, y + note_height - 1,
                fill=color,
                outline='',
                tags='note'
            )
        
        # Draw piano keys on left
        for pitch in range(min_pitch, max_pitch + 1):
            y = margin_top + (max_pitch - pitch) * note_height
            
            # White vs black keys
            is_black = pitch % 12 in [1, 3, 6, 8, 10]
            key_color = '#2a2a2a' if is_black else '#e0e0e0'
            
            self.canvas.create_rectangle(
                10, y, margin_left - 5, y + note_height - 1,
                fill=key_color,
                outline='#555555'
            )
            
            # Label C notes
            if pitch % 12 == 0:
                octave = pitch // 12 - 1
                self.canvas.create_text(
                    35, y + note_height / 2,
                    text=f"C{octave}",
                    fill='#888888',
                    font=('TkDefaultFont', 7)
                )
        
        # Time markers at bottom
        for i in range(0, int(max_time) + 1, max(1, int(max_time / 10))):
            x = margin_left + i * time_scale
            self.canvas.create_line(x, margin_top, x, self.canvas_height - 30, fill='#2a2a2a')
            self.canvas.create_text(
                x, self.canvas_height - 20,
                text=f"{i}s",
                fill='#888888',
                font=('TkDefaultFont', 7)
            )