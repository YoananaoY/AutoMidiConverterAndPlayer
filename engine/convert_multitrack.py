import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pretty_midi
from basic_pitch import ICASSP_2022_MODEL_PATH
from basic_pitch.inference import predict


def run_demucs_separation(audio_path: Path, temp_dir: Path) -> dict[str, Path]:
    """Rozdziela plik audio na vocals, other, bass, drums za pomocą Demucs."""
    cmd = [
        sys.executable,
        "-m",
        "demucs",
        "-n",
        "htdemucs",
        "-o",
        str(temp_dir),
        str(audio_path),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    stems_dir = temp_dir / "htdemucs" / audio_path.stem
    stems = {}
    for stem_name in ("vocals", "other", "bass", "drums"):
        candidate = stems_dir / f"{stem_name}.wav"
        if candidate.exists():
            stems[stem_name] = candidate
    return stems


def filter_notes(
    notes: list[pretty_midi.Note],
    min_duration: float,
    max_polyphony: int,
    min_pitch: int = 21,
    max_pitch: int = 108,
) -> list[pretty_midi.Note]:
    valid = [
        n
        for n in notes
        if (n.end - n.start) >= min_duration and min_pitch <= n.pitch <= max_pitch
    ]
    valid.sort(key=lambda n: (n.start, -n.pitch))

    if max_polyphony <= 0:
        return valid

    active: list[pretty_midi.Note] = []
    selected: list[pretty_midi.Note] = []

    for note in valid:
        active = [n for n in active if n.end > note.start + 0.01]
        if len(active) < max_polyphony:
            selected.append(note)
            active.append(note)
        else:
            lowest = min(active, key=lambda n: n.pitch)
            if note.pitch > lowest.pitch:
                active.remove(lowest)
                if lowest in selected:
                    selected.remove(lowest)
                selected.append(note)
                active.append(note)

    selected.sort(key=lambda n: n.start)
    return selected


def transcribe_stem(
    stem_path: Path,
    track_name: str,
    gm_program: int,
    min_duration: float,
    max_polyphony: int,
    onset_threshold: float,
    frame_threshold: float,
    min_pitch: int = 21,
    max_pitch: int = 108,
    is_drum: bool = False,
) -> pretty_midi.Instrument:
    _, midi_data, _ = predict(
        str(stem_path),
        model_or_model_path=ICASSP_2022_MODEL_PATH,
        onset_threshold=onset_threshold,
        frame_threshold=frame_threshold,
        minimum_note_length=min_duration,
    )

    raw_notes: list[pretty_midi.Note] = []
    for inst in midi_data.instruments:
        raw_notes.extend(inst.notes)

    cleaned = filter_notes(
        raw_notes,
        min_duration=min_duration,
        max_polyphony=max_polyphony,
        min_pitch=min_pitch,
        max_pitch=max_pitch,
    )

    instrument = pretty_midi.Instrument(
        program=gm_program,
        is_drum=is_drum,
        name=track_name,
    )
    instrument.notes = cleaned
    return instrument


def convert_to_heartopia_midi(
    input_audio: Path,
    output_dir: Path,
    enabled_tracks: set[str],
    min_duration: float = 0.11,
) -> Path:
    if not input_audio.exists():
        raise FileNotFoundError(f"Nie znaleziono pliku: {input_audio}")

    temp_root = Path(tempfile.mkdtemp(prefix="heartopia_midi_"))
    try:
        stems = run_demucs_separation(input_audio, temp_root)
        pm = pretty_midi.PrettyMIDI()

        if "vocals" in enabled_tracks and "vocals" in stems:
            pm.instruments.append(
                transcribe_stem(
                    stem_path=stems["vocals"],
                    track_name="Vocals / Melody",
                    gm_program=0,
                    min_duration=min_duration,
                    max_polyphony=1,
                    onset_threshold=0.62,
                    frame_threshold=0.42,
                    min_pitch=48,
                    max_pitch=96,
                )
            )

        if "other" in enabled_tracks and "other" in stems:
            pm.instruments.append(
                transcribe_stem(
                    stem_path=stems["other"],
                    track_name="Chords / Lead",
                    gm_program=27,
                    min_duration=min_duration,
                    max_polyphony=3,
                    onset_threshold=0.58,
                    frame_threshold=0.38,
                    min_pitch=40,
                    max_pitch=96,
                )
            )

        if "bass" in enabled_tracks and "bass" in stems:
            pm.instruments.append(
                transcribe_stem(
                    stem_path=stems["bass"],
                    track_name="Bass",
                    gm_program=33,
                    min_duration=max(min_duration, 0.14),
                    max_polyphony=1,
                    onset_threshold=0.60,
                    frame_threshold=0.40,
                    min_pitch=28,
                    max_pitch=60,
                )
            )

        if "drums" in enabled_tracks and "drums" in stems:
            pm.instruments.append(
                transcribe_stem(
                    stem_path=stems["drums"],
                    track_name="Drums",
                    gm_program=0,
                    min_duration=0.08,
                    max_polyphony=2,
                    onset_threshold=0.65,
                    frame_threshold=0.45,
                    is_drum=True,
                )
            )

        output_dir.mkdir(parents=True, exist_ok=True)
        out_file = output_dir / f"{input_audio.stem}_heartopia.mid"
        pm.write(str(out_file))
        return out_file
    finally:
        shutil.rmtree(temp_root, ignore_errors=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_audio", type=Path)
    parser.add_argument("-o", "--output-dir", type=Path, required=True)
    parser.add_argument(
        "--tracks",
        type=str,
        default="vocals,other,bass",
        help="Lista tracków po przecinku: vocals,other,bass,drums",
    )
    parser.add_argument("--min-duration", type=float, default=0.11)
    args = parser.parse_args()

    selected = {t.strip().lower() for t in args.tracks.split(",") if t.strip()}
    result = convert_to_heartopia_midi(
        input_audio=args.input_audio,
        output_dir=args.output_dir,
        enabled_tracks=selected,
        min_duration=args.min_duration,
    )
    print(str(result.resolve()))


if __name__ == "__main__":
    main()