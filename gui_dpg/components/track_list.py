"""Track list component for ACE-FM1 Dear PyGui UI.

Provides track management functionality including add, remove, duplicate,
and selection operations with GPU-accelerated rendering.
"""
import dearpygui.dearpygui as dpg
from gui_dpg.theme import COLORS, SPACING, get_color
from gui_dpg.components.styling import create_section_header, style_button


class TrackList:
    """Manages the track list display and operations."""
    
    def __init__(self):
        self.tracks = []  # List of track dictionaries
        self.selected_index = -1  # Currently selected track index
        self.tag_prefix = "track"
        
    def create_widget(self, parent_tag: str = None):
        """Create the track list widget.
        
        Args:
            parent_tag: Optional parent container tag (not used in current implementation)
        """
        # Track list header with styled section header
        create_section_header("Track List", level=1)
        
        # Track list container - scrollable area for tracks
        with dpg.child_window(tag=f"{self.tag_prefix}_list_container", height=-81):
            # Empty state message
            if not self.tracks:
                dpg.add_text("No tracks loaded. Add a track to begin.", 
                           tag=f"{self.tag_prefix}_empty_message",
                           color=get_color('text_disabled'))
            else:
                self._render_tracks()
        
        # Control buttons at bottom with callbacks
        dpg.add_separator()
        with dpg.group(horizontal=True):
            btn_add = f"{self.tag_prefix}_btn_add"
            dpg.add_button(label="+ Add", tag=btn_add, width=70, callback=self._on_add_click)
            style_button(btn_add, variant="primary")
            
            btn_remove = f"{self.tag_prefix}_btn_remove"
            dpg.add_button(label="- Remove", tag=btn_remove, width=85, callback=self._on_remove_click)
            style_button(btn_remove, variant="error")
            
            btn_duplicate = f"{self.tag_prefix}_btn_duplicate"
            dpg.add_button(label="⧉ Duplicate", tag=btn_duplicate, width=100, callback=self._on_duplicate_click)
            style_button(btn_duplicate, variant="secondary")
        
        # Status bar showing selection info
        dpg.add_spacer(height=SPACING['sm'])
        with dpg.group(horizontal=True):
            dpg.add_text("Selected:", color=get_color('text_secondary'))
            dpg.add_text("None", tag=f"{self.tag_prefix}_selection_status", 
                        color=get_color('accent_primary'))
    
    def _render_tracks(self):
        """Render all tracks in the list."""
        for i, track in enumerate(self.tracks):
            # Each track is a selectable button-like element
            track_tag = f"{self.tag_prefix}_item_{i}"
            
            # Determine if this track is selected
            is_selected = (i == self.selected_index)
            
            # Create clickable track item using selectable node or button
            # For now, using text with color indication; can be enhanced with custom widgets
            label = track.get('name', f'Track {i+1}')
            status = track.get('status', 'ready')
            
            # Color code based on status and selection
            if is_selected:
                color = get_color('accent_primary')
            elif status == 'converting':
                color = get_color('accent_warning')
            elif status == 'error':
                color = get_color('accent_error')
            else:
                color = get_color('text_primary')
            
            # Add track item (in real implementation, this would be clickable)
            dpg.add_text(f"{label} [{status}]", tag=track_tag, color=color)
            
            # Add separator between tracks except after last one
            if i < len(self.tracks) - 1:
                dpg.add_separator()
    
    def add_track(self, name: str = None, midi_data: bytes = None, midi_path: str = None):
        """Add a new track to the list.
        
        Args:
            name: Optional track name (defaults to 'Track N')
            midi_data: Optional MIDI file data
            midi_path: Optional path to MIDI file on disk
            
        Returns:
            Index of added track
        """
        if name is None:
            name = f'Track {len(self.tracks) + 1}'
        
        track = {
            'name': name,
            'midi_data': midi_data,
            'midi_path': midi_path,
            'status': 'ready',
            'index': len(self.tracks)
        }
        
        self.tracks.append(track)
        self.selected_index = len(self.tracks) - 1
        
        # Refresh the display
        self._refresh_display()
        
        return len(self.tracks) - 1
    
    def remove_selected(self):
        """Remove the currently selected track."""
        if self.selected_index < 0 or self.selected_index >= len(self.tracks):
            return False
        
        del self.tracks[self.selected_index]
        
        # Adjust selection index
        if self.selected_index >= len(self.tracks):
            self.selected_index = len(self.tracks) - 1
        
        self._refresh_display()
        return True
    
    def duplicate_selected(self):
        """Duplicate the currently selected track."""
        if self.selected_index < 0 or self.selected_index >= len(self.tracks):
            return False
        
        original = self.tracks[self.selected_index]
        duplicate = original.copy()
        duplicate['name'] = f"{original['name']} (Copy)"
        duplicate['index'] = len(self.tracks)
        
        self.tracks.append(duplicate)
        self.selected_index = len(self.tracks) - 1
        
        self._refresh_display()
        return True
    
    def select_track(self, index: int):
        """Select a track by index.
        
        Args:
            index: Track index to select (-1 for none)
        """
        if -1 <= index < len(self.tracks):
            self.selected_index = index
            self._update_selection_status()
    
    def get_selected_track(self):
        """Get the currently selected track dictionary.
        
        Returns:
            Track dictionary or None if no selection
        """
        if 0 <= self.selected_index < len(self.tracks):
            return self.tracks[self.selected_index]
        return None
    
    def _update_selection_status(self):
        """Update the selection status display."""
        selected = self.get_selected_track()
        status_tag = f"{self.tag_prefix}_selection_status"
        
        if selected:
            dpg.set_value(status_tag, selected['name'])
        else:
            dpg.set_value(status_tag, "None")
    
    def _refresh_display(self):
        """Refresh the entire track list display by rebuilding items."""
        container_tag = f"{self.tag_prefix}_list_container"
        
        if not dpg.does_item_exist(container_tag):
            return
        
        # Delete all existing children in the container
        children = dpg.get_item_children(container_tag, 1)  # slot 1 = children
        if children:
            for child in children:
                if dpg.does_item_exist(child):
                    dpg.delete_item(child)
        
        # Re-render tracks or show empty message
        if not self.tracks:
            dpg.add_text("No tracks loaded. Import from ACE-Music to begin.", 
                       tag=f"{self.tag_prefix}_empty_message",
                       color=get_color('text_disabled'),
                       parent=container_tag)
        else:
            # Render each track as a clickable button that selects it
            for i, track in enumerate(self.tracks):
                label = track.get('name', f'Track {i+1}')
                status = track.get('status', 'ready')
                
                is_selected = (i == self.selected_index)
                
                if is_selected:
                    color = get_color('accent_primary')
                elif status == 'error':
                    color = get_color('accent_error')
                else:
                    color = get_color('text_primary')
                
                # Use a small button as the clickable track item
                btn_tag = f"{self.tag_prefix}_btn_{i}"
                dpg.add_button(
                    label=label,
                    tag=btn_tag,
                    width=-1,
                    parent=container_tag,
                    callback=lambda sender, app_data, idx=i: self._on_track_clicked(idx)
                )
                
                if i < len(self.tracks) - 1:
                    dpg.add_separator(parent=container_tag)
        
        # Update selection status text
        self._update_selection_status()
    
    # Callback methods for button clicks
    def _on_track_clicked(self, index: int):
        """Handle click on a track item — select it and refresh display."""
        self.selected_index = index
        self._refresh_display()
        print(f"✓ Selected track {index}: {self.tracks[index]['name']}")
    
    def _on_add_click(self):
        """Handle Add button click."""
        self.add_track()
        print(f"✓ Added new track (total: {len(self.tracks)})")
    
    def _on_remove_click(self):
        """Handle Remove button click."""
        if self.remove_selected():
            print("✓ Removed selected track")
        else:
            print("⚠ No track selected to remove")
    
    def _on_duplicate_click(self):
        """Handle Duplicate button click."""
        if self.duplicate_selected():
            print("✓ Duplicated selected track")
        else:
            print("⚠ No track selected to duplicate")


# Global instance for use throughout the application
_track_list_instance = None


def get_track_list() -> TrackList:
    """Get or create the global track list instance.
    
    Returns:
        TrackList instance (singleton pattern)
    """
    global _track_list_instance
    if _track_list_instance is None:
        _track_list_instance = TrackList()
    return _track_list_instance


def setup_track_list_callbacks():
    """Set up callback functions for track list buttons.
    
    Note: In Dear PyGui, callbacks are set when creating widgets via the 'callback' parameter.
    This function is a placeholder for future dynamic callback updates if needed.
    For now, callbacks should be set during widget creation in create_widget().
    """
    # Callbacks are already set during widget creation in create_widget() method
    # This function exists for API consistency but doesn't need to do anything
    pass