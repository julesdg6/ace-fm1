"""Main window layout for ACE-FM1 Dear PyGui UI.

Implements the three-panel layout: Tracks | Config | Actions
Following design system from gui_dpg.theme
"""
import dearpygui.dearpygui as dpg
from gui_dpg.theme import COLORS, FONTS, SPACING, get_color, apply_dark_theme


def create_main_window():
    """Create the main application window with three-panel layout."""
    
    # Create primary window
    with dpg.window(
        label="ACE-FM1",
        tag="main_window",
        no_close=True,
        no_collapse=True,
        no_move=True,
        width=1200,
        height=800
    ):
        # Three-panel horizontal layout using columns
        with dpg.group(horizontal=True):
            # LEFT PANEL: Track List
            with dpg.child_window(
                tag="left_panel",
                width=300,
                border=True,
                label="Tracks"
            ):
                _create_tracks_panel()
            
            # CENTER PANEL: Configuration/Settings (tabbed)
            with dpg.child_window(
                tag="center_panel",
                width=-301,  # Fill remaining space minus left panel
                border=True,
                label="Configuration"
            ):
                _create_config_panel()
            
            # RIGHT PANEL: Actions
            with dpg.child_window(
                tag="right_panel",
                width=250,
                border=True,
                label="Actions"
            ):
                create_actions_panel()


def _create_tracks_panel():
    """Create the left panel with track list and controls."""
    
    # Track list header
    dpg.add_text("Track List", color=get_color('text_primary'))
    dpg.add_separator()
    
    # Track list container (placeholder for now)
    with dpg.child_window(tag="track_list_container", height=-31):
        dpg.add_text("No tracks loaded", color=get_color('text_secondary'))
    
    # Track control buttons at bottom
    dpg.add_separator()
    with dpg.group(horizontal=True):
        dpg.add_button(label="+ Add", tag="btn_add_track")
        dpg.add_button(label="- Remove", tag="btn_remove_track")
        dpg.add_button(label="⧉ Duplicate", tag="btn_duplicate_track")


def _create_config_panel():
    """Create the center panel with tabbed interface."""
    
    # Tab bar for different settings sections with custom styling
    with dpg.tab_bar(tag="config_tabs"):
        # Files tab - first tab is active by default in Dear PyGui
        with dpg.tab(label="Files", tag="tab_files"):
            _create_files_tab()
        
        # FM-1 Settings tab
        with dpg.tab(label="FM-1 Settings", tag="tab_fm1_settings"):
            _create_fm1_settings_tab()
        
        # MIDI Monitor tab  
        with dpg.tab(label="MIDI Monitor", tag="tab_midi_monitor"):
            _create_midi_monitor_tab()
        
        # ACE-Music tab
        with dpg.tab(label="ACE-Music", tag="tab_ace_music"):
            _create_ace_music_tab()
        
        # Piano Roll tab
        with dpg.tab(label="Piano Roll", tag="tab_piano_roll"):
            _create_piano_roll_tab()


def _create_files_tab():
    """Create Files tab content with proper styling."""
    
    # Section header
    dpg.add_text("File Conversion", color=get_color('text_primary'))
    dpg.add_separator()
    dpg.add_spacer(height=SPACING['md'])
    
    # ABC Input file selection
    dpg.add_text("ABC Input File:", color=get_color('text_secondary'))
    with dpg.group(horizontal=True):
        dpg.add_input_text(tag="input_abc_file", width=-101, hint="Select .abc file...")
        dpg.add_button(label="Browse...", tag="btn_browse_abc", width=95)
    
    dpg.add_spacer(height=SPACING['md'])
    
    # MIDI Output file path
    dpg.add_text("MIDI Output File:", color=get_color('text_secondary'))
    with dpg.group(horizontal=True):
        dpg.add_input_text(tag="input_midi_output", width=-101, hint="Output MIDI path...")
        dpg.add_button(label="Browse...", tag="btn_browse_midi_out", width=95)
    
    dpg.add_spacer(height=SPACING['lg'])
    
    # Quick actions section
    dpg.add_text("Quick Actions:", color=get_color('text_primary'))
    dpg.add_separator()
    dpg.add_spacer(height=SPACING['sm'])
    
    with dpg.group(horizontal=True):
        dpg.add_button(label="Convert All Tracks", tag="btn_convert_all", width=150)
        dpg.add_button(label="Clear Fields", tag="btn_clear_files", width=100)
    
    dpg.add_spacer(height=SPACING['lg'])
    
    # Status area for file operations
    with dpg.child_window(tag="file_status_container", height=80):
        dpg.add_text("Ready to convert files", tag="file_status_text", color=get_color('text_disabled'))


def _create_fm1_settings_tab():
    """Create FM-1 Settings tab content with proper styling."""
    
    # Section header
    dpg.add_text("FM-1 Firmware Configuration", color=get_color('text_primary'))
    dpg.add_separator()
    dpg.add_spacer(height=SPACING['md'])
    
    # Firmware target selection
    dpg.add_text("Firmware Target:", color=get_color('text_secondary'))
    
    firmware_options = ["stock (2ch)", "felucca (1-4ch)", "optimist (1-4ch)", "fm1open (1ch)"]
    dpg.add_combo(items=firmware_options, default_value=firmware_options[0], tag="combo_firmware", width=-1)
    
    dpg.add_spacer(height=SPACING['lg'])
    
    # Firmware information display
    dpg.add_text("Firmware Information:", color=get_color('text_primary'))
    dpg.add_separator()
    dpg.add_spacer(height=SPACING['sm'])
    
    with dpg.child_window(tag="firmware_info_container", height=200):
        dpg.add_text("Select a firmware target to view details...", 
                     tag="firmware_info_text", 
                     color=get_color('text_disabled'))
    
    dpg.add_spacer(height=SPACING['lg'])
    
    # Additional FM-1 settings placeholder
    dpg.add_text("Advanced Settings:", color=get_color('text_secondary'))
    with dpg.child_window(tag="advanced_settings_container", height=100):
        dpg.add_text("Advanced configuration options will appear here...", 
                     color=get_color('text_disabled'))


def _create_midi_monitor_tab():
    """Create MIDI Monitor tab content with proper styling."""
    
    # Section header
    dpg.add_text("MIDI Activity Monitor", color=get_color('text_primary'))
    dpg.add_separator()
    dpg.add_spacer(height=SPACING['md'])
    
    # Control buttons
    with dpg.group(horizontal=True):
        dpg.add_button(label="Clear Log", tag="btn_clear_midi_log", width=100)
        dpg.add_button(label="Pause Monitoring", tag="btn_pause_midi", width=130)
        dpg.add_text("Status: Active", tag="midi_monitor_status", color=get_color('accent_success'))
    
    dpg.add_spacer(height=SPACING['md'])
    
    # MIDI log display area
    dpg.add_text("Activity Log:", color=get_color('text_secondary'))
    with dpg.child_window(tag="midi_log_container", height=-61):
        dpg.add_text("No MIDI activity yet. Connect a device and start monitoring...", 
                     tag="midi_log_placeholder",
                     color=get_color('text_disabled'))
    
    dpg.add_separator()
    
    # MIDI output selection
    dpg.add_text("MIDI Output Device:", color=get_color('text_secondary'))
    dpg.add_combo(items=["Midi Through Port-0", "No devices found"], 
                  default_value="Midi Through Port-0", 
                  tag="combo_midi_output", 
                  width=-1)


def _create_ace_music_tab():
    """Create ACE-Music tab content with proper styling."""
    
    # Section header
    dpg.add_text("ACE-Music Integration", color=get_color('text_primary'))
    dpg.add_separator()
    dpg.add_spacer(height=SPACING['md'])
    
    # Server connection section
    dpg.add_text("Server Connection:", color=get_color('text_secondary'))
    with dpg.group(horizontal=True):
        dpg.add_input_text(tag="input_ace_url", 
                          default_value="http://192.168.1.64:23766/", 
                          width=-151,
                          hint="Enter ACE-Music server URL...")
        dpg.add_button(label="Test Connection", tag="btn_test_ace", width=145)
    
    dpg.add_spacer(height=SPACING['sm'])
    
    # Status indicator with colored text
    with dpg.group(horizontal=True):
        dpg.add_text("Status:", color=get_color('text_secondary'))
        dpg.add_text("Not connected", tag="ace_status_text", color=get_color('text_disabled'))
    
    dpg.add_spacer(height=SPACING['lg'])
    
    # Song library section
    dpg.add_text("Song Library:", color=get_color('text_primary'))
    dpg.add_separator()
    dpg.add_spacer(height=SPACING['sm'])
    
    with dpg.child_window(tag="song_library_container", height=-181):
        dpg.add_text("Connect to ACE-Music to load songs...", 
                     tag="song_library_placeholder",
                     color=get_color('text_disabled'))
    
    dpg.add_separator()
    
    # Library controls
    with dpg.group(horizontal=True):
        dpg.add_button(label="Refresh Library", tag="btn_refresh_ace_library", width=130)
        dpg.add_button(label="Download Selected", tag="btn_download_selected", width=140)


def _create_piano_roll_tab():
    """Create Piano Roll tab content with proper styling."""
    
    # Section header
    dpg.add_text("Piano Roll Visualization", color=get_color('text_primary'))
    dpg.add_separator()
    dpg.add_spacer(height=SPACING['md'])
    
    # Piano roll canvas area (GPU-accelerated in future issue #22)
    with dpg.child_window(tag="piano_roll_canvas", height=-121):
        dpg.add_text("Piano roll will render here with GPU acceleration...", 
                     tag="piano_roll_placeholder",
                     color=get_color('text_disabled'))
    
    dpg.add_separator()
    
    # Piano roll controls
    with dpg.group(horizontal=True):
        dpg.add_button(label="Download MIDI", tag="btn_download_midi", width=130)
        dpg.add_button(label="Low to Current Track", tag="btn_low_to_track", width=150)
        dpg.add_button(label="Zoom In", tag="btn_zoom_in", width=80)
        dpg.add_button(label="Zoom Out", tag="btn_zoom_out", width=85)
    
    dpg.add_spacer(height=SPACING['sm'])
    
    # Playback controls placeholder
    with dpg.group(horizontal=True):
        dpg.add_button(label="▶ Play", tag="btn_play_piano_roll", width=70)
        dpg.add_button(label="⏸ Pause", tag="btn_pause_piano_roll", width=75)
        dpg.add_button(label="⏹ Stop", tag="btn_stop_piano_roll", width=70)
        dpg.add_text("Position: 0:00", tag="piano_roll_position", color=get_color('text_secondary'))


def create_actions_panel():
    """Create the right panel with action buttons."""
    
    # Status section
    dpg.add_text("Status", color=get_color('text_primary'))
    dpg.add_separator()
    
    with dpg.child_window(tag="status_container", height=200):
        dpg.add_text("Ready", tag="main_status_text", color=get_color('accent_success'))
    
    dpg.add_spacer(height=SPACING['lg'])
    
    # Action buttons
    dpg.add_text("Actions", color=get_color('text_primary'))
    dpg.add_separator()
    
    dpg.add_button(label="Convert All Tracks", tag="btn_action_convert", width=-1)
    dpg.add_spacer(height=SPACING['sm'])
    
    dpg.add_button(label="Play Current Track", tag="btn_action_play", width=-1)
    dpg.add_spacer(height=SPACING['sm'])
    
    dpg.add_button(label="Analyze Current", tag="btn_action_analyze", width=-1)
    dpg.add_spacer(height=SPACING['lg'])
    
    # Configuration buttons
    dpg.add_button(label="Save Config", tag="btn_save_config", width=-1)
    dpg.add_spacer(height=SPACING['sm'])
    
    dpg.add_button(label="Load Config", tag="btn_load_config", width=-1)


def run():
    """Run the main application window."""
    # Create context
    dpg.create_context()
    
    # Apply dark theme from design system
    apply_dark_theme()
    
    # Create viewport
    dpg.create_viewport(
        title="ACE-FM1",
        width=1200,
        height=800,
        resizable=True,
        min_width=800,
        min_height=600
    )
    
    # Create main window with three-panel layout
    create_main_window()
    
    # Set primary window
    dpg.set_primary_window("main_window", True)
    
    print("✓ ACE-FM1 Dear PyGui UI initialized")
    print("✓ Three-panel layout created: Tracks | Config | Actions")
    print("✓ Dark theme applied from design system")
    print("\nStarting render loop... (close window to exit)")
    
    # Start rendering
    dpg.setup_dearpygui()
    dpg.show_viewport()
    dpg.start_dearpygui()
    dpg.destroy_context()


if __name__ == "__main__":
    run()