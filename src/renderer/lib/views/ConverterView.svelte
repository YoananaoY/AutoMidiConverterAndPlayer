<script lang="ts">
import { onMount } from 'svelte';
import { invokeTauri, isTauriEnvironment } from '../backend/runtime';
import { api } from '../backend';
import { libraryStore } from '../state/libraryStore.svelte';
import { uiStore } from '../state/uiStore.svelte';
import { notificationCenter } from '../ui/notificationCenter.svelte';
import Button from '../components/Common/Button.svelte';

interface ConversionResponse {
output_path: string;
}

const APP_TITLE = 'Auto MIDI Converter & Player';

let inputFilePath = $state<string>('');
let outputDirPath = $state<string>('C:\\Users\\Dżoana\\Documents\\midi');
let minDuration = $state<number>(0.11);

let includeVocals = $state<boolean>(true);
let includeOther = $state<boolean>(true);
let includeBass = $state<boolean>(true);
let includeDrums = $state<boolean>(false);

let isConverting = $state<boolean>(false);
let lastGeneratedMidi = $state<string>('');
let errorMessage = $state<string>('');

onMount(async () => {
document.title = APP_TITLE;
if (isTauriEnvironment) {
  try {
    const { getCurrentWindow } = await import('@tauri-apps/api/window');
    await getCurrentWindow().setTitle(APP_TITLE);
  } catch {
    // Fallback to document.title if window API is unavailable
  }
}
});

async function pickAudioFile() {
errorMessage = '';
if (!isTauriEnvironment) {
  errorMessage = 'File selection is available in the Tauri desktop app.';
  return;
}
const { open } = await import('@tauri-apps/plugin-dialog');
const selected = await open({
  multiple: false,
  filters: [{ name: 'Audio Files', extensions: ['mp3', 'wav', 'flac', 'ogg', 'm4a'] }],
});
if (typeof selected === 'string') {
  inputFilePath = selected;
} else if (Array.isArray(selected) && selected[0]) {
  inputFilePath = selected[0];
}
}

async function pickOutputFolder() {
errorMessage = '';
if (!isTauriEnvironment) return;
const { open } = await import('@tauri-apps/plugin-dialog');
const selected = await open({
  directory: true,
  multiple: false,
  title: 'Select output folder for .mid file',
});
if (typeof selected === 'string') {
  outputDirPath = selected;
} else if (Array.isArray(selected) && selected[0]) {
  outputDirPath = selected[0];
}
}

function getSelectedTracks(): string[] {
const tracks: string[] = [];
if (includeVocals) tracks.push('vocals');
if (includeOther) tracks.push('other');
if (includeBass) tracks.push('bass');
if (includeDrums) tracks.push('drums');
return tracks.length > 0 ? tracks : ['vocals', 'other'];
}

async function runConversion() {
errorMessage = '';
lastGeneratedMidi = '';

if (!inputFilePath.trim()) {
  errorMessage = 'Please select an audio file (e.g. MP3 or WAV) first.';
  return;
}
if (!outputDirPath.trim()) {
  errorMessage = 'Please provide an output folder for the generated .mid file.';
  return;
}

isConverting = true;
try {
  const res = await invokeTauri<ConversionResponse>('Converter', 'convert_audio_to_midi', {
    inputPath: inputFilePath,
    outputDir: outputDirPath,
    tracks: getSelectedTracks(),
    minDuration,
  });

  lastGeneratedMidi = res.output_path;
  notificationCenter.success('Conversion complete', `Created multitrack MIDI file: ${res.output_path}`);

  try {
    await api.library.importFiles([res.output_path]);
    await libraryStore.refreshSongs?.();
  } catch {
    // File is already saved on disk even if library auto-import requires manual refresh
  }
} catch (err) {
  errorMessage = err instanceof Error ? err.message : String(err);
} finally {
  isConverting = false;
}
}

function openTracksTab() {
uiStore.activeTab = 'tracks';
}
</script>

<div class="converter-view">
<header class="converter-header">
<h1>Auto MIDI Converter &amp; Player</h1>
<p>Multitrack audio-to-MIDI conversion (MP3/WAV) tailored for Heartopia instruments.</p>
</header>

<div class="card">
<h2>1. Input &amp; Output</h2>

<div class="field-row">
  <label class="field-label" for="audio-input">Source Audio File (MP3 / WAV)</label>
  <div class="input-group">
    <input id="audio-input" type="text" bind:value={inputFilePath} placeholder="C:\path\song.mp3" />
    <Button variant="secondary" onclick={pickAudioFile} disabled={isConverting}>Browse File</Button>
  </div>
</div>

<div class="field-row">
  <label class="field-label" for="output-dir">Output Folder (.mid)</label>
  <div class="input-group">
    <input id="output-dir" type="text" bind:value={outputDirPath} />
    <Button variant="secondary" onclick={pickOutputFolder} disabled={isConverting}>Browse Folder</Button>
  </div>
</div>
</div>

<div class="card">
<h2>2. MIDI Tracks</h2>

<div class="tracks-grid">
  <label class="track-item">
    <input type="checkbox" bind:checked={includeVocals} disabled={isConverting} />
    <span><strong>Vocals / Melody</strong> — main melody or vocal line</span>
  </label>

  <label class="track-item">
    <input type="checkbox" bind:checked={includeOther} disabled={isConverting} />
    <span><strong>Chords / Lead</strong> — chords, guitar, keys, synths (up to 3 notes)</span>
  </label>

  <label class="track-item">
    <input type="checkbox" bind:checked={includeBass} disabled={isConverting} />
    <span><strong>Bass</strong> — low bassline (single notes)</span>
  </label>

  <label class="track-item">
    <input type="checkbox" bind:checked={includeDrums} disabled={isConverting} />
    <span><strong>Drums</strong> — percussion track (optional)</span>
  </label>
</div>

<div class="field-row compact">
  <label class="field-label" for="min-dur">
    Minimum Note Duration: <strong>{minDuration.toFixed(2)} s</strong>
  </label>
  <input
    id="min-dur"
    type="range"
    min="0.06"
    max="0.25"
    step="0.01"
    bind:value={minDuration}
    disabled={isConverting}
  />
</div>
</div>

<div class="actions-bar">
<Button variant="primary" onclick={runConversion} disabled={isConverting}>
  {isConverting ? 'Processing...' : 'Convert to Multitrack MIDI'}
</Button>

{#if lastGeneratedMidi}
  <Button variant="secondary" onclick={openTracksTab}>Go to Tracks</Button>
{/if}
</div>

{#if errorMessage}
<div class="status-box error">
  <pre>{errorMessage}</pre>
</div>
{/if}

{#if lastGeneratedMidi}
<div class="status-box success">
  <div>Generated file: <code>{lastGeneratedMidi}</code></div>
  <div class="hint">
    Open the <strong>Tracks</strong> tab to assign Heartopia instruments to each track.
  </div>
</div>
{/if}

{#if isConverting}
<div class="loading-backdrop" role="dialog" aria-modal="true" aria-label="wait...">
  <div class="loading-modal">
    <div class="spotify-spinner" aria-hidden="true">
      <svg viewBox="0 0 64 64" fill="none">
        <circle cx="32" cy="32" r="29" fill="#191414" stroke="#1db954" stroke-width="2.5" />
        <path
          d="M17 24.5C26.5 21.8 38.5 22.2 47.5 27.6"
          stroke="#1db954"
          stroke-width="4.2"
          stroke-linecap="round"
        />
        <path
          d="M19.5 33.2C27.5 31 37.2 31.4 44.5 35.8"
          stroke="#1db954"
          stroke-width="3.8"
          stroke-linecap="round"
        />
        <path
          d="M22 41.4C28.5 39.7 36.2 40 42 43.5"
          stroke="#1db954"
          stroke-width="3.4"
          stroke-linecap="round"
        />
      </svg>
    </div>
    <div class="wait-text">wait...</div>
    <div class="sub-text">Demucs + Basic Pitch</div>
  </div>
</div>
{/if}
</div>

<style>
.converter-view {
position: relative;
display: flex;
flex-direction: column;
gap: 0.9rem;
padding: 1.1rem 1.4rem 3.5rem;
max-width: 860px;
max-height: 100%;
overflow-y: auto;
}

.converter-header h1 {
margin: 0 0 0.2rem;
font-size: 1.3rem;
}

.converter-header p {
margin: 0;
opacity: 0.8;
font-size: 0.86rem;
}

.card {
background: rgba(128, 128, 128, 0.12);
border-radius: 8px;
padding: 0.85rem 1rem;
}

.card h2 {
margin: 0 0 0.65rem;
font-size: 0.95rem;
}

.field-row {
display: flex;
flex-direction: column;
gap: 0.3rem;
margin-bottom: 0.65rem;
}

.field-row:last-child,
.field-row.compact {
margin-top: 0.7rem;
margin-bottom: 0;
}

.field-label {
font-size: 0.85rem;
font-weight: 500;
}

.input-group {
display: flex;
gap: 0.5rem;
}

.input-group input[type='text'] {
flex: 1;
padding: 0.4rem 0.6rem;
border-radius: 6px;
border: 1px solid rgba(128, 128, 128, 0.35);
background: rgba(255, 255, 255, 0.75);
color: #111;
}

.tracks-grid {
display: grid;
grid-template-columns: repeat(2, minmax(220px, 1fr));
gap: 0.5rem 1rem;
}

.track-item {
display: flex;
align-items: center;
gap: 0.45rem;
font-size: 0.86rem;
cursor: pointer;
}

.actions-bar {
display: flex;
align-items: center;
gap: 0.75rem;
padding-top: 0.25rem;
}

.status-box {
padding: 0.7rem 0.9rem;
border-radius: 8px;
font-size: 0.86rem;
}

.status-box.error {
background: rgba(220, 53, 69, 0.14);
border: 1px solid rgba(220, 53, 69, 0.45);
}

.status-box.error pre {
margin: 0;
white-space: pre-wrap;
font-size: 0.78rem;
}

.status-box.success {
background: rgba(46, 204, 113, 0.14);
border: 1px solid rgba(46, 204, 113, 0.45);
display: flex;
flex-direction: column;
gap: 0.25rem;
}

.hint {
opacity: 0.85;
font-size: 0.82rem;
}

.loading-backdrop {
position: fixed;
inset: 0;
z-index: 9999;
display: flex;
align-items: center;
justify-content: center;
background: rgba(0, 0, 0, 0.58);
backdrop-filter: blur(4px);
}

.loading-modal {
display: flex;
flex-direction: column;
align-items: center;
gap: 0.65rem;
padding: 1.6rem 2.2rem;
border-radius: 16px;
background: #181818;
color: #ffffff;
border: 1px solid rgba(29, 185, 84, 0.35);
box-shadow: 0 18px 48px rgba(0, 0, 0, 0.55);
}

.spotify-spinner {
width: 64px;
height: 64px;
animation: spin-spotify 1.35s linear infinite;
}

.spotify-spinner svg {
width: 100%;
height: 100%;
display: block;
}

.wait-text {
font-size: 1.15rem;
font-weight: 600;
letter-spacing: 0.04em;
color: #1db954;
}

.sub-text {
font-size: 0.78rem;
color: rgba(255, 255, 255, 0.72);
}

@keyframes spin-spotify {
from {
  transform: rotate(0deg);
}
to {
  transform: rotate(360deg);
}
}
</style>
