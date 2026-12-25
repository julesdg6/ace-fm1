# ace-fm1 — Complete

## What Was Built

A Python CLI tool that converts ACE-Music ABC notation exports to MIDI files targeted at specific FM-1 synthesizer firmwares, with playback analysis and MCP server support.

## Location

`/home/julesd/ace-fm1/`

## Files

- **ace_fm1.py** (400 lines) — Main application with CLI, converter, player, and MCP server
- **README.md** — User documentation
- **test_ace_fm1.py** — Automated test suite (all 4 tests passing)
- **test_rome.abc** — Sample ABC file from Rome garage track
- **test_rome.mid** — Converted MIDI output (394 notes, 133 BPM)
- **.venv/** — Virtual environment with mido, requests, mcp installed

## Features

### 1. ABC → MIDI Conversion

Parses ACE-Music's ABC notation exports and converts to firmware-targeted MIDI:

```bash
python3 ace_fm1.py convert song.abc --firmware stock
python3 ace_fm1.py convert song.abc --firmware felucca -o output.mid
```

**Firmware targets:**
- `stock` — M-VAVE stock firmware (channel 2, DX7-compatible)
- `felucca` — Felucca groovebox (channels 1-4, multi-timbral)
- `optimist` — Optimist groovebox (channels 1-4, song position support)
- `fm1open` — FM1 Open (channel 1, full MIDI implementation)

### 2. MIDI Analysis & Playback

```bash
# Analyze structure without playing
python3 ace_fm1.py play song.mid --analyze

# Play through system MIDI output (requires virtual synth like fluidsynth)
python3 ace_fm1.py play song.mid
```

### 3. MCP Server

Runs as a Model Context Protocol server for AI tool integration:

```bash
python3 ace_fm1.py serve
```

Exposes 4 tools:
- `convert_abc_tool` — Convert ABC to MIDI
- `play_midi_tool` — Play MIDI file
- `analyze_midi_tool` — Analyze MIDI structure
- `list_firmwares_tool` — List available firmware targets

## Test Results

All 4 tests passing:
- ✓ Help command
- ✓ Convert ABC to MIDI (stock firmware)
- ✓ Analyze MIDI file (394 notes detected, 133 BPM)
- ✓ Convert for Felucca firmware

## ACE-Music Integration Workflow

1. **Generate song in ACE-Music:**
   ```bash
   # Via SSH tunnel to your server
   ssh -L 23765:127.0.0.1:23765 root@YOUR_SERVER_IP
   
   # Or use the API directly
   curl http://YOUR_SERVER_IP:23765/api/sessions -d '{"caption":"...", "lyrics":"..."}'
   ```

2. **Export ABC score:**
   ```bash
   docker exec ace-music-container acemusic score song-id --format abc -o /tmp/song.abc
   docker cp ace-music-container:/tmp/song.abc .
   ```

3. **Convert to MIDI:**
   ```bash
   python3 ace_fm1.py convert song.abc --firmware felucca
   ```

4. **Load into FM-1 or analyze:**
   ```bash
   python3 ace_fm1.py play song.mid --analyze
   ```

## Technical Details

### ABC Parser
- Handles ACE-Music's two-voice format (Vocal + Instrumental)
- Extracts instrumental melody lines
- Skips rests (z/Z) and chord symbols
- Converts ABC pitch notation to MIDI note numbers
- Parses tempo from header (`Q:1/4=133`)

### MIDI Exporter
- Uses `mido` library for MIDI file creation
- Firmware-specific channel routing
- Program change messages at track start
- Tempo meta events
- 480 ticks per quarter note (standard)

### MCP Server
- Uses MCP v2.x with `MCPServer` class
- Runs over stdio transport
- Tools defined with `@mcp.tool()` decorators
- Integrates with Claude, Cursor, or any MCP-compatible client

## Example: Rome Garage Track

```bash
# Export from ACE-Music (song ID: 65aa9938)
ssh root@YOUR_SERVER_IP "docker exec ace-music-container acemusic score 65aa9938 --format abc -o /tmp/rome.abc"
scp root@YOUR_SERVER_IP:/tmp/rome.abc .

# Convert for Optimist firmware
python3 ace_fm1.py convert rome.abc --firmware optimist

# Analyze result
python3 ace_fm1.py play rome.mid --analyze
# Output: Track 0, 394 notes, 133 BPM
```

## Dependencies

Installed in `.venv/`:
- `mido` — MIDI I/O library
- `requests` — HTTP client (for future ACE-Music API integration)
- `mcp` — Model Context Protocol SDK (v2.x)

## Future Enhancements

- Direct ACE-Music API integration (fetch ABC via HTTP instead of manual export)
- Better ABC parsing (handle chords, multiple voices properly)
- Voice assignment per firmware (map vocal/instrumental to different channels)
- MIDI file merging (combine multiple ABC exports)
- Real-time playback with software synth fallback

## Usage in Zynthian-rs Context

This tool bridges ACE-Music's AI-generated compositions to the FM-1 hardware ecosystem:

1. **Composition**: Generate ideas in ACE-Music (reggae, garage, ambient, etc.)
2. **Transcription**: Export ABC notation with melody and chords
3. **Conversion**: Transform to firmware-specific MIDI
4. **Synthesis**: Load into FM-1 running Felucca/Optimist/FM1 Open
5. **Performance**: Play live or record through the hardware synth

The MCP server allows AI assistants to directly convert and analyze MIDI files during conversations, enabling workflows like:
- "Convert that reggae track I just generated for the Felucca firmware"
- "Analyze the MIDI structure of the Rome garage song"
- "List which firmwares support multi-timbral playback"

## License

MIT