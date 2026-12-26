"""FM-1 Channel Mapping Editor for Dear PyGui UI.

Allows users to assign MIDI tracks to FM-1 mtracks (channels).
Different firmware supports different channel counts:
- Felucca/Optimist: 4 channels (mtrack 1-4)
- Stock: 2 channels  
- FM1Open: 1 channel
"""
import dearpygui.dearpygui as dpg
from gui_dpg.theme import COLORS, SPACING, get_color
from gui_dpg.components.styling import create_section_header, style_button


# Firmware channel limits
FIRMWARE_CHANNELS = {
    'stock': 2,
    'felucca': 4,
    'optimist': 4,
    'fm1open': 1,
}

# Default firmware label → key mapping (matches main_window combo)
FIRMWARE_LABEL_MAP = {
    "stock (2ch)": "stock",
    "felucca (1-4ch)": "felucca",
    "optimist (1-4ch)": "optimist",
    "fm1open (1ch)": "fm1open",
}


class ChannelMapper:
    """Manages FM-1 channel mapping UI and state."""
    
    def __init__(self):
        self.tag_prefix = "channel_map"
        self.mappings = {}  # track_name -> fm1_channel (0-indexed)
        self.current_firmware = 'felucca'
        
    def create_widget(self):
        """Create the channel mapping editor widget."""
        
        create_section_header("FM-1 Channel Mapping", level=1)
        
        # Firmware selector info
        dpg.add_text("Assign MIDI tracks to FM-1 mtracks:", 
                    color=get_color('text_secondary'))
        dpg.add_spacer(height=SPACING['sm'])
        
        # Mapping container (scrollable list of track→channel assignments)
        with dpg.child_window(tag=f"{self.tag_prefix}_list", height=-61):
            dpg.add_text("No tracks loaded. Import songs first.",
                        tag=f"{self.tag_prefix}_empty",
                        color=get_color('text_disabled'))
        
        dpg.add_separator()
        
        # Controls row
        with dpg.group(horizontal=True):
            btn_refresh = f"{self.tag_prefix}_btn_refresh"
            dpg.add_button(label="↻ Refresh from Track List", tag=btn_refresh, width=200,
                         callback=self._on_refresh)
            style_button(btn_refresh, variant="primary")
            
            btn_apply = f"{self.tag_prefix}_btn_apply"
            dpg.add_button(label="Apply Mapping", tag=btn_apply, width=130,
                         callback=self._on_apply)
            style_button(btn_apply, variant="success")
        
        # Status bar
        dpg.add_spacer(height=SPACING['sm'])
        dpg.add_text("Firmware: felucca (4 channels)", 
                    tag=f"{self.tag_prefix}_status",
                    color=get_color('text_secondary'))
    
    def set_firmware(self, firmware_key: str):
        """Set the current firmware and update channel limit."""
        self.current_firmware = firmware_key
        max_channels = FIRMWARE_CHANNELS.get(firmware_key, 4)
        
        status_tag = f"{self.tag_prefix}_status"
        if dpg.does_item_exist(status_tag):
            dpg.set_value(status_tag, f"Firmware: {firmware_key} ({max_channels} channels)")
        
        # Re-render mappings with new limit
        self._render_mappings()
    
    def _on_refresh(self):
        """Refresh mapping list from current track list."""
        try:
            from gui_dpg.components.track_list import get_track_list
            track_list = get_track_list()
            
            # Sync firmware from main window combo if available
            try:
                fw_label = dpg.get_value("combo_firmware")
                fw_key = FIRMWARE_LABEL_MAP.get(fw_label, 'felucca')
                self.set_firmware(fw_key)
            except Exception:
                pass
            
            # Build mappings for all tracks that don't have one yet
            for i, track in enumerate(track_list.tracks):
                name = track['name']
                if name not in self.mappings:
                    # Auto-assign round-robin up to max channels
                    max_ch = FIRMWARE_CHANNELS.get(self.current_firmware, 4)
                    self.mappings[name] = i % max_ch
            
            self._render_mappings()
            print(f"✓ Refreshed channel mappings ({len(self.mappings)} tracks)")
            
        except Exception as e:
            print(f"✗ Error refreshing mappings: {e}")
    
    def _on_apply(self):
        """Apply the current mapping (store on tracks for playback use)."""
        try:
            from gui_dpg.components.track_list import get_track_list
            track_list = get_track_list()
            
            applied = 0
            for track in track_list.tracks:
                name = track['name']
                if name in self.mappings:
                    track['fm1_channel'] = self.mappings[name]
                    applied += 1
            
            status_tag = f"{self.tag_prefix}_status"
            if dpg.does_item_exist(status_tag):
                dpg.set_value(status_tag, f"✅ Applied mapping to {applied} tracks")
            
            print(f"✓ Applied FM-1 channel mapping to {applied} tracks")
            
        except Exception as e:
            print(f"✗ Error applying mapping: {e}")
    
    def _render_mappings(self):
        """Render the track→channel mapping list."""
        list_tag = f"{self.tag_prefix}_list"
        if not dpg.does_item_exist(list_tag):
            return
        
        # Clear existing children
        children = dpg.get_item_children(list_tag, 1)
        if children:
            for child in children:
                if dpg.does_item_exist(child):
                    dpg.delete_item(child)
        
        try:
            from gui_dpg.components.track_list import get_track_list
            track_list = get_track_list()
        except Exception:
            return
        
        if not track_list.tracks:
            dpg.add_text("No tracks loaded. Import songs first.",
                        color=get_color('text_disabled'),
                        parent=list_tag)
            return
        
        max_channels = FIRMWARE_CHANNELS.get(self.current_firmware, 4)
        
        # Header row
        with dpg.group(horizontal=True, parent=list_tag):
            dpg.add_text(f"{'Track':<30} {'FM-1 Channel':<15}", 
                        color=get_color('text_primary'))
        
        dpg.add_separator(parent=list_tag)
        
        # One row per track
        for i, track in enumerate(track_list.tracks):
            name = track['name']
            current_ch = self.mappings.get(name, i % max_channels)
            
            with dpg.group(horizontal=True, parent=list_tag):
                # Track name (truncated)
                display_name = name[:28] + "..." if len(name) > 30 else name
                dpg.add_text(display_name, color=get_color('text_primary'))
                
                # Channel dropdown
                combo_tag = f"{self.tag_prefix}_combo_{i}"
                items = [f"mtrack {c+1}" for c in range(max_channels)]
                dpg.add_combo(
                    items=items,
                    default_value=items[current_ch] if current_ch < len(items) else items[0],
                    width=120,
                    tag=combo_tag,
                    callback=lambda sender, app_data, idx=i: self._on_channel_changed(idx, app_data)
                )
    
    def _on_channel_changed(self, track_index: int, app_data):
        """Handle channel dropdown change for a track."""
        try:
            from gui_dpg.components.track_list import get_track_list
            track_list = get_track_list()
            
            if track_index < len(track_list.tracks):
                track_name = track_list.tracks[track_index]['name']
                # Parse "mtrack N" → channel N-1
                channel_num = int(app_data.split()[-1]) - 1
                self.mappings[track_name] = channel_num
                print(f"✓ Mapped '{track_name}' → mtrack {channel_num + 1}")
                
        except Exception as e:
            print(f"✗ Error updating mapping: {e}")
    
    def get_mapping(self, track_name: str) -> int:
        """Get the FM-1 channel assigned to a track (0-indexed)."""
        return self.mappings.get(track_name, 0)


# Global instance
_channel_mapper_instance = None


def get_channel_mapper() -> ChannelMapper:
    """Get or create the global channel mapper instance."""
    global _channel_mapper_instance
    if _channel_mapper_instance is None:
        _channel_mapper_instance = ChannelMapper()
    return _channel_mapper_instance