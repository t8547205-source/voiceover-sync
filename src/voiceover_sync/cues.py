"""Build an editing cue sheet from word timestamps.

Faceless-short editors place cuts and sound effects by ear, guessing at
seconds. A cue sheet removes the guessing: every line start, every pause
and every emphasis word gets an exact time, so cuts, whooshes and pops
land on the voice instead of near it.
"""

from __future__ import annotations

from .captions import Word

# Words that usually carry the punch of a line; a pop/thud lands well here.
EMPHASIS_HINTS = {
    "never", "always", "stop", "wait", "suddenly", "secret", "free",
    "wrong", "dead", "alive", "inside", "outside", "first", "last",
}


def build_cues(words: list[Word], pause_threshold: float = 0.45) -> list[dict]:
    """Return cue dicts: ``{"time", "type", "note"}`` sorted by time."""
    cues: list[dict] = []
    if not words:
        return cues

    cues.append({"time": round(words[0].start, 3), "type": "line_start",
                 "note": f"first line starts: '{words[0].text}'"})

    for prev, word in zip(words, words[1:]):
        gap = word.start - prev.end
        if gap > pause_threshold:
            cues.append({
                "time": round(max(0.0, word.start - 0.08), 3),
                "type": "whoosh",
                "note": f"cut whoosh just before '{word.text}'",
            })
            cues.append({
                "time": round(word.start, 3),
                "type": "line_start",
                "note": f"new line after {gap:.2f}s pause: '{word.text}'",
            })
        clean = word.text.strip(".,!?;:\"'").lower()
        if clean in EMPHASIS_HINTS:
            cues.append({
                "time": round(word.start, 3),
                "type": "pop",
                "note": f"emphasis word: '{word.text}'",
            })

    cues.sort(key=lambda cue: cue["time"])
    return cues


def cues_to_markdown(cues: list[dict]) -> str:
    lines = ["# Cue sheet", "", "| Time (s) | Type | Note |", "|---:|---|---|"]
    for cue in cues:
        lines.append(f"| {cue['time']:.3f} | {cue['type']} | {cue['note']} |")
    return "\n".join(lines) + "\n"
