#!/usr/bin/env python3
"""
ace-fm1 GUI: Configure MIDI routes and FM-1 settings for each track.

A desktop application for managing ACE-Music → FM-1 workflows with visual 
route configuration, per-track firmware settings, piano roll visualization,
and direct ACE-Music API integration.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import json
import threading
import time
from pathlib import Path
from typing import Dict, List, Any, Optional
import mido

# Import our core logic
import sys
sys.path.insert(0, str(Path(__file__).parent))
from ace_fm1 import ABCParser, MIDIExporter, FIRMWARE_PROFILES
from ace_music_client import AceMusicClient
from piano_roll import PianoRollWidget
from dark_theme import configure_dark_theme, DARK_THEME


class TrackConfig:
    """Configuration for a single track."""
    
    def __init__(self, name: str = "Track 1"):
        self.name = name
        self.abc_file: Optional[Path] = None
        self.midi_output: Optional[Path] = None
        self.firmware: str = "stock"
        self.channel: int = 1
        self.program: int = 0
        self.volume: int = 100
        self.pan: int = 64  # Center
        self.enabled: bool = True
        
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'abc_file': str(self.abc_file) if self.abc_file else None,
            'midi_output': str(self.midi_output) if self.midi_output else None,
            'firmware': self.firmware,
            'channel': self.channel,
            'program': self.program,
            'volume': self.volume,
            'pan': self.pan,
            'enabled': self.enabled
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TrackConfig':
        config = cls(data.get('name', 'Track 1'))
        config.abc_file = Path(data['abc_file']) if data.get('abc_file') else None
        config.midi_output = Path(data['midi_output']) if data.get('midi_output') else None
        config.firmware = data.get('firmware', 'stock')
        config.channel = data.get('channel', 1)
        config.program = data.get('program', 0)
        config.volume = data.get('volume', 100)
        config.pan = data.get('pan', 64)
        config.enabled = data.get('enabled', True)
        return config


class AceFM1GUI:
    """Main GUI application."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("ace-fm1 — ACE-Music to FM-1 Converter")
        self.root.geometry("1400x900")
        
        # Apply dark theme
        configure_dark_theme(self.root)
        
        # State
        self.tracks: List[TrackConfig] = [TrackConfig()]
        self.current_track_idx = 0
        self.config_file = Path.home() / ".ace-fm1-config.json"
        
        # ACE-Music client (configurable URL)
        self.ace_url = tk.StringVar(value="http://localhost:23765")
        self.ace_client = AceMusicClient(self.ace_url.get())
        self.ace_songs = []
        
        # Load saved config
        self.load_config()
        
        # Build UI
        self.build_ui()
        
        # Update track list
        self.update_track_list()
        self.update_track_controls()
    
    def build_ui(self):
        """Build the main UI."""
        # Main container with panes - dark themed
        paned = tk.PanedWindow(self.root, orient=tk.HORIZONTAL,
                              bg=DARK_THEME['bg'],
                              sashwidth=3,
                              sashrelief=tk.FLAT)
        paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left pane: Track list
        left_frame = ttk.Frame(paned, width=300)
        paned.add(left_frame, minsize=250)
        
        ttk.Label(left_frame, text="Tracks", font=('TkDefaultFont', 20, 'bold')).pack(pady=5)
        
        # Track listbox - dark themed with larger font
        self.track_listbox = tk.Listbox(left_frame, height=20,
                                       bg=DARK_THEME['bg_secondary'],
                                       fg=DARK_THEME['fg'],
                                       selectbackground=DARK_THEME['accent'],
                                       selectforeground='#e0e0e0',
                                       relief=tk.FLAT,
                                       borderwidth=1,
                                       font=('TkDefaultFont', 14))
        self.track_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.track_listbox.bind('<<ListboxSelect>>', self.on_track_select)
        
        # Track control buttons
        btn_frame = ttk.Frame(left_frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(btn_frame, text="+ Add", command=self.add_track).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="- Remove", command=self.remove_track).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Duplicate", command=self.duplicate_track).pack(side=tk.LEFT, padx=2)
        
        # Middle pane: Track configuration
        mid_frame = ttk.Frame(paned)
        paned.add(mid_frame, minsize=400)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(mid_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab 1: File & Output
        file_tab = ttk.Frame(self.notebook)
        self.notebook.add(file_tab, text="Files")
        self.build_file_tab(file_tab)
        
        # Tab 2: FM-1 Settings
        fm1_tab = ttk.Frame(self.notebook)
        self.notebook.add(fm1_tab, text="FM-1 Settings")
        self.build_fm1_tab(fm1_tab)
        
        # Tab 3: MIDI Monitor
        midi_tab = ttk.Frame(self.notebook)
        self.notebook.add(midi_tab, text="MIDI Monitor")
        self.build_midi_tab(midi_tab)
        
        # Tab 4: ACE-Music Connection
        ace_tab = ttk.Frame(self.notebook)
        self.notebook.add(ace_tab, text="ACE-Music")
        self.build_ace_tab(ace_tab)
        
        # Tab 5: Piano Roll
        piano_tab = ttk.Frame(self.notebook)
        self.notebook.add(piano_tab, text="Piano Roll")
        self.build_piano_roll_tab(piano_tab)
        
        # Right pane: Actions & Status
        right_frame = ttk.Frame(paned, width=250)
        paned.add(right_frame, minsize=200)
        
        ttk.Label(right_frame, text="Actions", font=('TkDefaultFont', 20, 'bold')).pack(pady=5)
        
        # Action buttons
        actions_frame = ttk.Frame(right_frame)
        actions_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(actions_frame, text="Convert All Tracks", command=self.convert_all).pack(fill=tk.X, pady=2)
        ttk.Button(actions_frame, text="Play Current Track", command=self.play_current).pack(fill=tk.X, pady=2)
        ttk.Button(actions_frame, text="Analyze Current", command=self.analyze_current).pack(fill=tk.X, pady=2)
        
        ttk.Separator(actions_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        ttk.Button(actions_frame, text="Save Config", command=self.save_config).pack(fill=tk.X, pady=2)
        ttk.Button(actions_frame, text="Load Config", command=self.load_config_dialog).pack(fill=tk.X, pady=2)
        
        # Status area
        ttk.Label(right_frame, text="Status", font=('TkDefaultFont', 20, 'bold')).pack(pady=(20, 5))
        
        self.status_text = tk.Text(right_frame, height=15, width=30, wrap=tk.WORD,
                                  bg=DARK_THEME['bg_secondary'],
                                  fg=DARK_THEME['fg'],
                                  insertbackground=DARK_THEME['fg'],
                                  relief=tk.FLAT,
                                  borderwidth=1,
                                  font=('TkDefaultFont', 14))
        self.status_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Menu bar
        self.build_menu()
    
    def build_menu(self):
        """Build menu bar."""
        menubar = tk.Menu(self.root,
                         bg=DARK_THEME['bg_secondary'],
                         fg=DARK_THEME['fg'],
                         activebackground=DARK_THEME['accent'],
                         activeforeground='#e0e0e0',
                         relief=tk.FLAT,
                         borderwidth=0)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0,
                           bg=DARK_THEME['bg_secondary'],
                           fg=DARK_THEME['fg'],
                           activebackground=DARK_THEME['accent'],
                           activeforeground='#e0e0e0')
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Save Config", command=self.save_config)
        file_menu.add_command(label="Load Config", command=self.load_config_dialog)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0,
                           bg=DARK_THEME['bg_secondary'],
                           fg=DARK_THEME['fg'],
                           activebackground=DARK_THEME['accent'],
                           activeforeground='#e0e0e0')
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
    
    def build_file_tab(self, parent):
        """Build file configuration tab."""
        # ABC File selection
        ttk.Label(parent, text="ABC Input File:", font=('TkDefaultFont', 14, 'bold')).pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        abc_frame = ttk.Frame(parent)
        abc_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.abc_path_var = tk.StringVar()
        ttk.Entry(abc_frame, textvariable=self.abc_path_var, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(abc_frame, text="Browse...", command=self.browse_abc).pack(side=tk.LEFT, padx=5)
        
        # MIDI Output selection
        ttk.Label(parent, text="MIDI Output File:", font=('TkDefaultFont', 14, 'bold')).pack(anchor=tk.W, padx=10, pady=(20, 5))
        
        midi_frame = ttk.Frame(parent)
        midi_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.midi_path_var = tk.StringVar()
        ttk.Entry(midi_frame, textvariable=self.midi_path_var, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(midi_frame, text="Browse...", command=self.browse_midi).pack(side=tk.LEFT, padx=5)
        
        # Quick actions
        ttk.Label(parent, text="Quick Actions:", font=('TkDefaultFont', 14, 'bold')).pack(anchor=tk.W, padx=10, pady=(20, 5))
        
        quick_frame = ttk.Frame(parent)
        quick_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(quick_frame, text="Export from ACE-Music...", command=self.export_from_ace).pack(side=tk.LEFT, padx=2)
        ttk.Button(quick_frame, text="Open in Default App", command=self.open_midi_file).pack(side=tk.LEFT, padx=2)
    
    def build_fm1_tab(self, parent):
        """Build FM-1 settings tab."""
        # Firmware selection
        ttk.Label(parent, text="Firmware Target:", font=('TkDefaultFont', 14, 'bold')).pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        self.firmware_var = tk.StringVar(value="stock")
        firmware_frame = ttk.Frame(parent)
        firmware_frame.pack(fill=tk.X, padx=10, pady=5)
        
        for fw_name in FIRMWARE_PROFILES.keys():
            ttk.Radiobutton(firmware_frame, text=fw_name, variable=self.firmware_var, 
                          value=fw_name, command=self.on_firmware_change).pack(side=tk.LEFT, padx=5)
        
        # Channel/Program settings
        settings_frame = ttk.LabelFrame(parent, text="MIDI Settings", padding=10)
        settings_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Channel
        ttk.Label(settings_frame, text="MIDI Channel:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.channel_var = tk.IntVar(value=1)
        channel_spin = ttk.Spinbox(settings_frame, from_=1, to=16, textvariable=self.channel_var, width=10)
        channel_spin.grid(row=0, column=1, sticky=tk.W, pady=5)
        
        # Program
        ttk.Label(settings_frame, text="Program Change:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.program_var = tk.IntVar(value=0)
        program_spin = ttk.Spinbox(settings_frame, from_=0, to=127, textvariable=self.program_var, width=10)
        program_spin.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        # Volume/Pan
        ttk.Label(settings_frame, text="Volume (0-127):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.volume_var = tk.IntVar(value=100)
        volume_scale = ttk.Scale(settings_frame, from_=0, to=127, variable=self.volume_var, orient=tk.HORIZONTAL, length=200)
        volume_scale.grid(row=2, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(settings_frame, text="Pan (0-127):").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.pan_var = tk.IntVar(value=64)
        pan_scale = ttk.Scale(settings_frame, from_=0, to=127, variable=self.pan_var, orient=tk.HORIZONTAL, length=200)
        pan_scale.grid(row=3, column=1, sticky=tk.W, pady=5)
        
        # Firmware info
        info_frame = ttk.LabelFrame(parent, text="Firmware Information", padding=10)
        info_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.firmware_info_text = tk.Text(info_frame, height=8, wrap=tk.WORD,
                                         bg=DARK_THEME['bg_secondary'],
                                         fg=DARK_THEME['fg'],
                                         insertbackground=DARK_THEME['fg'],
                                         relief=tk.FLAT,
                                         borderwidth=1,
                                         font=('TkDefaultFont', 14))
        self.firmware_info_text.pack(fill=tk.BOTH, expand=True)
        self.update_firmware_info()
    
    def build_midi_tab(self, parent):
        """Build MIDI monitor tab."""
        ttk.Label(parent, text="MIDI Output Ports:", font=('TkDefaultFont', 14, 'bold')).pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        # Port selection
        port_frame = ttk.Frame(parent)
        port_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.midi_port_var = tk.StringVar()
        self.port_combo = ttk.Combobox(port_frame, textvariable=self.midi_port_var, width=40)
        self.port_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(port_frame, text="Refresh", command=self.refresh_midi_ports).pack(side=tk.LEFT, padx=5)
        
        # Monitor controls
        control_frame = ttk.Frame(parent)
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.monitor_active = tk.BooleanVar(value=False)
        ttk.Checkbutton(control_frame, text="Enable MIDI Monitoring", variable=self.monitor_active).pack(side=tk.LEFT)
        ttk.Button(control_frame, text="Start Monitor", command=self.start_monitor).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Stop Monitor", command=self.stop_monitor).pack(side=tk.LEFT, padx=5)
        
        # MIDI log
        ttk.Label(parent, text="MIDI Activity Log:", font=('TkDefaultFont', 14, 'bold')).pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        log_frame = ttk.Frame(parent)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.midi_log = tk.Text(log_frame, height=20, wrap=tk.NONE,
                               bg=DARK_THEME['bg_secondary'],
                               fg=DARK_THEME['fg'],
                               insertbackground=DARK_THEME['fg'],
                               relief=tk.FLAT,
                               borderwidth=1,
                               font=('TkDefaultFont', 14))
        scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.midi_log.yview)
        self.midi_log.configure(yscrollcommand=scrollbar.set)
        
        self.midi_log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Initialize ports
        self.refresh_midi_ports()
    
    def build_ace_tab(self, parent):
        """Build ACE-Music connection tab."""
        # Connection settings
        conn_frame = ttk.LabelFrame(parent, text="ACE-Music Connection", padding=10)
        conn_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(conn_frame, text="Server URL:").grid(row=0, column=0, sticky=tk.W, pady=5)
        url_entry = ttk.Entry(conn_frame, textvariable=self.ace_url, width=40)
        url_entry.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Button(conn_frame, text="Test Connection", command=self.test_ace_connection).grid(row=0, column=2, padx=5)
        ttk.Button(conn_frame, text="Refresh Library", command=self.refresh_ace_library).grid(row=0, column=3, padx=5)
        
        # Connection status
        self.ace_status_var = tk.StringVar(value="Not connected")
        ttk.Label(conn_frame, textvariable=self.ace_status_var, foreground='gray').grid(row=1, column=0, columnspan=4, sticky=tk.W, pady=5)
        
        # Song library
        lib_frame = ttk.LabelFrame(parent, text="Song Library", padding=10)
        lib_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Song list - dark themed with larger font
        self.ace_song_listbox = tk.Listbox(lib_frame, height=15,
                                          bg=DARK_THEME['bg_secondary'],
                                          fg=DARK_THEME['fg'],
                                          selectbackground=DARK_THEME['accent'],
                                          selectforeground='#e0e0e0',
                                          relief=tk.FLAT,
                                          borderwidth=1,
                                          font=('TkDefaultFont', 14))
        self.ace_song_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(lib_frame, orient=tk.VERTICAL, command=self.ace_song_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.ace_song_listbox.configure(yscrollcommand=scrollbar.set)
        
        # Action buttons
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(btn_frame, text="Download MIDI", command=self.download_ace_midi).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Load to Current Track", command=self.load_ace_song_to_track).pack(side=tk.LEFT, padx=2)
    
    def build_piano_roll_tab(self, parent):
        """Build piano roll visualization tab."""
        # Piano roll widget
        self.piano_roll = PianoRollWidget(parent)
        self.piano_roll.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Control buttons
        ctrl_frame = ttk.Frame(parent)
        ctrl_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(ctrl_frame, text="Load MIDI File...", command=self.load_piano_roll_file).pack(side=tk.LEFT, padx=2)
        ttk.Button(ctrl_frame, text="Reload", command=self.reload_piano_roll).pack(side=tk.LEFT, padx=2)
    
    def test_ace_connection(self):
        """Test connection to ACE-Music service."""
        url = self.ace_url.get()
        self.ace_client = AceMusicClient(url)
        
        def check():
            try:
                if self.ace_client.test_connection():
                    self.root.after(0, lambda: self.ace_status_var.set("✓ Connected"))
                    self.root.after(0, lambda: self.refresh_ace_library())
                else:
                    self.root.after(0, lambda: self.ace_status_var.set("✗ Service not ready"))
            except Exception as e:
                self.root.after(0, lambda: self.ace_status_var.set(f"✗ Error: {e}"))
        
        threading.Thread(target=check, daemon=True).start()
    
    def refresh_ace_library(self):
        """Refresh song library from ACE-Music."""
        def fetch():
            try:
                # Show loading state
                self.root.after(0, lambda: self.ace_status_var.set("⋯ Loading songs..."))
                
                songs = self.ace_client.list_songs()
                self.ace_songs = songs
                
                def update():
                    self.ace_song_listbox.delete(0, tk.END)
                    if not songs:
                        # Empty library - show message
                        self.ace_song_listbox.insert(tk.END, "No songs available")
                        self.ace_status_var.set("✓ Connected (library empty)")
                        return
                    
                    for song in songs:
                        status = "✓" if song.get('status') == 'complete' else "⋯"
                        title = song.get('caption', 'Untitled')[:50]
                        duration = song.get('duration', 0)
                        self.ace_song_listbox.insert(tk.END, f"{status} {title} ({duration}s)")
                    
                    self.ace_status_var.set(f"✓ Connected ({len(songs)} songs)")
                
                self.root.after(0, update)
            except Exception as e:
                error_msg = str(e)
                # Provide more helpful error messages
                if "Connection refused" in error_msg or "Failed to establish" in error_msg:
                    error_msg = "Cannot connect to server. Check URL and ensure ACE-Music is running."
                elif "timeout" in error_msg.lower():
                    error_msg = "Request timed out. Server may be overloaded."
                elif "404" in error_msg:
                    error_msg = "API endpoint not found. Check ACE-Music version compatibility."
                
                self.root.after(0, lambda: self.ace_status_var.set(f"✗ Error: {error_msg}"))
        
        threading.Thread(target=fetch, daemon=True).start()
    
    def download_ace_midi(self):
        """Download MIDI for selected song."""
        selection = self.ace_song_listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a song from the library")
            return
        
        song_idx = selection[0]
        if song_idx >= len(self.ace_songs):
            return
        
        song = self.ace_songs[song_idx]
        song_id = song.get('id')
        
        # Ask for output path
        filename = filedialog.asksaveasfilename(
            title="Save MIDI As",
            defaultextension=".mid",
            filetypes=[("MIDI files", "*.mid"), ("All files", "*.*")]
        )
        
        if filename:
            output_path = Path(filename)
            
            def download():
                try:
                    # Request MIDI export
                    self.ace_client.export_midi(song_id)
                    time.sleep(2)  # Wait for processing
                    
                    # Download
                    if self.ace_client.download_midi(song_id, output_path):
                        self.root.after(0, lambda: messagebox.showinfo("Success", f"MIDI downloaded to {output_path}"))
                        self.root.after(0, lambda: self.piano_roll.load_midi(output_path))
                    else:
                        self.root.after(0, lambda: messagebox.showerror("Error", "Failed to download MIDI"))
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("Error", str(e)))
            
            threading.Thread(target=download, daemon=True).start()
    
    def load_ace_song_to_track(self):
        """Load selected ACE-Music song to current track."""
        selection = self.ace_song_listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a song from the library")
            return
        
        song_idx = selection[0]
        if song_idx >= len(self.ace_songs):
            return
        
        song = self.ace_songs[song_idx]
        track = self.tracks[self.current_track_idx]
        
        # Update track with song info
        track.name = song.get('caption', f"Track {self.current_track_idx + 1}")[:30]
        self.update_track_list()
        self.log_status(f"Loaded '{track.name}' from ACE-Music")
    
    def load_piano_roll_file(self):
        """Load MIDI file for piano roll display."""
        filename = filedialog.askopenfilename(
            title="Select MIDI File",
            filetypes=[("MIDI files", "*.mid *.midi"), ("All files", "*.*")]
        )
        if filename:
            self.piano_roll.load_midi(filename)
    
    def reload_piano_roll(self):
        """Reload current piano roll file."""
        track = self.tracks[self.current_track_idx]
        if track.midi_output and track.midi_output.exists():
            self.piano_roll.load_midi(track.midi_output)
    
    def update_track_list(self):
        """Update the track listbox."""
        self.track_listbox.delete(0, tk.END)
        for track in self.tracks:
            status = "✓" if track.enabled else "✗"
            self.track_listbox.insert(tk.END, f"{status} {track.name}")
        
        if self.tracks:
            self.track_listbox.selection_set(self.current_track_idx)
    
    def update_track_controls(self):
        """Update track control widgets from current track."""
        if not self.tracks:
            return
        
        track = self.tracks[self.current_track_idx]
        
        # Update file paths
        self.abc_path_var.set(str(track.abc_file) if track.abc_file else "")
        self.midi_path_var.set(str(track.midi_output) if track.midi_output else "")
        
        # Update FM-1 settings
        self.firmware_var.set(track.firmware)
        self.channel_var.set(track.channel)
        self.program_var.set(track.program)
        self.volume_var.set(track.volume)
        self.pan_var.set(track.pan)
        
        self.update_firmware_info()
    
    def on_track_select(self, event):
        """Handle track selection change."""
        selection = self.track_listbox.curselection()
        if selection:
            self.current_track_idx = selection[0]
            self.update_track_controls()
    
    def add_track(self):
        """Add a new track."""
        track_num = len(self.tracks) + 1
        self.tracks.append(TrackConfig(f"Track {track_num}"))
        self.update_track_list()
        self.log_status(f"Added Track {track_num}")
    
    def remove_track(self):
        """Remove current track."""
        if len(self.tracks) <= 1:
            messagebox.showwarning("Cannot Remove", "Cannot remove the last track")
            return
        
        del self.tracks[self.current_track_idx]
        self.current_track_idx = max(0, self.current_track_idx - 1)
        self.update_track_list()
        self.update_track_controls()
        self.log_status("Removed track")
    
    def duplicate_track(self):
        """Duplicate current track."""
        if not self.tracks:
            return
        
        source = self.tracks[self.current_track_idx]
        new_track = TrackConfig.from_dict(source.to_dict())
        new_track.name = f"{source.name} (copy)"
        
        self.tracks.insert(self.current_track_idx + 1, new_track)
        self.current_track_idx += 1
        self.update_track_list()
        self.update_track_controls()
        self.log_status(f"Duplicated {source.name}")
    
    def browse_abc(self):
        """Browse for ABC file."""
        filename = filedialog.askopenfilename(
            title="Select ABC File",
            filetypes=[("ABC files", "*.abc"), ("All files", "*.*")]
        )
        if filename:
            self.abc_path_var.set(filename)
            self.tracks[self.current_track_idx].abc_file = Path(filename)
    
    def browse_midi(self):
        """Browse for MIDI output file."""
        filename = filedialog.asksaveasfilename(
            title="Save MIDI As",
            defaultextension=".mid",
            filetypes=[("MIDI files", "*.mid"), ("All files", "*.*")]
        )
        if filename:
            self.midi_path_var.set(filename)
            self.tracks[self.current_track_idx].midi_output = Path(filename)
    
    def on_firmware_change(self):
        """Handle firmware selection change."""
        self.update_firmware_info()
    
    def update_firmware_info(self):
        """Update firmware information display."""
        fw_name = self.firmware_var.get()
        if fw_name not in FIRMWARE_PROFILES:
            return
        
        profile = FIRMWARE_PROFILES[fw_name]
        
        info_text = f"Firmware: {fw_name}\n\n"
        info_text += f"Channels: {profile.get('channel') or profile.get('channels', [1])}\n"
        info_text += f"Program Change: {'Yes' if profile.get('program_change') else 'No'}\n"
        info_text += f"Pitch Bend: {'Yes' if profile.get('pitch_bend') else 'No'}\n"
        info_text += f"Song Position: {'Yes' if profile.get('song_position') else 'No'}\n"
        info_text += f"Tempo Tracking: {'Yes' if profile.get('tempo_tracking') else 'No'}\n"
        
        self.firmware_info_text.delete(1.0, tk.END)
        self.firmware_info_text.insert(1.0, info_text)
    
    def refresh_midi_ports(self):
        """Refresh available MIDI output ports."""
        ports = mido.get_output_names()
        self.port_combo['values'] = ports
        if ports and not self.midi_port_var.get():
            self.midi_port_var.set(ports[0])
    
    def start_monitor(self):
        """Start MIDI monitoring."""
        if not self.monitor_active.get():
            self.monitor_active.set(True)
            self.log_midi("MIDI monitor started")
    
    def stop_monitor(self):
        """Stop MIDI monitoring."""
        self.monitor_active.set(False)
        self.log_midi("MIDI monitor stopped")
    
    def log_midi(self, message: str):
        """Log MIDI activity."""
        timestamp = time.strftime("%H:%M:%S")
        self.midi_log.insert(tk.END, f"[{timestamp}] {message}\n")
        self.midi_log.see(tk.END)
    
    def log_status(self, message: str):
        """Log status message."""
        timestamp = time.strftime("%H:%M:%S")
        self.status_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.status_text.see(tk.END)
    
    def convert_all(self):
        """Convert all enabled tracks."""
        from ace_fm1 import convert_abc_to_midi
        
        converted = 0
        for i, track in enumerate(self.tracks):
            if not track.enabled or not track.abc_file:
                continue
            
            try:
                output = track.midi_output or track.abc_file.with_suffix('.mid')
                convert_abc_to_midi(track.abc_file, track.firmware, output)
                converted += 1
                self.log_status(f"✓ Converted {track.name}")
            except Exception as e:
                self.log_status(f"✗ Failed {track.name}: {e}")
        
        messagebox.showinfo("Conversion Complete", f"Converted {converted} track(s)")
    
    def play_current(self):
        """Play current track's MIDI file."""
        track = self.tracks[self.current_track_idx]
        if not track.midi_output or not track.midi_output.exists():
            messagebox.showwarning("No MIDI File", "Please convert the track first")
            return
        
        # TODO: Implement playback
        self.log_status(f"Playing {track.name}...")
    
    def analyze_current(self):
        """Analyze current track's MIDI file."""
        track = self.tracks[self.current_track_idx]
        if not track.midi_output or not track.midi_output.exists():
            messagebox.showwarning("No MIDI File", "Please convert the track first")
            return
        
        from ace_fm1 import MIDIPlayer
        player = MIDIPlayer()
        player.analyze(track.midi_output)
        self.log_status(f"Analyzed {track.name}")
    
    def export_from_ace(self):
        """Export ABC from ACE-Music service."""
        # TODO: Implement ACE-Music integration dialog
        messagebox.showinfo("Coming Soon", "ACE-Music integration will be added in a future version")
    
    def open_midi_file(self):
        """Open MIDI file in default application."""
        track = self.tracks[self.current_track_idx]
        if track.midi_output and track.midi_output.exists():
            import subprocess
            import platform
            
            if platform.system() == 'Darwin':  # macOS
                subprocess.run(['open', str(track.midi_output)])
            elif platform.system() == 'Windows':
                subprocess.run(['start', str(track.midi_output)], shell=True)
            else:  # Linux
                subprocess.run(['xdg-open', str(track.midi_output)])
    
    def save_config(self):
        """Save configuration to file."""
        config_data = {
            'tracks': [track.to_dict() for track in self.tracks],
            'current_track': self.current_track_idx
        }
        
        with open(self.config_file, 'w') as f:
            json.dump(config_data, f, indent=2)
        
        self.log_status(f"Configuration saved to {self.config_file}")
    
    def load_config(self):
        """Load configuration from file."""
        if not self.config_file.exists():
            return
        
        try:
            with open(self.config_file, 'r') as f:
                config_data = json.load(f)
            
            self.tracks = [TrackConfig.from_dict(t) for t in config_data.get('tracks', [])]
            self.current_track_idx = config_data.get('current_track', 0)
            
            if not self.tracks:
                self.tracks = [TrackConfig()]
        except Exception as e:
            print(f"Error loading config: {e}")
    
    def load_config_dialog(self):
        """Load configuration from file (dialog)."""
        filename = filedialog.askopenfilename(
            title="Load Configuration",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            self.config_file = Path(filename)
            self.load_config()
            self.update_track_list()
            self.update_track_controls()
            self.log_status(f"Loaded configuration from {filename}")
    
    def show_about(self):
        """Show about dialog."""
        messagebox.showinfo(
            "About ace-fm1",
            "ace-fm1 v0.1\n\n"
            "Convert ACE-Music ABC exports to MIDI for FM-1 firmwares.\n\n"
            "Features:\n"
            "• Multi-track configuration\n"
            "• Firmware-specific MIDI routing\n"
            "• Per-track channel/program settings\n"
            "• MIDI monitoring\n\n"
            "Part of the Zynthian-rs ecosystem."
        )
    
    def run(self):
        """Start the GUI main loop."""
        self.root.mainloop()


def main():
    app = AceFM1GUI()
    app.run()


if __name__ == '__main__':
    main()