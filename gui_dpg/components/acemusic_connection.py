"""ACE-Music connection component for Dear PyGui UI.

Provides server connection management, song library browsing, and download functionality.
Uses Dear PyGui's proper patterns to avoid context errors and provides interactive song selection.
"""
import dearpygui.dearpygui as dpg
from gui_dpg.theme import COLORS, SPACING, get_color
from gui_dpg.components.styling import create_section_header, style_button
from gui_dpg.utils.ace_music_client import AceMusicClient
from gui_dpg.components.track_list import get_track_list


class AceMusicConnection:
    """Manages ACE-Music server connection and song library with interactive selection."""
    
    def __init__(self):
        self.client = None
        self.connected = False
        self.songs = []
        self.selected_song_index = -1
        self.tag_prefix = "ace"
        
    def create_widget(self):
        """Create the ACE-Music connection widget."""
        
        # Server connection section
        create_section_header("Server Connection", level=1)
        
        # URL input with test button
        with dpg.group(horizontal=True):
            dpg.add_input_text(tag=f"{self.tag_prefix}_url_input", 
                             default_value="http://192.168.1.64:23766/", 
                             width=-151,
                             hint="Enter ACE-Music server URL...")
            btn_test = f"{self.tag_prefix}_btn_test"
            dpg.add_button(label="Test Connection", tag=btn_test, width=145, 
                         callback=self._on_test_connection)
            style_button(btn_test, variant="primary")
        
        dpg.add_spacer(height=SPACING['sm'])
        
        # Status indicator - make it wrap and have enough height for multi-line messages
        self.status_tag = f"{self.tag_prefix}_status_text"
        dpg.add_text("Not connected", tag=self.status_tag, color=get_color('text_secondary'), wrap=-1)
        
        dpg.add_spacer(height=SPACING['lg'])
        
        # Song library section
        create_section_header("Song Library", level=2)
        
        # Controls (initially disabled)
        with dpg.group(horizontal=True):
            btn_refresh = f"{self.tag_prefix}_btn_refresh"
            dpg.add_button(label="Refresh Library", tag=btn_refresh, width=130,
                         callback=self._on_refresh_library, enabled=False)
            style_button(btn_refresh, variant="secondary")
            
            btn_download = f"{self.tag_prefix}_btn_download"
            dpg.add_button(label="Download Selected", tag=btn_download, width=140,
                         callback=self._on_download_selected, enabled=False)
            style_button(btn_download, variant="primary")
        
        dpg.add_spacer(height=SPACING['md'])
        
        # Interactive song selection using combo box
        self.song_combo_tag = f"{self.tag_prefix}_song_combo"
        dpg.add_combo(items=["Connect to server to load songs..."], 
                     tag=self.song_combo_tag,
                     width=-1,
                     callback=self._on_song_selected)
        
        # Song details display
        self.song_details_tag = f"{self.tag_prefix}_song_details"
        dpg.add_text("Select a song to view details", 
                   tag=self.song_details_tag,
                   color=get_color('text_disabled'),
                   wrap=-1)
    
    def _on_test_connection(self):
        """Handle Test Connection button click."""
        url = dpg.get_value(f"{self.tag_prefix}_url_input")
        
        if not url:
            self._safe_update_status("Please enter a server URL", "warning")
            return
        
        self._safe_update_status("Testing connection...", "info")
        
        try:
            # Test connection
            self.client = AceMusicClient(url)
            info = self.client.get_info()
            
            if info and info.get('readiness') == 'ready':
                self.connected = True
                self._safe_update_status(f"Connected to {url}", "success")
                
                # Enable controls and load songs
                self._enable_controls()
                self._load_songs_interactively()
            else:
                self.connected = False
                readiness = info.get('readiness', 'unknown') if info else 'no response'
                self._safe_update_status(f"Connection failed - server: {readiness}", "error")
                self._disable_controls()
                
        except Exception as e:
            self.connected = False
            self._safe_update_status(f"Connection error: {str(e)[:50]}...", "error")
            self._disable_controls()
    
    def _on_refresh_library(self):
        """Handle Refresh Library button click."""
        if not self.connected or not self.client:
            self._safe_update_status("Not connected to server", "warning")
            return
        
        self._load_songs_interactively()
    
    def _on_download_selected(self):
        """Handle Download Selected button click - fetch ABC and convert to MIDI for FM-1."""
        if self.selected_song_index < 0 or self.selected_song_index >= len(self.songs):
            self._safe_update_status("No song selected", "warning")
            return
        
        song = self.songs[self.selected_song_index]
        song_id = song.get('id')
        title = song.get('title', 'Unknown')
        
        if not song_id:
            self._safe_update_status("Selected song has no valid ID", "error")
            return
        
        self._safe_update_status(f"Importing '{title}' from ACE-Music...", "info")
        
        try:
            # Step 1: Fetch ABC notation from the server
            abc_text = self.client.get_abc(song_id)
            if not abc_text:
                self._safe_update_status(f"❌ No ABC notation available for '{title}'", "error")
                return
            
            # Step 2: Save ABC file to downloads directory
            from pathlib import Path
            import time
            
            downloads_dir = Path.home() / "Downloads" / "ace-fm1"
            downloads_dir.mkdir(parents=True, exist_ok=True)
            
            timestamp = int(time.time())
            safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
            abc_path = downloads_dir / f"{safe_title}_{timestamp}.abc"
            abc_path.write_text(abc_text, encoding='utf-8')
            
            # Step 3: Convert ABC to MIDI using the selected firmware
            from ace_fm1 import ABCParser, MIDIExporter
            
            # Get firmware selection from the main window's combo
            firmware_map = {
                "stock (2ch)": "stock",
                "felucca (1-4ch)": "felucca", 
                "optimist (1-4ch)": "optimist",
                "fm1open (1ch)": "fm1open"
            }
            
            try:
                firmware_label = dpg.get_value("combo_firmware")
                firmware = firmware_map.get(firmware_label, "felucca")
            except Exception:
                firmware = "felucca"
            
            parser = ABCParser(abc_text)
            notes = parser.extract_notes()
            tempo = parser.get_tempo()
            
            exporter = MIDIExporter(firmware)
            midi_file = downloads_dir / f"{safe_title}_{timestamp}.mid"
            midi_obj = exporter.create_midi(notes, tempo, title)
            exporter.save(midi_obj, midi_file)
            
            # Step 4: Add to track list for FM-1 playback
            try:
                track_list = get_track_list()
                with open(midi_file, 'rb') as f:
                    midi_bytes = f.read()
                track_index = track_list.add_track(name=title, midi_data=midi_bytes, midi_path=str(midi_file))
                print(f"✓ Added '{title}' to track list (index {track_index})")
            except Exception as e:
                print(f"⚠ Could not add to track list: {e}")
            
            # Step 5: Show success with full details
            file_size_kb = midi_file.stat().st_size / 1024
            success_msg = (
                f"✅ Imported '{title}' from ACE-Music\n"
                f"📁 ABC: {abc_path.name}\n"
                f"🎹 MIDI: {midi_file.name} ({file_size_kb:.1f} KB, {firmware})\n"
                f"💡 Added to track list - ready for FM-1 playback!"
            )
            self._safe_update_status(success_msg, "success")
            
            # Update song details panel
            if dpg.does_item_exist(self.song_details_tag):
                details_text = (
                    f"Title: {title}\n"
                    f"Status: Imported ✅\n"
                    f"ABC: {abc_path.name}\n"
                    f"MIDI: {midi_file.name}\n"
                    f"Firmware: {firmware}\n"
                    f"Location: {downloads_dir}"
                )
                dpg.set_value(self.song_details_tag, details_text)
                dpg.configure_item(self.song_details_tag, color=get_color('accent_success'))
                
        except Exception as e:
            self._safe_update_status(f"Import error: {str(e)[:80]}", "error")
            print(f"✗ Import error for {title}: {e}")
            import traceback
            traceback.print_exc()
    
    def _on_song_selected(self, sender, app_data):
        """Handle song selection from combo box."""
        try:
            # Find the selected song index based on the combo value
            selected_text = dpg.get_value(self.song_combo_tag)
            
            for i, song in enumerate(self.songs):
                # Create the same display format as in the combo
                title = song.get('title', 'Unknown Title')
                status = song.get('status', 'unknown')
                duration = song.get('seconds', 0)
                
                # Format duration as MM:SS
                minutes = int(duration // 60)
                seconds = int(duration % 60)
                duration_str = f"{minutes:02d}:{seconds:02d}"
                
                display_text = f"{i+1}. {title} ({status}, {duration_str})"
                
                if display_text == selected_text:
                    self.selected_song_index = i
                    self._update_song_details(song)
                    break
                    
        except Exception as e:
            print(f"[ACE-MUSIC] Error handling song selection: {e}")
    
    def _load_songs_interactively(self):
        """Load songs and populate interactive selection."""
        if not self.client:
            return
        
        try:
            self.songs = self.client.list_songs()
            self._populate_song_combo()
            
            if self.songs:
                self._safe_update_status(f"Loaded {len(self.songs)} songs", "success")
            else:
                self._safe_update_status("No songs available on server", "info")
                
        except Exception as e:
            self._safe_update_status(f"Error loading songs: {str(e)[:50]}...", "error")
            self.songs = []
            self._populate_song_combo()
    
    def _populate_song_combo(self):
        """Populate the song selection combo box with proper titles."""
        try:
            if not dpg.does_item_exist(self.song_combo_tag):
                return
            
            if self.songs:
                # Create display items with proper titles and metadata
                combo_items = []
                for i, song in enumerate(self.songs):
                    title = song.get('title', 'Unknown Title')
                    status = song.get('status', 'unknown')
                    duration = song.get('seconds', 0)
                    
                    # Format duration as MM:SS
                    minutes = int(duration // 60)
                    seconds = int(duration % 60)
                    duration_str = f"{minutes:02d}:{seconds:02d}"
                    
                    # Create informative display text
                    display_text = f"{i+1}. {title} ({status}, {duration_str})"
                    combo_items.append(display_text)
                
                dpg.configure_item(self.song_combo_tag, items=combo_items)
                
                # Reset selection and details
                self.selected_song_index = -1
                dpg.set_value(self.song_details_tag, "Select a song to view details")
                dpg.configure_item(self.song_details_tag, color=get_color('text_disabled'))
            else:
                dpg.configure_item(self.song_combo_tag, items=["No songs available"])
                dpg.set_value(self.song_details_tag, "Connect to server to load songs")
                dpg.configure_item(self.song_details_tag, color=get_color('text_disabled'))
                
        except Exception as e:
            print(f"[ACE-MUSIC] Error populating song combo: {e}")
    
    def _update_song_details(self, song):
        """Update the song details display with rich information."""
        try:
            if not dpg.does_item_exist(self.song_details_tag):
                return
            
            title = song.get('title', 'Unknown Title')
            status = song.get('status', 'unknown')
            duration = song.get('seconds', 0)
            workspace = song.get('workspace', 'default')
            song_id = song.get('id', 'unknown')
            
            # Format duration
            minutes = int(duration // 60)
            seconds = int(duration % 60)
            duration_str = f"{minutes:02d}:{seconds:02d}"
            
            # Create detailed information display
            details_text = (
                f"Title: {title}\n"
                f"Status: {status}\n"
                f"Duration: {duration_str}\n"
                f"Workspace: {workspace}\n"
                f"ID: {song_id[:8]}..."
            )
            
            dpg.set_value(self.song_details_tag, details_text)
            dpg.configure_item(self.song_details_tag, color=get_color('text_primary'))
            
        except Exception as e:
            print(f"[ACE-MUSIC] Error updating song details: {e}")
    
    def _enable_controls(self):
        """Enable the refresh and download buttons."""
        try:
            if dpg.does_item_exist(f"{self.tag_prefix}_btn_refresh"):
                dpg.configure_item(f"{self.tag_prefix}_btn_refresh", enabled=True)
            if dpg.does_item_exist(f"{self.tag_prefix}_btn_download"):
                dpg.configure_item(f"{self.tag_prefix}_btn_download", enabled=True)
        except Exception as e:
            print(f"[ACE-MUSIC] Error enabling controls: {e}")
    
    def _disable_controls(self):
        """Disable the refresh and download buttons."""
        try:
            if dpg.does_item_exist(f"{self.tag_prefix}_btn_refresh"):
                dpg.configure_item(f"{self.tag_prefix}_btn_refresh", enabled=False)
            if dpg.does_item_exist(f"{self.tag_prefix}_btn_download"):
                dpg.configure_item(f"{self.tag_prefix}_btn_download", enabled=False)
        except Exception as e:
            print(f"[ACE-MUSIC] Error disabling controls: {e}")
    
    def _safe_update_status(self, message: str, status_type: str = "info"):
        """Update status with comprehensive error handling."""
        color_map = {
            'info': get_color('text_secondary'),
            'success': get_color('accent_success'),
            'warning': get_color('accent_warning'),
            'error': get_color('accent_error'),
        }
        
        # Update UI if possible
        try:
            if hasattr(self, 'status_tag') and dpg.does_item_exist(self.status_tag):
                dpg.set_value(self.status_tag, message)
                dpg.configure_item(self.status_tag, color=color_map.get(status_type, get_color('text_secondary')))
        except Exception as e:
            print(f"[ACE-MUSIC] Failed to update status UI: {e}")
        
        # Always log for debugging
        print(f"[ACE-MUSIC] {message}")
    
    def select_song(self, index: int):
        """Select a song by index."""
        if -1 <= index < len(self.songs):
            self.selected_song_index = index
    
    def get_selected_song(self):
        """Get the currently selected song dictionary."""
        if 0 <= self.selected_song_index < len(self.songs):
            return self.songs[self.selected_song_index]
        return None


# Global instance for use throughout the application
_ace_connection_instance = None


def get_ace_connection() -> AceMusicConnection:
    """Get or create the global ACE-Music connection instance."""
    global _ace_connection_instance
    if _ace_connection_instance is None:
        _ace_connection_instance = AceMusicConnection()
    return _ace_connection_instance