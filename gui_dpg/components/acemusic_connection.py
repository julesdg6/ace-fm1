"""ACE-Music connection component for Dear PyGui UI.

Provides server connection management, song library browsing, and download functionality.
Integrates with existing ace_music_client.py backend and loading indicators.
"""
import dearpygui.dearpygui as dpg
from gui_dpg.theme import COLORS, SPACING, get_color
from gui_dpg.components.styling import create_section_header, style_button, create_status_indicator
from gui_dpg.components.loading_indicators import get_loading_indicators
from gui_dpg.utils.ace_music_client import AceMusicClient


class AceMusicConnection:
    """Manages ACE-Music server connection and song library."""
    
    def __init__(self):
        self.client = None  # AceMusicClient instance
        self.connected = False
        self.songs = []  # List of song dictionaries from API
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
        
        # Status indicator with tag for updates
        self.status_tag = f"{self.tag_prefix}_status_text"
        dpg.add_text("Not connected", tag=self.status_tag, color=get_color('text_secondary'))
        
        dpg.add_spacer(height=SPACING['lg'])
        
        # Song library section (initially hidden until connected)
        self.library_section_tag = f"{self.tag_prefix}_library_section"
        with dpg.group(tag=self.library_section_tag, show=False):
            create_section_header("Song Library", level=2)
            
            # Refresh and download buttons
            with dpg.group(horizontal=True):
                btn_refresh = f"{self.tag_prefix}_btn_refresh"
                dpg.add_button(label="Refresh Library", tag=btn_refresh, width=130,
                             callback=self._on_refresh_library)
                style_button(btn_refresh, variant="secondary")
                
                btn_download = f"{self.tag_prefix}_btn_download"
                dpg.add_button(label="Download Selected", tag=btn_download, width=140,
                             callback=self._on_download_selected)
                style_button(btn_download, variant="primary")
            
            dpg.add_spacer(height=SPACING['md'])
            
            # Song list container
            with dpg.child_window(tag=f"{self.tag_prefix}_song_list", height=-61):
                dpg.add_text("Connect to load songs...", 
                           tag=f"{self.tag_prefix}_empty_message",
                           color=get_color('text_disabled'))
    
    def _on_test_connection(self):
        """Handle Test Connection button click."""
        url = dpg.get_value(f"{self.tag_prefix}_url_input")
        
        if not url:
            self._update_status("Please enter a server URL", "warning")
            return
        
        # Update status to testing
        self._update_status("Testing connection...", "info")
        
        try:
            # Create client and test connection
            self.client = AceMusicClient(url)
            info = self.client.get_info()
            
            # Check if server is ready (field is 'readiness' with value 'ready')
            if info and info.get('readiness') == 'ready':
                self.connected = True
                self._update_status(f"Connected to {url}", "success")
                
                # Show library section and load songs (with error handling for DPG context)
                try:
                    if dpg.does_item_exist(self.library_section_tag):
                        dpg.configure_item(self.library_section_tag, show=True)
                    self._load_songs()
                except Exception as dpg_error:
                    print(f"[ACE-MUSIC] UI update error (connection still successful): {dpg_error}")
                    # Connection is still valid even if UI update fails
                    self._load_songs()  # Try to load songs anyway
                    
            else:
                self.connected = False
                readiness = info.get('readiness', 'unknown') if info else 'no response'
                self._update_status(f"Connection failed - server readiness: {readiness}", "error")
                try:
                    if dpg.does_item_exist(self.library_section_tag):
                        dpg.configure_item(self.library_section_tag, show=False)
                except Exception:
                    pass  # Ignore UI errors for failed connections
                
        except Exception as e:
            self.connected = False
            self._update_status(f"Connection error: {str(e)}", "error")
            try:
                if dpg.does_item_exist(self.library_section_tag):
                    dpg.configure_item(self.library_section_tag, show=False)
            except Exception:
                pass  # Ignore UI cleanup errors
    
    def _on_refresh_library(self):
        """Handle Refresh Library button click."""
        if not self.connected or not self.client:
            self._update_status("Not connected to server", "warning")
            return
        
        self._load_songs()
    
    def _on_download_selected(self):
        """Handle Download Selected button click."""
        if self.selected_song_index < 0 or self.selected_song_index >= len(self.songs):
            self._update_status("No song selected for download", "warning")
            return
        
        song = self.songs[self.selected_song_index]
        song_id = song.get('id')
        
        if not song_id:
            self._update_status("Selected song has no valid ID", "error")
            return
        
        # TODO: Implement actual download logic using client.download_midi()
        # For now, just show success message
        self._update_status(f"Downloading '{song.get('title', 'Unknown')}'...", "info")
        
        # Simulate download (replace with real implementation later)
        print(f"✓ Would download song: {song.get('title')} (ID: {song_id})")
    
    def _load_songs(self):
        """Load songs from ACE-Music server with loading indicator."""
        if not self.client:
            return
        
        # Show loading overlay
        indicators = get_loading_indicators()
        overlay_tag = "ace_loading_overlay"
        indicators.create_loading_overlay(overlay_tag, "Loading song library...")
        indicators.show_loading(overlay_tag)
        
        try:
            # Use the fixed API endpoint (/api/sessions)
            self.songs = self.client.list_songs()
            
            # Update display
            self._render_song_list()
            
            if self.songs:
                self._update_status(f"Loaded {len(self.songs)} songs", "success")
            else:
                self._update_status("No songs available on server", "info")
                
        except Exception as e:
            self._update_status(f"Error loading songs: {str(e)}", "error")
            self.songs = []
            self._render_song_list()
        finally:
            # Always hide loading overlay
            indicators.hide_loading(overlay_tag)
    
    def _render_song_list(self):
        """Render the song list in the UI."""
        # Clear existing items (in real implementation, this would be more sophisticated)
        # For now, we'll rely on the initial render and updates
        
        empty_tag = f"{self.tag_prefix}_empty_message"
        if dpg.does_item_exist(empty_tag):
            if self.songs:
                dpg.configure_item(empty_tag, show=False)
            else:
                dpg.configure_item(empty_tag, show=True)
        
        # Note: In a production implementation, you'd dynamically add/remove song items
        # This is a simplified version that shows the count
        if self.songs and dpg.does_item_exist(f"{self.tag_prefix}_song_count"):
            dpg.set_value(f"{self.tag_prefix}_song_count", f"{len(self.songs)} songs loaded")
    
    def _update_status(self, message: str, status_type: str = "info"):
        """Update the connection status indicator in the UI.
        
        Args:
            message: Status message to display
            status_type: Type of status ('info', 'success', 'warning', 'error')
        """
        color_map = {
            'info': get_color('text_secondary'),
            'success': get_color('accent_success'),
            'warning': get_color('accent_warning'),
            'error': get_color('accent_error'),
        }
        
        # Update the actual UI element if it exists
        try:
            if hasattr(self, 'status_tag') and dpg.does_item_exist(self.status_tag):
                dpg.set_value(self.status_tag, message)
                dpg.configure_item(self.status_tag, color=color_map.get(status_type, get_color('text_secondary')))
        except Exception as e:
            print(f"[ACE-MUSIC] Failed to update status UI: {e}")
        
        # Also print for debugging
        print(f"[ACE-MUSIC] {message}")
    
    def select_song(self, index: int):
        """Select a song by index.
        
        Args:
            index: Song index to select (-1 for none)
        """
        if -1 <= index < len(self.songs):
            self.selected_song_index = index
    
    def get_selected_song(self):
        """Get the currently selected song dictionary.
        
        Returns:
            Song dictionary or None if no selection
        """
        if 0 <= self.selected_song_index < len(self.songs):
            return self.songs[self.selected_song_index]
        return None


# Global instance for use throughout the application
_ace_connection_instance = None


def get_ace_connection() -> AceMusicConnection:
    """Get or create the global ACE-Music connection instance.
    
    Returns:
        AceMusicConnection instance (singleton pattern)
    """
    global _ace_connection_instance
    if _ace_connection_instance is None:
        _ace_connection_instance = AceMusicConnection()
    return _ace_connection_instance