<div align="center">
  <br>
  <p>
    <!-- Replace the link below with your project logo/banner -->
    <a href="https://github.com/YOUR_USERNAME/AutoMidiConverterAndPlayer">
      <img src="https://raw.githubusercontent.com/YOUR_USERNAME/AutoMidiConverterAndPlayer/main/assets/banner.png" width="500" alt="Auto MIDI Converter and Player" />
    </a> 
  </p>
  <p>
    <a href="https://github.com/YOUR_USERNAME/AutoMidiConverterAndPlayer/releases/latest">
      <img alt="Release" src="https://img.shields.io/github/v/release/YOUR_USERNAME/AutoMidiConverterAndPlayer?color=35566D&label=Release">
    </a>
    <a href="https://github.com/YOUR_USERNAME/AutoMidiConverterAndPlayer/releases">
      <img alt="Downloads" src="https://img.shields.io/github/downloads/YOUR_USERNAME/AutoMidiConverterAndPlayer/total?label=Downloads&color=2b7a78">
    </a>
    <a href="LICENSE">
      <img alt="License" src="https://img.shields.io/github/license/YOUR_USERNAME/AutoMidiConverterAndPlayer?color=4a5568">
    </a>
  </p>
</div>

<div align="center">
  <p><strong>A versatile audio/sheet-to-MIDI converter and automated key player for in-game instruments.</strong></p>
  <i>If you like this project, consider leaving a 🌟 star on the repository or supporting its development!</i>
</div>
<br/>

---

### Supported Games and Instruments

| Game | Bundled Instruments |
| --- | --- |
| **Genshin Impact** | Lyre, Floral Zither, Vintage Lyre, Nightwind Horn, Ukulele, and more |
| **Wuthering Waves** | 21-key layout |
| **Sky: Children of the Light** | String, keyboard, wind, and percussion instruments |
| **Roblox** | Piano (61-key and 88-key) |
| **Where Winds Meet** | Guqin |
| **Heartopia** | Piano variations, string, and wind instruments (2-row and 3-row layouts) |
| **Core Keeper** | Pocket Piano, Drumkit, Cello, Harp, Flute, Ocarina |
| **Harry Potter: Magic Awakened** | Piano (14-key and 36-key) |

> **Custom Configurations:** You can easily add new games and custom key mappings in the configuration files.

---

 ## Quick Start

1. Download and launch the latest release from the [Releases][releases] tab.
2. Select your game, instrument, and keyboard layout (e.g., QWERTY, QWERTZ, AZERTY), making sure they match the instrument open in your game.
3. Import or convert a song:
   - Add existing `.mid` / `.midi` files, or
   - Use the built-in Converter to turn audio files (`.mp3`, `.wav`, `.ogg`) or sheet music into a ready-to-play MIDI file.
4. Select tracks: Toggle the main melody or accompaniment parts you want to play.
5. Preview in Listen Mode: Hear the song through your speakers before jumping into the game, and adjust transposition and tempo.
6. Play in-game: Open the instrument in-game, turn off *Listen Mode*, and click Play (or press your hotkey).

---

## Key Features

### 1. Built-in MIDI Converter (Audio → MIDI)
- Audio-to-MIDI conversion: Turn `.mp3`, `.wav`, or `.flac` recordings directly into MIDI tracks ready for in-game playback.
- Smart note cleanup: Automatic noise filtering, rhythm quantization, and merging overlapping notes of the same pitch.
- Quick preview and export: Save converted songs as standard `.mid` files for use in any other music software.

### 2. Fit Songs to Game Limitations
- Smart transpose and Auto-Correct: Automatically adjust octaves and accidentals (sharps and flats) for instruments with limited note ranges.
- Note duration control (Hold Notes & Tap Threshold): Choose between short key taps and holding keys for longer notes.
- Per-song and per-instrument settings: Remembers tempo (BPM), key offset, and track settings separately for each instrument.
- Chord and fret mode support: Dedicated controls for string instruments and multi-row layouts.

### 3. Audio Preview & MIDI Controller Support
- Listen Mode: Play through bundled SoundFonts (`.sf2`) in two modes: *Game Preview* (how it will sound in-game) and *Full Chromatic* (original MIDI pitches).
- Connect your own MIDI keyboard / controller: Play live on a physical MIDI instrument and map incoming notes to in-game key presses.

### 4. Library, Queue & Convenience
- Library management: Folder scanning, search, sorting, and custom playback queues with repeat and shuffle.
- Global hotkeys: Control playback (Play / Pause / Next Track / Speed) without minimizing your game.
- System tray & themes: Minimize to the tray, switch between light and dark themes, and customize the accent color.

---

## Screenshots

<!-- Insert screenshots of your app here -->
![Main converter and player window](assets/screenshot-main.png)

---

## System Requirements & Permissions

- Windows 10 / 11: Running as Administrator is recommended if the game runs with elevated privileges (otherwise Windows may block simulated key presses).
- Linux (X11 / Wayland): On Wayland, grant permission via the *Remote Desktop* portal and switch to the game window after starting playback.
- macOS: On first launch, allow the app in *System Settings → Privacy & Security* and enable it under *Accessibility*.

---

## Build from Source

### Requirements
- [Git](https://git-scm.com)
- [Node.js](https://nodejs.org) / [Python](https://www.python.org) / [Rust](https://www.rust-lang.org) *(adjust according to your tech stack)*

### Installation and Run

```bash
# Clone the repository
git clone [https://github.com/YOUR_USERNAME/AutoMidiConverterAndPlayer.git](https://github.com/YOUR_USERNAME/AutoMidiConverterAndPlayer.git)
cd AutoMidiConverterAndPlayer

# Install dependencies
npm install   # or: pip install -r requirements.txt / pnpm install

# Run in development mode
npm run dev   # or: python main.py

# Build production release
npm run build
