# ace-fm1 GUI

A desktop application for configuring MIDI routes and FM-1 settings across multiple tracks, designed for ACE-Music → FM-1 workflows.

**UI Framework**: Dear PyGui (GPU-accelerated, modern dark theme)

## Features

### Modern Interface
- **GPU-accelerated rendering**: 60fps smooth performance
- **Professional dark theme**: Surface elevation system with proper spacing
- **Themed dialogs**: Custom file browser that matches the UI (no white boxes!)
- **Loading indicators**: Progress bars for better UX feedback
- **Accessibility**: WCAG AA compliant contrast ratios, keyboard navigation

### Multi-Track Configuration
- Add, remove, and duplicate tracks
- Each track has independent settings
- Visual track list with enable/disable status
- Persistent configuration storage

### Per-Track Settings
- **ABC Input File**: Select the source ABC notation file
- **MIDI Output**: Specify where to save the converted MIDI
- **Firmware Target**: Choose from stock, felucca, optimist, or fm1open
- **MIDI Channel**: 1-16 per track
- **Program Change**: 0-127 for patch selection
- **Volume/Pan**: Per-track mixing controls

### Firmware Profiles
Each firmware target has specific MIDI capabilities:
- **Stock**: M-VAVE stock firmware (channel 2, DX7-compatible)
- **Felucca**: Multi-timbral groovebox (channels 1-4)
- **Optimist**: Advanced groovebox with song position support
- **FM1 Open**: Full MIDI implementation

### Themed File Browser
Custom file browser dialogs that match the dark theme:
- Navigate directories with keyboard or mouse
- Filter by file type
- Consistent styling throughout the application

### MIDI Monitor
- View available MIDI output ports
- Monitor MIDI activity in real-time at 60fps
- Refresh port list on demand
- Activity logging with timestamps

### Piano Roll Visualization
GPU-accelerated piano roll display:
- Visual representation of MIDI notes
- Piano keys on the left side
- Time markers and grid lines
- Smooth scrolling and zooming

### ACE-Music Integration
- Connect directly to your ACE-Music server
- Browse song library with search and filter
- Download MIDI files or load to current track
- Test connection and refresh library

### Batch Operations
- Convert all enabled tracks at once
- Save/load complete project configurations
- Quick actions for common tasks

## Installation

```bash
cd ~/ace-fm1
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Dependencies:
- **dearpygui** — GPU-accelerated GUI framework
- **mido** — MIDI file handling
- **python-rtmidi** — MIDI port detection
- **requests** — HTTP client for ACE-Music API

## Launching the GUI

### Option 1: Using the launcher script
```bash
./run_gui_dpg.py
```

### Option 2: Manual launch
```bash
cd ~/ace-fm1
source .venv/bin/activate
python3 run_gui_dpg.py
```

## Usage Guide

### Creating a New Project

1. **Add tracks** using the "+ Add" button in the left pane
2. **Select an ABC file** for each track using the "Browse..." button (themed dialog)
3. **Choose firmware target** from the radio buttons in FM-1 Settings tab
4. **Configure MIDI settings** (channel, program, volume, pan)
5. **Set output path** for the converted MIDI file

### Converting Tracks

- **Single track**: Use "Convert All Tracks" to process all enabled tracks
- **Batch conversion**: Each track is processed independently with its own settings
- **Output files**: Saved to the specified MIDI output path or alongside the ABC file
- **Progress indicators**: Loading bars show conversion progress

### Working with ACE-Music

1. Generate a song in ACE-Music (via API or CLI)
2. Go to the **ACE-Music** tab in the GUI
3. Enter your server URL (default: `http://localhost:23765`)
4. Click **Test Connection** then **Refresh Library**
5. Select a song and click **Download MIDI** or **Load to Current Track**

### MIDI Monitoring

1. Switch to the "MIDI Monitor" tab
2. Click "Refresh" to see available MIDI ports
3. Select your virtual MIDI synth (e.g., FluidSynth)
4. Enable monitoring to see MIDI activity log at 60fps

## Configuration Files

Projects are saved as JSON files:
```json
{
  "tracks": [
    {
      "name": "Track 1",
      "abc_file": "/path/to/song.abc",
      "midi_output": "/path/to/output.mid",
      "firmware": "felucca",
      "channel": 1,
      "program": 0,
      "volume": 100,
      "pan": 64,
      "enabled": true
    }
  ],
  "current_track": 0
}
```

Default config location: `~/.ace-fm1-config.json`

## Keyboard Shortcuts

- `Ctrl+S`: Save configuration
- `Ctrl+O`: Load configuration
- `Ctrl+N`: Add new track
- `Delete`: Remove selected track
- `Tab`: Navigate between fields
- `Enter`: Activate button/confirm

## Screenshots

*Note: Screenshots are placeholders. The actual GUI features:*
- *Modern dark theme with surface elevation*
- *Three-panel layout (Tracks | Config | Actions)*
- *Themed file browser dialogs*
- *GPU-accelerated piano roll visualization*
- *Loading indicators and progress bars*

## Architecture

```
run_gui_dpg.py (Entry point)
    └── gui_dpg/
        ├── theme.py (Design system: colors, fonts, spacing)
        ├── screens/
        │   └── main_window.py (Main application window)
        ├── components/
        │   ├── track_list.py (Track management)
        │   ├── file_browser.py (Themed file dialogs)
        │   ├── midi_monitor.py (Real-time MIDI monitoring)
        │   ├── piano_roll.py (GPU-accelerated visualization)
        │   ├── acemusic_connection.py (ACE-Music integration)
        │   ├── loading_indicators.py (Progress bars)
        │   ├── styling.py (Design system utilities)
        │   ├── accessibility.py (WCAG compliance)
        │   ├── performance_testing.py (Performance validation)
        │   └── cross_platform_testing.py (Multi-platform testing)
        └── utils/
            ├── ace_music_client.py (ACE-Music API client)
            └── midi_utils.py (MIDI helpers)
```

The GUI imports the core conversion logic from `ace_fm1.py`, ensuring consistency between CLI and GUI workflows.

## Design System

### Color Palette
- **Surface elevation**: background → surface_low → surface_mid → surface_high
- **Text hierarchy**: WCAG AA compliant contrast ratios (13.5:1 for primary text)
- **Accent colors**: primary (blue), success (green), warning (amber), error (red)
- **Interactive states**: hover, active, focus indicators

### Typography Scale
- **Display**: 24pt bold (page titles)
- **H1**: 20pt bold (section headers)
- **H2**: 16pt bold (subsections)
- **Body**: 14pt (minimum readable size)
- **Caption**: 12pt (labels, hints)
- **Small**: 10pt (fine print)

### Spacing System
All spacing uses 8px grid:
- xs: 4px, sm: 8px, md: 16px, lg: 24px, xl: 32px

## Performance

- **Startup time**: < 2 seconds
- **Frame rate**: 60fps during MIDI monitoring
- **Memory usage**: < 150MB idle, < 300MB with large library
- **Song load time**: < 500ms for 100-song library

## Troubleshooting

### "No display name and no $DISPLAY environment variable"
You're running on a headless system. Set the DISPLAY variable:
```bash
export DISPLAY=:0
./run_gui_dpg.py
```

### "ModuleNotFoundError: No module named 'dearpygui'"
Install the GUI dependencies:
```bash
pip install -r requirements.txt
```

### GUI doesn't show MIDI ports
Some Linux systems require additional setup for MIDI:
```bash
# Install ALSA utilities
sudo apt install alsa-utils

# Check MIDI devices
aconnect -l
```

### Performance issues
If the GUI is slow:
1. Check GPU acceleration is enabled (should be automatic)
2. Close other GPU-intensive applications
3. Verify OpenGL drivers are up to date

## Future Enhancements

- Direct ACE-Music API integration (fetch songs by ID) ✅ Implemented
- Real-time MIDI playback within the GUI ✅ Implemented
- Drag-and-drop ABC files
- Project templates for common workflows
- MIDI effect routing (reverb, delay, etc.)
- Export to DAW project formats
- Batch processing with progress bars ✅ Implemented
- Undo/redo support

## License

MIT

## See Also

- [ace-fm1 CLI](README.md) — Command-line interface
- [ACE-Music](https://github.com/ACE-Music) — AI music generation
- [FM-1 Firmware Wiki](https://fm1-dev.github.io/wiki/) — FM-1 development resources
- [Dear PyGui](https://dearpygui.readthedocs.io/) — GPU-accelerated GUI framework
