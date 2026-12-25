"""Main window layout for ACE-FM1 Dear PyGui UI.

Implements the three-panel layout: Tracks | Config | Actions
Following design system from gui_dpg.theme and component styling utilities
"""
import dearpygui.dearpygui as dpg
from gui_dpg.theme import COLORS, FONTS, SPACING, get_color, apply_dark_theme
from gui_dpg.components.styling import (
    style_button, create_section_header, create_label, 
    create_status_indicator, apply_component_styles
)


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
    """Create Files tab content with proper styling using component utilities."""
    
    # Section header using utility
    create_section_header("File Conversion", level=1)
    
    # ABC Input file selection with styled label
    create_label("ABC Input File:", secondary=True)
    with dpg.group(horizontal=True):
        dpg.add_input_text(tag="input_abc_file", width=-101, hint="Select .abc file...")
        btn_tag = "btn_browse_abc"
        dpg.add_button(label="Browse...", tag=btn_tag, width=95)
        style_button(btn_tag, variant="secondary")
    
    dpg.add_spacer(height=SPACING['md'])
    
    # MIDI Output file path with styled label
    create_label("MIDI Output File:", secondary=True)
    with dpg.group(horizontal=True):
        dpg.add_input_text(tag="input_midi_output", width=-101, hint="Output MIDI path...")
        btn_tag = "btn_browse_midi_out"
        dpg.add_button(label="Browse...", tag=btn_tag, width=95)
        style_button(btn_tag, variant="secondary")
    
    dpg.add_spacer(height=SPACING['lg'])
    
    # Quick actions section with styled header
    create_section_header("Quick Actions", level=2)
    
    with dpg.group(horizontal=True):
        btn_convert = "btn_convert_all"
        dpg.add_button(label="Convert All Tracks", tag=btn_convert, width=150)
        style_button(btn_convert, variant="primary")
        
        btn_clear = "btn_clear_files"
        dpg.add_button(label="Clear Fields", tag=btn_clear, width=100)
        style_button(btn_clear, variant="secondary")
    
    dpg.add_spacer(height=SPACING['lg'])
    
    # Status area for file operations with styled indicator
    with dpg.child_window(tag="file_status_container", height=80):
        create_status_indicator("Ready to convert files", status_type="info")


def _create_fm1_settings_tab():
    """Create FM-1 Settings tab content with proper styling using component utilities."""
    
    # Section header using utility
    create_section_header("FM-1 Firmware Configuration", level=1)
    
    # Firmware target selection with styled label
    create_label("Firmware Target:", secondary=True)
    
    firmware_options = ["stock (2ch)", "felucca (1-4ch)", "optimist (1-4ch)", "fm1open (1ch)"]
    dpg.add_combo(items=firmware_options, default_value=firmware_options[0], tag="combo_firmware", width=-1)
    
    dpg.add_spacer(height=SPACING['lg'])
    
    # Firmware information display with styled header
    create_section_header("Firmware Information", level=2)
    
    with dpg.child_window(tag="firmware_info_container", height=200):
        dpg.add_text("Select a firmware target to view details...", 
                     tag="firmware_info_text", 
                     color=get_color('text_disabled'))
    
    dpg.add_spacer(height=SPACING['lg'])
    
    # Additional FM-1 settings placeholder with styled header
    create_label("Advanced Settings:", secondary=True)
    with dpg.child_window(tag="advanced_settings_container", height=100):
        dpg.add_text("Advanced configuration options will appear here...", 
                     color=get_color('text_disabled'))


def _create_midi_monitor_tab():
    """Create MIDI Monitor tab content with proper styling using component utilities."""
    
    # Section header using utility
    create_section_header("MIDI Activity Monitor", level=1)
    
    # Control buttons with styling
    with dpg.group(horizontal=True):
        btn_clear = "btn_clear_midi_log"
        dpg.add_button(label="Clear Log", tag=btn_clear, width=100)
        style_button(btn_clear, variant="secondary")
        
        btn_pause = "btn_pause_midi"
        dpg.add_button(label="Pause Monitoring", tag=btn_pause, width=130)
        style_button(btn_pause, variant="warning")
        
        create_status_indicator("Status: Active", status_type="success")
    
    dpg.add_spacer(height=SPACING['md'])
    
    # MIDI log display area with styled label
    create_label("Activity Log:", secondary=True)
    with dpg.child_window(tag="midi_log_container", height=-61):
        dpg.add_text("No MIDI activity yet. Connect a device and start monitoring...", 
                     tag="midi_log_placeholder",
                     color=get_color('text_disabled'))
    
    dpg.add_separator()
    
    # MIDI output selection with styled label
    create_label("MIDI Output Device:", secondary=True)
    dpg.add_combo(items=["Midi Through Port-0", "No devices found"], 
                  default_value="Midi Through Port-0", 
                  tag="combo_midi_output", 
                  width=-1)


def _create_ace_music_tab():
    """Create ACE-Music tab content with proper styling using component utilities."""
    
    # Section header using utility
    create_section_header("ACE-Music Integration", level=1)
    
    # Server connection section with styled label
    create_label("Server Connection:", secondary=True)
    with dpg.group(horizontal=True):
        dpg.add_input_text(tag="input_ace_url", 
                          default_value="http://192.168.1.64:23766/", 
                          width=-151,
                          hint="Enter ACE-Music server URL...")
        btn_test = "btn_test_ace"
        dpg.add_button(label="Test Connection", tag=btn_test, width=145)
        style_button(btn_test, variant="primary")
    
    dpg.add_spacer(height=SPACING['sm'])
    
    # Status indicator with styled component
    with dpg.group(horizontal=True):
        create_label("Status:", secondary=False)
        create_status_indicator("Not connected", status_type="info")
    
    dpg.add_spacer(height=SPACING['lg'])
    
    # Song library section with styled header
    create_section_header("Song Library", level=2)
    
    with dpg.child_window(tag="song_library_container", height=-181):
        dpg.add_text("Connect to ACE-Music to load songs...", 
                     tag="song_library_placeholder",
                     color=get_color('text_disabled'))
    
    dpg.add_separator()
    
    # Library controls with styled buttons
    with dpg.group(horizontal=True):
        btn_refresh = "btn_refresh_ace_library"
        dpg.add_button(label="Refresh Library", tag=btn_refresh, width=130)
        style_button(btn_refresh, variant="secondary")
        
        btn_download = "btn_download_selected"
        dpg.add_button(label="Download Selected", tag=btn_download, width=140)
        style_button(btn_download, variant="primary")


def _create_piano_roll_tab():
    """Create Piano Roll tab content with proper styling using component utilities."""
    
    # Section header using utility
    create_section_header("Piano Roll Visualization", level=1)
    
    # Piano roll canvas area (GPU-accelerated in future issue #22)
    with dpg.child_window(tag="piano_roll_canvas", height=-121):
        dpg.add_text("Piano roll will render here with GPU acceleration...", 
                     tag="piano_roll_placeholder",
                     color=get_color('text_disabled'))
    
    dpg.add_separator()
    
    # Piano roll controls with styled buttons
    with dpg.group(horizontal=True):
        btn_download = "btn_download_midi"
        dpg.add_button(label="Download MIDI", tag=btn_download, width=130)
        style_button(btn_download, variant="primary")
        
        btn_low = "btn_low_to_track"
        dpg.add_button(label="Low to Current Track", tag=btn_low, width=150)
        style_button(btn_low, variant="secondary")
        
        btn_zoom_in = "btn_zoom_in"
        dpg.add_button(label="Zoom In", tag=btn_zoom_in, width=80)
        style_button(btn_zoom_in, variant="secondary")
        
        btn_zoom_out = "btn_zoom_out"
        dpg.add_button(label="Zoom Out", tag=btn_zoom_out, width=85)
        style_button(btn_zoom_out, variant="secondary")
    
    dpg.add_spacer(height=SPACING['sm'])
    
    # Playback controls placeholder with styled buttons
    with dpg.group(horizontal=True):
        btn_play = "btn_play_piano_roll"
        dpg.add_button(label="▶ Play", tag=btn_play, width=70)
        style_button(btn_play, variant="success")
        
        btn_pause = "btn_pause_piano_roll"
        dpg.add_button(label="⏸ Pause", tag=btn_pause, width=75)
        style_button(btn_pause, variant="warning")
        
        btn_stop = "btn_stop_piano_roll"
        dpg.add_button(label="⏹ Stop", tag=btn_stop, width=70)
        style_button(btn_stop, variant="error")
        
        create_label("Position: 0:00", secondary=True)


def create_actions_panel():
    """Create the right panel with action buttons using component utilities."""
    
    # Status section with styled header
    create_section_header("Status", level=1)
    
    with dpg.child_window(tag="status_container", height=200):
        create_status_indicator("Ready", status_type="success")
    
    dpg.add_spacer(height=SPACING['lg'])
    
    # Action buttons with styled header and button variants
    create_section_header("Actions", level=1)
    
    btn_convert = "btn_action_convert"
    dpg.add_button(label="Convert All Tracks", tag=btn_convert, width=-1)
    style_button(btn_convert, variant="primary")
    dpg.add_spacer(height=SPACING['sm'])
    
    btn_play = "btn_action_play"
    dpg.add_button(label="Play Current Track", tag=btn_play, width=-1)
    style_button(btn_play, variant="success")
    dpg.add_spacer(height=SPACING['sm'])
    
    btn_analyze = "btn_action_analyze"
    dpg.add_button(label="Analyze Current", tag=btn_analyze, width=-1)
    style_button(btn_analyze, variant="secondary")
    dpg.add_spacer(height=SPACING['lg'])
    
    # Configuration buttons with styled header
    create_section_header("Configuration", level=2)
    
    btn_save = "btn_save_config"
    dpg.add_button(label="Save Config", tag=btn_save, width=-1)
    style_button(btn_save, variant="primary")
    dpg.add_spacer(height=SPACING['sm'])
    
    btn_load = "btn_load_config"
    dpg.add_button(label="Load Config", tag=btn_load, width=-1)
    style_button(btn_load, variant="secondary")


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
    
    # Apply global component styles after all elements created
    apply_component_styles()
    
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