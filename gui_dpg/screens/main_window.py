"""Main window layout for ACE-FM1 Dear PyGui UI.

Implements the three-panel layout: Tracks | Config | Actions
Following design system from gui_dpg.theme and component styling utilities
"""
import dearpygui.dearpygui as dpg
from pathlib import Path
from gui_dpg.theme import COLORS, FONTS, SPACING, get_color, apply_dark_theme
from gui_dpg.components.styling import (
    style_button, create_section_header, create_label, 
    create_status_indicator, apply_component_styles
)
from gui_dpg.components.track_list import get_track_list, setup_track_list_callbacks
from gui_dpg.components.acemusic_connection import get_ace_connection
from gui_dpg.components.file_browser import get_file_browser, browse_for_file
from gui_dpg.components.midi_monitor import get_midi_monitor
from gui_dpg.components.piano_roll import get_piano_roll
from gui_dpg.components.channel_mapper import get_channel_mapper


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
    """Create the left panel with track list and controls using TrackList component."""
    
    # Use the TrackList component for consistent functionality
    track_list = get_track_list()
    track_list.create_widget()
    
    # Set up callbacks after widget creation
    setup_track_list_callbacks()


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
        
        # Channel Mapping tab
        with dpg.tab(label="FM-1 Channels", tag="tab_channel_map"):
            _create_channel_map_tab()


def _on_browse_abc():
    """Handle Browse ABC file button click."""
    def on_file_selected(file_path):
        dpg.set_value("input_abc_file", file_path)
        print(f"✓ Selected ABC file: {file_path}")
        
        # Add the ABC file to the track list for conversion
        try:
            from gui_dpg.components.track_list import get_track_list
            track_list = get_track_list()
            
            # Read the ABC file content
            with open(file_path, 'r') as f:
                abc_content = f.read()
            
            # Add to track list with the filename as name
            import os
            track_name = os.path.basename(file_path)
            track_index = track_list.add_track(name=track_name, midi_data=abc_content.encode('utf-8'))
            print(f"✓ Added '{track_name}' to track list (index {track_index})")
            
        except Exception as e:
            print(f"⚠ Could not add to track list: {e}")
    
    browse_for_file(file_filter="*.abc", callback=on_file_selected)


def _on_browse_midi_output():
    """Handle Browse MIDI output button click."""
    def on_file_selected(file_path):
        dpg.set_value("input_midi_output", file_path)
        print(f"✓ Selected MIDI output path: {file_path}")
    
    browse_for_file(file_filter="*.mid", callback=on_file_selected)


def _on_clear_fields():
    """Handle Clear Fields button click - clear input fields."""
    try:
        # Clear ABC input field
        if dpg.does_item_exist("input_abc_content"):
            dpg.set_value("input_abc_content", "")
        
        # Clear MIDI output path field
        if dpg.does_item_exist("input_midi_output"):
            dpg.set_value("input_midi_output", "")
        
        print("✓ Input fields cleared")
    except Exception as e:
        print(f"❌ Error clearing fields: {e}")


def _on_save_config():
    """Handle Save Config button click - save current settings to file."""
    try:
        import json
        from pathlib import Path
        
        # Gather current settings
        config = {
            'version': 1,
            'firmware': dpg.get_value("combo_firmware") if dpg.does_item_exist("combo_firmware") else "stock (2ch)",
            'ace_url': dpg.get_value("ace_url_input") if dpg.does_item_exist("ace_url_input") else "",
        }
        
        # Save to user's home directory
        config_path = Path.home() / ".ace_fm1_config.json"
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        print(f"✓ Configuration saved to {config_path}")
    except Exception as e:
        print(f"❌ Error saving config: {e}")


def _on_load_config():
    """Handle Load Config button click - load settings from file."""
    try:
        import json
        from pathlib import Path
        
        config_path = Path.home() / ".ace_fm1_config.json"
        
        if not config_path.exists():
            print("⚠ No configuration file found")
            return
        
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Apply firmware setting
        if 'firmware' in config and dpg.does_item_exist("combo_firmware"):
            dpg.set_value("combo_firmware", config['firmware'])
        
        # Apply ACE URL if present
        if 'ace_url' in config and dpg.does_item_exist("ace_url_input"):
            dpg.set_value("ace_url_input", config['ace_url'])
        
        print(f"✓ Configuration loaded from {config_path}")
    except Exception as e:
        print(f"❌ Error loading config: {e}")


def _on_convert_all():
    """Handle Convert All Tracks button click - convert ABC files to MIDI."""
    try:
        from gui_dpg.components.track_list import get_track_list
        from ace_fm1 import ABCParser, MIDIExporter
        
        track_list = get_track_list()
        
        if not track_list.tracks:
            print("⚠ No tracks to convert")
            return
        
        # Get firmware selection
        firmware_combo = dpg.get_value("combo_firmware")
        firmware_map = {
            "stock (2ch)": "stock",
            "felucca (1-4ch)": "felucca", 
            "optimist (1-4ch)": "optimist",
            "fm1open (1ch)": "fm1open"
        }
        firmware = firmware_map.get(firmware_combo, "stock")
        
        # Get output path from input field, or use default directory
        output_field = dpg.get_value("input_midi_output") or str(Path.cwd() / "converted_midi")
        
        # Determine if this is a single-track file conversion or multi-track directory conversion
        tracks_to_convert = [t for t in track_list.tracks if not t.get('midi_path')]
        is_single_file = len(tracks_to_convert) == 1 and output_field.lower().endswith('.mid')
        
        if is_single_file:
            # Single track with explicit .mid path - write directly to that file
            output_path = Path(output_field)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            print(f"🔄 Converting 1 track to MIDI ({firmware} firmware)")
            print(f"   Output file: {output_path}")
        else:
            # Multiple tracks or no .mid extension - treat as directory
            output_dir = Path(output_field)
            output_dir.mkdir(parents=True, exist_ok=True)
            print(f"🔄 Converting {len(tracks_to_convert)} tracks to MIDI ({firmware} firmware)")
            print(f"   Output directory: {output_dir}")
        
        converted_count = 0
        error_count = 0
        
        for i, track in enumerate(tracks_to_convert):
            try:
                # Decode ABC content from track data
                abc_content = track['midi_data'].decode('utf-8')
                
                # Parse ABC file
                parser = ABCParser(abc_content)
                
                # Extract notes and tempo
                notes = parser.extract_notes()
                tempo = parser.get_tempo()
                
                # Create MIDI exporter for selected firmware
                exporter = MIDIExporter(firmware=firmware)
                
                # Convert to MIDI
                midi_file = exporter.create_midi(notes, tempo, title=track['name'])
                
                # Save MIDI file - use direct path for single-file, directory+name for multi-track
                if is_single_file:
                    final_path = output_path
                else:
                    safe_name = "".join(c for c in track['name'] if c.isalnum() or c in (' ', '-', '_')).rstrip()
                    final_path = output_dir / f"{safe_name}.mid"
                
                exporter.save(midi_file, final_path)
                
                # Update track with new MIDI path
                track['midi_path'] = str(final_path)
                
                print(f"✓ Converted '{track['name']}' -> {final_path}")
                converted_count += 1
                
            except Exception as e:
                print(f"❌ Error converting '{track['name']}': {e}")
                error_count += 1
        
        # Report aggregate results
        if converted_count > 0 and error_count == 0:
            print(f"✅ Conversion complete! {converted_count} track(s) converted successfully.")
        elif converted_count > 0 and error_count > 0:
            print(f"⚠ Conversion partially complete: {converted_count} succeeded, {error_count} failed.")
        else:
            print(f"❌ No tracks were converted. {error_count} error(s) occurred.")
        
    except Exception as e:
        print(f"❌ Conversion error: {e}")


def _on_play_current():
    """Handle Play Current Track button click - non-blocking with status feedback."""
    try:
        from gui_dpg.components.track_list import get_track_list
        
        track_list = get_track_list()
        
        if track_list.selected_index < 0:
            _set_playback_status("No track selected", "warning")
            return
        
        track = track_list.tracks[track_list.selected_index]
        
        # Use stored midi_path if available, otherwise fall back to name.mid in CWD
        midi_path = track.get('midi_path') or f"{track['name']}.mid"
        
        # Check if MIDI file exists
        if not Path(midi_path).exists():
            _set_playback_status(f"MIDI file not found: {midi_path}", "error")
            return
        
        _set_playback_status(f"Playing: {track['name']}", "info")
        print(f"🎵 Playing: {track['name']} ({midi_path})")
        
        # Run playback in a background thread so the GUI doesn't freeze
        import threading
        import subprocess
        import sys
        
        def play_thread():
            try:
                result = subprocess.run([
                    sys.executable, "ace_fm1.py", "play", midi_path
                ], capture_output=True, text=True)
                
                if result.returncode == 0:
                    _set_playback_status(f"✅ Playback complete: {track['name']}", "success")
                    print(f"✅ Playback finished: {result.stdout}")
                else:
                    _set_playback_status(f"❌ Playback error: {result.stderr[:60]}", "error")
                    print(f"❌ Playback error: {result.stderr}")
            except Exception as e:
                _set_playback_status(f"❌ Playback error: {e}", "error")
        
        thread = threading.Thread(target=play_thread, daemon=True)
        thread.start()
            
    except Exception as e:
        _set_playback_status(f"❌ Error: {e}", "error")
        print(f"❌ Playback error: {e}")


def _set_playback_status(message: str, status_type: str = "info"):
    """Update the playback status indicator in the Actions panel."""
    try:
        import dearpygui.dearpygui as dpg
        if dpg.does_item_exist("playback_status_text"):
            dpg.set_value("playback_status_text", message)
            color_map = {
                "success": get_color('accent_success'),
                "error": get_color('accent_error'),
                "warning": get_color('accent_warning'),
                "info": get_color('text_secondary'),
            }
            dpg.configure_item("playback_status_text", color=color_map.get(status_type, get_color('text_secondary')))
    except Exception:
        pass  # Status widget may not exist yet during init


def _on_analyze_current():
    """Handle Analyze Current button click."""
    try:
        from gui_dpg.components.track_list import get_track_list
        
        track_list = get_track_list()
        
        if track_list.selected_index < 0:
            print("⚠ No track selected for analysis")
            return
        
        track = track_list.tracks[track_list.selected_index]
        # Use stored midi_path if available, otherwise fall back to name.mid in CWD
        midi_path = track.get('midi_path') or f"{track['name']}.mid"
        
        # Check if MIDI file exists
        if not Path(midi_path).exists():
            print(f"⚠ MIDI file not found: {midi_path}")
            print("💡 Convert the ABC file to MIDI first")
            return
        
        print(f"🔍 Analyzing: {track['name']} ({midi_path})")
        
        # Use ace_fm1.py analyze functionality
        import subprocess
        import sys
        
        result = subprocess.run([
            sys.executable, "ace_fm1.py", "play", midi_path, "--analyze"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ Analysis complete:\n{result.stdout}")
        else:
            print(f"❌ Analysis error: {result.stderr}")
        
    except Exception as e:
        print(f"❌ Analysis error: {e}")


def _create_files_tab():
    """Create Files tab content with proper styling using component utilities."""
    
    # Section header using utility
    create_section_header("File Conversion", level=1)
    
    # ABC Input file selection with styled label and browse button
    create_label("ABC Input File:", secondary=True)
    with dpg.group(horizontal=True):
        dpg.add_input_text(tag="input_abc_file", width=-101, hint="Select .abc file...")
        btn_tag = "btn_browse_abc"
        dpg.add_button(label="Browse...", tag=btn_tag, width=95, callback=_on_browse_abc)
        style_button(btn_tag, variant="secondary")
    
    dpg.add_spacer(height=SPACING['md'])
    
    # MIDI Output file path with styled label and browse button
    create_label("MIDI Output File:", secondary=True)
    with dpg.group(horizontal=True):
        dpg.add_input_text(tag="input_midi_output", width=-101, hint="Output MIDI path...")
        btn_tag = "btn_browse_midi_out"
        dpg.add_button(label="Browse...", tag=btn_tag, width=95, callback=_on_browse_midi_output)
        style_button(btn_tag, variant="secondary")
    
    dpg.add_spacer(height=SPACING['lg'])
    
    # Quick actions section with styled header
    create_section_header("Quick Actions", level=2)
    
    with dpg.group(horizontal=True):
        btn_convert = "btn_convert_all"
        dpg.add_button(label="Convert All Tracks", tag=btn_convert, width=150, callback=_on_convert_all)
        style_button(btn_convert, variant="primary")
        
        btn_clear = "btn_clear_files"
        dpg.add_button(label="Clear Fields", tag=btn_clear, width=100, callback=_on_clear_fields)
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
    """Create MIDI Monitor tab content using MidiMonitor component."""
    
    # Use the MidiMonitor component for full functionality
    midi_monitor = get_midi_monitor()
    midi_monitor.create_widget()


def _create_ace_music_tab():
    """Create ACE-Music tab content using AceMusicConnection component."""
    
    # Use the AceMusicConnection component for full functionality
    ace_connection = get_ace_connection()
    ace_connection.create_widget()


def _create_piano_roll_tab():
    """Create Piano Roll tab content using PianoRoll component."""
    
    # Use the PianoRoll component for full functionality
    piano_roll = get_piano_roll()
    piano_roll.create_widget()


def _create_channel_map_tab():
    """Create FM-1 Channel Mapping tab using ChannelMapper component."""
    
    channel_mapper = get_channel_mapper()
    channel_mapper.create_widget()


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
    dpg.add_button(label="Convert All Tracks", tag=btn_convert, width=-1, callback=_on_convert_all)
    style_button(btn_convert, variant="primary")
    dpg.add_spacer(height=SPACING['sm'])
    
    btn_play = "btn_action_play"
    dpg.add_button(label="Play Current Track", tag=btn_play, width=-1, callback=_on_play_current)
    style_button(btn_play, variant="success")
    dpg.add_spacer(height=SPACING['sm'])
    
    btn_analyze = "btn_action_analyze"
    dpg.add_button(label="Analyze Current", tag=btn_analyze, width=-1, callback=_on_analyze_current)
    style_button(btn_analyze, variant="secondary")
    dpg.add_spacer(height=SPACING['sm'])
    
    # Playback status indicator
    dpg.add_text("Ready to play", tag="playback_status_text", color=get_color('text_secondary'))
    dpg.add_spacer(height=SPACING['lg'])
    
    # Configuration buttons with styled header
    create_section_header("Configuration", level=2)
    
    btn_save = "btn_save_config"
    dpg.add_button(label="Save Config", tag=btn_save, width=-1, callback=_on_save_config)
    style_button(btn_save, variant="primary")
    dpg.add_spacer(height=SPACING['sm'])
    
    btn_load = "btn_load_config"
    dpg.add_button(label="Load Config", tag=btn_load, width=-1, callback=_on_load_config)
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
    
    # Create file browser dialog (hidden initially)
    file_browser = get_file_browser()
    file_browser.create_widget()
    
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