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
    
    # Tab bar for different settings sections
    with dpg.tab_bar(tag="config_tabs"):
        # Files tab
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
    """Create Files tab content."""
    dpg.add_text("ABC Input File:", color=get_color('text_secondary'))
    dpg.add_input_text(tag="input_abc_file", width=-1, hint="Select .abc file...")
    
    dpg.add_spacer(height=SPACING['md'])
    
    dpg.add_text("MIDI Output File:", color=get_color('text_secondary'))
    dpg.add_input_text(tag="input_midi_output", width=-1, hint="Output MIDI path...")
    
    dpg.add_spacer(height=SPACING['lg'])
    
    # Quick actions
    dpg.add_text("Quick Actions:", color=get_color('text_primary'))
    with dpg.group(horizontal=True):
        dpg.add_button(label="Browse ABC...", tag="btn_browse_abc")
        dpg.add_button(label="Convert All Tracks", tag="btn_convert_all")


def _create_fm1_settings_tab():
    """Create FM-1 Settings tab content."""
    dpg.add_text("Firmware Target:", color=get_color('text_secondary'))
    
    firmware_options = ["stock (2ch)", "felucca (1-4ch)", "optimist (1-4ch)", "fm1open (1ch)"]
    dpg.add_combo(items=firmware_options, default_value=firmware_options[0], tag="combo_firmware")
    
    dpg.add_spacer(height=SPACING['lg'])
    
    # Firmware info placeholder
    with dpg.child_window(tag="firmware_info_container", height=150):
        dpg.add_text("Firmware information will appear here...", color=get_color('text_disabled'))


def _create_midi_monitor_tab():
    """Create MIDI Monitor tab content."""
    dpg.add_text("MIDI Activity Log:", color=get_color('text_secondary'))
    
    # MIDI log container (placeholder)
    with dpg.child_window(tag="midi_log_container", height=-61):
        dpg.add_text("No MIDI activity yet", color=get_color('text_disabled'))
    
    dpg.add_separator()
    with dpg.group(horizontal=True):
        dpg.add_button(label="Clear Log", tag="btn_clear_midi_log")


def _create_ace_music_tab():
    """Create ACE-Music tab content."""
    dpg.add_text("ACE-Music Connection", color=get_color('text_primary'))
    dpg.add_separator()
    
    # Server URL input
    dpg.add_text("Server URL:", color=get_color('text_secondary'))
    with dpg.group(horizontal=True):
        dpg.add_input_text(tag="input_ace_url", default_value="http://192.168.1.64:23766/", width=-101)
        dpg.add_button(label="Test Connection", tag="btn_test_ace")
    
    dpg.add_spacer(height=SPACING['md'])
    
    # Status indicator
    dpg.add_text("Status: Not connected", tag="ace_status_text", color=get_color('text_disabled'))
    
    dpg.add_spacer(height=SPACING['lg'])
    
    # Song library placeholder
    dpg.add_text("Song Library:", color=get_color('text_primary'))
    with dpg.child_window(tag="song_library_container", height=-121):
        dpg.add_text("Connect to ACE-Music to load songs", color=get_color('text_disabled'))


def _create_piano_roll_tab():
    """Create Piano Roll tab content."""
    dpg.add_text("Piano Roll Visualization", color=get_color('text_primary'))
    dpg.add_separator()
    
    # Piano roll canvas placeholder (will be GPU-accelerated in future issue)
    with dpg.child_window(tag="piano_roll_canvas", height=-61):
        dpg.add_text("Piano roll will render here with GPU acceleration", color=get_color('text_disabled'))
    
    dpg.add_separator()
    with dpg.group(horizontal=True):
        dpg.add_button(label="Download MIDI", tag="btn_download_midi")
        dpg.add_button(label="Low to Current Track", tag="btn_low_to_track")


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