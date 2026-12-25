# ace-fm1 GUI

A desktop application for configuring MIDI routes and FM-1 settings across multiple tracks, designed for ACE-Music → FM-1 workflows.

## Features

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

### MIDI Monitor
- View available MIDI output ports
- Monitor MIDI activity in real-time
- Refresh port list on demand

### Batch Operations
- Convert all enabled tracks at once
- Save/load complete project configurations
- Quick actions for common tasks

## Installation

```bash
cd ~/ace-fm1
source .venv/bin/activate
pip install python-rtmidi  # For MIDI port detection
```

## Launching the GUI

### Option 1: Using the launcher script
```bash
./launch-gui.sh
```

### Option 2: Manual launch
```bash
cd ~/ace-fm1
source .venv/bin/activate
export DISPLAY=:0  # Adjust if needed
python3 ace_fm1_gui.py
```

## Usage Guide

### Creating a New Project

1. **Add tracks** using the "+ Add" button in the left pane
2. **Select an ABC file** for each track using the "Browse..." button
3. **Choose firmware target** from the radio buttons in FM-1 Settings tab
4. **Configure MIDI settings** (channel, program, volume, pan)
5. **Set output path** for the converted MIDI file

### Converting Tracks

- **Single track**: Use "Convert All Tracks" to process all enabled tracks
- **Batch conversion**: Each track is processed independently with its own settings
- **Output files**: Saved to the specified MIDI output path or alongside the ABC file

### Working with ACE-Music

1. Generate a song in ACE-Music (via API or CLI)
2. Export the ABC score:
   ```bash
   docker exec ACE-Music-V1-Flash acemusic score <song-id> --format abc -o /tmp/song.abc
   ```
3. Load the ABC file into ace-fm1 GUI
4. Configure firmware settings and convert

### MIDI Monitoring

1. Switch to the "MIDI Monitor" tab
2. Click "Refresh" to see available MIDI ports
3. Select your virtual MIDI synth (e.g., FluidSynth)
4. Enable monitoring to see MIDI activity log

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

## Screenshots

*(Screenshots would go here in a real deployment)*

## Architecture

```
ace_fm1_gui.py (GUI)
    ├── TrackConfig (data model)
    ├── AceFM1GUI (main window)
    │   ├── Track list pane
    │   ├── Configuration tabs (Files, FM-1 Settings, MIDI Monitor)
    │   └── Actions pane
    └── Integration with ace_fm1.py (core logic)
```

The GUI imports the core conversion logic from `ace_fm1.py`, ensuring consistency between CLI and GUI workflows.

## Dependencies

- **Python 3.8+**
- **tkinter** (usually included with Python)
- **mido** — MIDI file handling
- **python-rtmidi** — MIDI port detection
- **ace_fm1.py** — Core conversion logic (in same directory)

## Troubleshooting

### "No display name and no $DISPLAY environment variable"
You're running on a headless system. Set the DISPLAY variable:
```bash
export DISPLAY=:0
./launch-gui.sh
```

### "ModuleNotFoundError: No module named 'rtmidi'"
Install the MIDI backend:
```bash
pip install python-rtmidi
```

### GUI doesn't show MIDI ports
Some Linux systems require additional setup for MIDI:
```bash
# Install ALSA utilities
sudo apt install alsa-utils

# Check MIDI devices
aconnect -l
```

## Future Enhancements

- Direct ACE-Music API integration (fetch songs by ID)
- Real-time MIDI playback within the GUI
- Drag-and-drop ABC files
- Project templates for common workflows
- MIDI effect routing (reverb, delay, etc.)
- Export to DAW project formats
- Batch processing with progress bars
- Undo/redo support

## License

MIT

## See Also

- [ace-fm1 CLI](README.md) — Command-line interface
- [ACE-Music](https://github.com/ACE-Music) — AI music generation
- [FM-1 Firmware Wiki](https://fm1-dev.github.io/wiki/) — FM-1 development resources