"""Turn word-level timestamps into caption files (SRT, WebVTT, ASS).

The input is a list of words, each with ``text``, ``start`` and ``end``
in seconds — exactly what a Whisper transcription with word timestamps
produces. Captions are grouped into short chunks that read well on a
vertical video, and the ASS output carries karaoke timing so each word
lights up as it is spoken.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Word:
    text: str
    start: float
    end: float

    @classmethod
    def from_dict(cls, data: dict) -> "Word":
        return cls(
            text=str(data["text"]).strip(),
            start=float(data["start"]),
            end=float(data["end"]),
        )


@dataclass
class Caption:
    words: list[Word]

    @property
    def start(self) -> float:
        return self.words[0].start

    @property
    def end(self) -> float:
        return self.words[-1].end

    @property
    def text(self) -> str:
        return " ".join(word.text for word in self.words)


def group_words(
    words: list[Word],
    max_words: int = 4,
    max_chars: int = 28,
    max_duration: float = 2.4,
    pause_break: float = 0.45,
) -> list[Caption]:
    """Group words into caption chunks.

    A new caption starts when the chunk is full (word count, character
    count or duration) or when the speaker pauses for longer than
    ``pause_break`` seconds.
    """
    captions: list[Caption] = []
    current: list[Word] = []

    def flush() -> None:
        if current:
            captions.append(Caption(words=list(current)))
            current.clear()

    for word in words:
        if not word.text:
            continue
        if current:
            gap = word.start - current[-1].end
            chars = len(" ".join(w.text for w in current)) + 1 + len(word.text)
            duration = word.end - current[0].start
            if (
                gap > pause_break
                or len(current) >= max_words
                or chars > max_chars
                or duration > max_duration
            ):
                flush()
        current.append(word)
    flush()
    return captions


def _srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _vtt_time(seconds: float) -> str:
    return _srt_time(seconds).replace(",", ".")


def _ass_time(seconds: float) -> str:
    cs = int(round(seconds * 100))
    h, cs = divmod(cs, 360_000)
    m, cs = divmod(cs, 6_000)
    s, cs = divmod(cs, 100)
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def to_srt(captions: list[Caption]) -> str:
    blocks = []
    for i, cap in enumerate(captions, start=1):
        blocks.append(
            f"{i}\n{_srt_time(cap.start)} --> {_srt_time(cap.end)}\n{cap.text}\n"
        )
    return "\n".join(blocks)


def to_vtt(captions: list[Caption]) -> str:
    blocks = ["WEBVTT\n"]
    for cap in captions:
        blocks.append(
            f"{_vtt_time(cap.start)} --> {_vtt_time(cap.end)}\n{cap.text}\n"
        )
    return "\n".join(blocks)


_ASS_HEADER = """[Script Info]
Title: VoiceoverSync captions
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,64,&H00FFFFFF,&H0000D7FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,4,2,2,60,60,420,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def to_ass(captions: list[Caption]) -> str:
    """ASS with karaoke tags: each word fills as it is spoken."""
    lines = [_ASS_HEADER]
    for cap in captions:
        parts = []
        for word in cap.words:
            centiseconds = max(1, int(round((word.end - word.start) * 100)))
            parts.append(f"{{\\k{centiseconds}}}{word.text}")
        text = " ".join(parts)
        lines.append(
            f"Dialogue: 0,{_ass_time(cap.start)},{_ass_time(cap.end)},"
            f"Default,,0,0,0,,{text}"
        )
    return "\n".join(lines) + "\n"
