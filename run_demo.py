from pathlib import Path
import json

from music_generator.music_generation import MarkovMusicGenerator, save_midi


def main() -> None:
    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)
    melodies = json.loads((Path("data") / "sample_melodies.json").read_text(encoding="utf-8"))
    generator = MarkovMusicGenerator(order=2, random_seed=42)
    generator.fit(melodies["melodies"])
    notes = generator.generate(length=24, seed_sequence=["C4", "D4"])
    save_midi(notes, output_dir / "generated_music.mid")
    (output_dir / "generated_notes.txt").write_text(" ".join(notes), encoding="utf-8")
    print(f"Generated MIDI written to {output_dir / 'generated_music.mid'}")


if __name__ == "__main__":
    main()
