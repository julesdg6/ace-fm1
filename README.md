# ace-fm1

Convert ACE-Music ABC exports to MIDI files for FM-1 synthesizer firmwares, with playback and MCP server support.

![Main Window](docs/screenshots/main-window.png)
*GUI showing multi-track configuration with firmware settings*

![Files Tab](docs/screenshots/files-tab.png)
*File configuration tab for ABC input and MIDI output*

## Features

- **ABC → MIDI conversion**: Parse ACE-Music's ABC notation exports and convert to firmware-targeted MIDI files
- **Firmware profiles**: Support for multiple FM-1 firmwares (stock, Felucca, Optimist, FM1 Open)
- **MIDI playback**: Play converted MIDI files through system MIDI outputs
- **MCP server**: Run as a Model Context Protocol server for integration with AI tools

## Installation

```bash
cd ~/ace-fm1
python3 -m venv .venv
source .venv/bin/activate
pip install mido requests
```

For MCP server support:
```bash
pip install mcp
```

## Usage

### Convert ABC to MIDI

```bash
# Convert with default firmware (stock)
python3 ace_fm1.py convert song.abc

# Specify firmware target
python3 ace_fm1.py convert song.abc --firmware felucca

# Custom output path
python3 ace_fm1.py convert song.abc --output out.mid
```

### Play MIDI

```bash
# Analyze MIDI file structure
python3 ace_fm1.py play song.mid --analyze

# Play through system MIDI output
python3 ace_fm1.py play song.mid
```

### Run as MCP Server

```bash
python3 ace_fm1.py serve
```

The MCP server exposes these tools:
- `convert_abc`: Convert ABC file to MIDI
- `play_midi`: Play a MIDI file
- `analyze_midi`: Analyze MIDI structure
- `list_firmwares`: List available firmware targets

## Firmware Targets

| Firmware | Channels | Notes |
|----------|----------|-------|
| `stock` | 2 | M-VAVE stock firmware (DX7-compatible) |
| `felucca` | 1-4 | Felucca groovebox (multi-timbral) |
| `optimist` | 1-4 | Optimist groovebox (song position support) |
| `fm1open` | 1 | FM1 Open (full MIDI implementation) |

## ACE-Music Integration

Export ABC from ACE-Music service:

```bash
# Via CLI (on your server)
docker exec ace-music-container acemusic score song-id --format abc -o /tmp/song.abc

# Or via API
curl http://YOUR_SERVER_IP:23765/api/sessions/<song-id>/score?format=abc > song.abc
```

Then convert:
```bash
python3 ace_fm1.py convert song.abc --firmware felucca
```

## MIDI Playback Setup

For software playback, install a virtual MIDI synth:

```bash
# FluidSynth (recommended)
sudo apt install fluidsynth
fluidsynth -gi /usr/share/sounds/sf2/default-GM.sf2 &

# Or Timidity
sudo apt install timidity
timidity -iA &
```

Then `ace-fm1 play` will detect the virtual MIDI port.

## ABC Format Notes

ACE-Music exports ABC notation with:
- Two voices: "Vocal Melody" and "Inst. Melody"
- Chord symbols inline (`"Gm7"`, `"Dm7"`)
- Section markers (`% intro`, `% verse`)
- Tempo in header (`Q:1/4=133`)

The parser extracts instrumental melody lines and converts them to MIDI notes. Vocal lines are typically sparse in electronic music transcriptions.

## Examples

```bash
# Export Rome garage track from ACE-Music and convert
ssh root@YOUR_SERVER_IP "docker exec ace-music-container acemusic score 65aa9938 --format abc -o /tmp/rome.abc"
scp root@YOUR_SERVER_IP:/tmp/rome.abc .
python3 ace_fm1.py convert rome.abc --firmware optimist

# Analyze the result
python3 ace_fm1.py play rome.mid --analyze
```

## License

MIT

## See Also

- [ACE-Music](https://github.com/ACE-Music) - AI music generation
- [FM-1 Firmware Wiki](https://fm1-dev.github.io/wiki/) - FM-1 development resources
- [mido](https://mido.readthedocs.io/) - MIDI I/O library