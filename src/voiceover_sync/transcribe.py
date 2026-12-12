"""Transcribe a voiceover into word-level timestamps with faster-whisper.

faster-whisper is an optional dependency: the caption and cue tools work
from any ``words.json`` file, so this module is only needed when you want
VoiceoverSync to do the transcription itself. Everything runs locally —
no API key, no uploads.
"""

from __future__ import annotations

from pathlib import Path

from .captions import Word


def transcribe(audio_path: str | Path, model_name: str = "small.en") -> list[Word]:
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError(
            "faster-whisper is not installed. Install it with:\n"
            "  pip install 'voiceover-sync[transcribe]'\n"
            "or bring your own words.json from any Whisper tool."
        ) from exc

    model = WhisperModel(model_name, device="auto", compute_type="auto")
    segments, _info = model.transcribe(
        str(audio_path), word_timestamps=True, vad_filter=True
    )
    words: list[Word] = []
    for segment in segments:
        for word in segment.words or []:
            text = word.word.strip()
            if text:
                words.append(Word(text=text, start=word.start, end=word.end))
    return words
