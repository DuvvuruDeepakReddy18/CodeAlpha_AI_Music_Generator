"""Small AI music generator and pure-Python MIDI writer."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import random
import re
import struct
from typing import DefaultDict, Iterable, List, Sequence, Tuple


NOTE_BASE = {
    "C": 0,
    "C#": 1,
    "DB": 1,
    "D": 2,
    "D#": 3,
    "EB": 3,
    "E": 4,
    "F": 5,
    "F#": 6,
    "GB": 6,
    "G": 7,
    "G#": 8,
    "AB": 8,
    "A": 9,
    "A#": 10,
    "BB": 10,
    "B": 11,
}


class MusicGenerationError(ValueError):
    """Raised when note training data or MIDI output is invalid."""


@dataclass
class MarkovMusicGenerator:
    order: int = 2
    random_seed: int | None = None

    def __post_init__(self) -> None:
        if self.order < 1:
            raise MusicGenerationError("Order must be at least 1.")
        self._rng = random.Random(self.random_seed)
        self._transitions: DefaultDict[Tuple[str, ...], List[str]] = defaultdict(list)
        self._states: List[Tuple[str, ...]] = []

    def fit(self, sequences: Iterable[Sequence[str]]) -> None:
        self._transitions.clear()
        for sequence in sequences:
            notes = [note.strip() for note in sequence if note.strip()]
            if len(notes) <= self.order:
                continue
            for index in range(len(notes) - self.order):
                state = tuple(notes[index : index + self.order])
                next_note = notes[index + self.order]
                self._transitions[state].append(next_note)

        self._states = list(self._transitions)
        if not self._states:
            raise MusicGenerationError("Training data must contain sequences longer than the model order.")

    def generate(self, length: int = 32, seed_sequence: Sequence[str] | None = None) -> List[str]:
        if length <= 0:
            raise MusicGenerationError("Generated length must be positive.")
        if not self._states:
            raise MusicGenerationError("Call fit() before generate().")

        if seed_sequence and len(seed_sequence) >= self.order:
            state = tuple(seed_sequence[-self.order :])
            if state not in self._transitions:
                state = self._rng.choice(self._states)
            output = list(seed_sequence[:length])
        else:
            state = self._rng.choice(self._states)
            output = list(state[:length])

        while len(output) < length:
            options = self._transitions.get(state)
            if not options:
                state = self._rng.choice(self._states)
                options = self._transitions[state]
            next_note = self._rng.choice(options)
            output.append(next_note)
            state = tuple(output[-self.order :])

        return output[:length]


def note_to_midi(note: str) -> int:
    match = re.fullmatch(r"([A-Ga-g])([#bB]?)(-?\d+)", note.strip())
    if not match:
        raise MusicGenerationError(f"Invalid note name: {note}")

    name = (match.group(1).upper() + match.group(2).upper()).replace("B", "B")
    octave = int(match.group(3))
    if name not in NOTE_BASE:
        raise MusicGenerationError(f"Unsupported note name: {note}")

    midi_number = (octave + 1) * 12 + NOTE_BASE[name]
    if not 0 <= midi_number <= 127:
        raise MusicGenerationError(f"Note out of MIDI range: {note}")
    return midi_number


def save_midi(
    notes: Sequence[str],
    output_path: str | Path,
    *,
    tempo_bpm: int = 120,
    ticks_per_beat: int = 480,
    note_ticks: int = 480,
) -> Path:
    if not notes:
        raise MusicGenerationError("At least one note is required to save MIDI.")
    if tempo_bpm <= 0:
        raise MusicGenerationError("Tempo must be positive.")

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    microseconds_per_beat = int(60_000_000 / tempo_bpm)
    track = bytearray()
    track.extend(_varlen(0))
    track.extend(b"\xff\x51\x03")
    track.extend(microseconds_per_beat.to_bytes(3, "big"))
    track.extend(_varlen(0))
    track.extend(bytes([0xC0, 0]))

    for note in notes:
        midi_note = note_to_midi(note)
        track.extend(_varlen(0))
        track.extend(bytes([0x90, midi_note, 96]))
        track.extend(_varlen(note_ticks))
        track.extend(bytes([0x80, midi_note, 64]))

    track.extend(_varlen(0))
    track.extend(b"\xff\x2f\x00")

    header = b"MThd" + struct.pack(">LHHH", 6, 0, 1, ticks_per_beat)
    midi = header + b"MTrk" + struct.pack(">L", len(track)) + bytes(track)
    output.write_bytes(midi)
    return output


def _varlen(value: int) -> bytes:
    if value < 0:
        raise MusicGenerationError("Delta time cannot be negative.")

    buffer = value & 0x7F
    value >>= 7
    encoded = [buffer]
    while value:
        buffer = (value & 0x7F) | 0x80
        encoded.insert(0, buffer)
        value >>= 7
    return bytes(encoded)
