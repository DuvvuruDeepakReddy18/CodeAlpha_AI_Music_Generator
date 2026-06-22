"""CodeAlpha AI music generation task package."""

from .music_generation import MarkovMusicGenerator, MusicGenerationError, save_midi

__all__ = ["MarkovMusicGenerator", "MusicGenerationError", "save_midi"]
