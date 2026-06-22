# CodeAlpha_AI_Music_Generator

Music Generation with AI for the CodeAlpha Artificial Intelligence internship.

## Features

- Trains a Markov sequence model on note patterns
- Generates new musical note sequences
- Saves generated music as a standard MIDI file
- Streamlit interface with note length and tempo controls
- Unit tests for generation and MIDI file output

## Run Tests

```powershell
python -m unittest discover -s tests -v
```

## Run Demo

```powershell
python run_demo.py
```

Demo outputs are written to:

- `outputs/generated_notes.txt`
- `outputs/generated_music.mid`

## Run UI

```powershell
python -m pip install -r requirements.txt
streamlit run apps/music_generation_app.py
```

## Files

- `codealpha_ai/music_generation.py` - music model and MIDI writer
- `data/sample_melodies.json` - sample note sequences
- `apps/music_generation_app.py` - Streamlit interface
- `tests/test_music_generation.py` - automated tests
