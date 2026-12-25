"""ACE-Music connection component for Dear PyGui UI.

Provides server connection management, song library browsing, and download functionality.
Uses Dear PyGui's proper patterns to avoid context errors.
"""
import dearpygui.dearpygui as dpg
from gui_dpg.theme import COLORS, SPACING, get_color
from gui_dpg.components.styling import create_section_header, style_button
from gui_dpg.utils.ace_music_client import AceMusicClient


class AceMusicConnection:
    """Manages ACE-Music server connection and song library using DPG best practices."""
    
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
        
        # Status indicator - simple text that we can update safely
        self.status_tag = f"{self.tag_prefix}_status_text"
        dpg.add_text("Not connected", tag=self.status_tag, color=get_color('text_secondary'))
        
        dpg.add_spacer(height=SPACING['lg'])
        
        # Song library section - always present but initially empty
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
        
        # Song list area - simple text display for now
        self.song_list_tag = f"{self.tag_prefix}_song_list"
        dpg.add_text("Connect to server to load songs...", 
                   tag=self.song_list_tag,
                   color=get_color('text_disabled'))
    
    def _on_test_connection(self):
        """Handle Test Connection button click - simplified to avoid context issues."""
        url = dpg.get_value(f"{self.tag_prefix}_url_input")
        
        if not url:
            self._safe_update_status("Please enter a server URL", "warning")
            return
        
        self._safe_update_status("Testing connection...", "info")
        
        try:
            # Test connection (this is blocking but necessary)
            self.client = AceMusicClient(url)
            info = self.client.get_info()
            
            if info and info.get('readiness') == 'ready':
                self.connected = True
                self._safe_update_status(f"Connected to {url}", "success")
                
                # Enable controls and load songs
                self._enable_controls()
                self._load_songs_safely()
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
        
        self._load_songs_safely()
    
    def _on_download_selected(self):
        """Handle Download Selected button click."""
        if self.selected_song_index < 0 or self.selected_song_index >= len(self.songs):
            self._safe_update_status("No song selected for download", "warning")
            return
        
        song = self.songs[self.selected_song_index]
        song_id = song.get('id')
        
        if not song_id:
            self._safe_update_status("Selected song has no valid ID", "error")
            return
        
        # For now, just show what would be downloaded
        title = song.get('title', 'Unknown')
        self._safe_update_status(f"Would download: {title}", "info")
        print(f"✓ Download requested for: {title} (ID: {song_id})")
    
    def _load_songs_safely(self):
        """Load songs with proper error handling."""
        if not self.client:
            return
        
        try:
            self.songs = self.client.list_songs()
            self._update_song_display()
            
            if self.songs:
                self._safe_update_status(f"Loaded {len(self.songs)} songs", "success")
            else:
                self._safe_update_status("No songs available on server", "info")
                
        except Exception as e:
            self._safe_update_status(f"Error loading songs: {str(e)[:50]}...", "error")
            self.songs = []
            self._update_song_display()
    
    def _update_song_display(self):
        """Update the song list display safely."""
        try:
            if not dpg.does_item_exist(self.song_list_tag):
                return
                
            if self.songs:
                # Show first few songs as text (simple approach)
                song_text = f"Found {len(self.songs)} songs:\n"
                for i, song in enumerate(self.songs[:5]):  # Show first 5
                    title = song.get('title', 'Unknown')
                    status = song.get('status', 'unknown')
                    song_text += f"{i+1}. {title} ({status})\n"
                
                if len(self.songs) > 5:
                    song_text += f"... and {len(self.songs) - 5} more songs"
                    
                dpg.set_value(self.song_list_tag, song_text)
                dpg.configure_item(self.song_list_tag, color=get_color('text_primary'))
            else:
                dpg.set_value(self.song_list_tag, "No songs available on server")
                dpg.configure_item(self.song_list_tag, color=get_color('text_disabled'))
                
        except Exception as e:
            print(f"[ACE-MUSIC] Error updating song display: {e}")
    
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