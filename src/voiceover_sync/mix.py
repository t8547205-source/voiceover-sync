"""Mix narration over background music with automatic ducking (ffmpeg).

The music drops under the voice while someone is speaking and comes back
up in the pauses — the sidechain-compression trick every editor does by
hand, done in one command.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def mix_with_ducking(
    narration: str | Path,
    music: str | Path,
    output: str | Path,
    music_volume: float = 0.35,
) -> Path:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found on PATH; install ffmpeg first.")

    # Split the narration: one copy is heard, the other keys the
    # sidechain compressor that ducks the music.
    filter_graph = (
        "[0:a]asplit=2[voice][key];"
        f"[1:a]volume={music_volume}[music];"
        "[music][key]sidechaincompress=threshold=0.02:ratio=8:"
        "attack=20:release=300[ducked];"
        "[voice][ducked]amix=inputs=2:duration=first:dropout_transition=0[out]"
    )
    cmd = [
        ffmpeg, "-y",
        "-i", str(narration),
        "-stream_loop", "-1", "-i", str(music),
        "-filter_complex", filter_graph,
        "-map", "[out]",
        str(output),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed:\n{result.stderr[-2000:]}")
    return Path(output)
