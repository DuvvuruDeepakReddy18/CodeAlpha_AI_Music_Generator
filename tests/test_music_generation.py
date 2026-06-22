import tempfile
import unittest
from pathlib import Path

from music_generator.music_generation import MarkovMusicGenerator, save_midi


class MusicGenerationTests(unittest.TestCase):
    def test_generates_requested_number_of_notes(self):
        generator = MarkovMusicGenerator(order=2, random_seed=7)
        generator.fit(
            [
                ["C4", "D4", "E4", "G4", "E4", "D4"],
                ["C4", "E4", "G4", "B4", "G4", "E4"],
            ]
        )

        notes = generator.generate(length=12, seed_sequence=["C4", "D4"])

        self.assertEqual(len(notes), 12)
        self.assertTrue(all(isinstance(note, str) for note in notes))

    def test_saves_standard_midi_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            output_path = Path(tmp) / "sample.mid"

            save_midi(["C4", "E4", "G4", "C5"], output_path)

            data = output_path.read_bytes()
            self.assertTrue(data.startswith(b"MThd"))
            self.assertIn(b"MTrk", data)


if __name__ == "__main__":
    unittest.main()
