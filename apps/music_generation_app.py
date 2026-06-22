from pathlib import Path
import json
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))

import streamlit as st

from codealpha_ai.music_generation import MarkovMusicGenerator, save_midi


ROOT = Path(__file__).resolve().parents[1]
MELODY_PATH = ROOT / "data" / "sample_melodies.json"


st.set_page_config(page_title="CodeAlpha Music Generator", page_icon="AI", layout="centered")
st.title("Music Generation with AI")

payload = json.loads(MELODY_PATH.read_text(encoding="utf-8"))
length = st.slider("Number of notes", 8, 64, 24, step=4)
seed = st.text_input("Seed notes", value="C4 D4")
tempo = st.slider("Tempo BPM", 60, 180, 120, step=5)

if st.button("Generate MIDI", type="primary"):
    generator = MarkovMusicGenerator(order=2, random_seed=42)
    generator.fit(payload["melodies"])
    notes = generator.generate(length=length, seed_sequence=seed.split())
    output_path = ROOT / "outputs" / "generated_music.mid"
    save_midi(notes, output_path, tempo_bpm=tempo)

    st.code(" ".join(notes))
    st.download_button(
        "Download MIDI",
        data=output_path.read_bytes(),
        file_name="generated_music.mid",
        mime="audio/midi",
    )
