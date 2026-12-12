"""Command line interface for VoiceoverSync."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .captions import Word, group_words, to_ass, to_srt, to_vtt
from .cues import build_cues, cues_to_markdown


def _load_words(path: Path) -> list[Word]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("words", [])
    return [Word.from_dict(item) for item in data]


def _write_captions(words: list[Word], out_dir: Path, stem: str) -> None:
    captions = group_words(words)
    (out_dir / f"{stem}.srt").write_text(to_srt(captions), encoding="utf-8")
    (out_dir / f"{stem}.vtt").write_text(to_vtt(captions), encoding="utf-8")
    (out_dir / f"{stem}.ass").write_text(to_ass(captions), encoding="utf-8")


def _write_cues(words: list[Word], out_dir: Path, stem: str) -> None:
    cues = build_cues(words)
    (out_dir / f"{stem}-cues.json").write_text(
        json.dumps(cues, indent=2), encoding="utf-8"
    )
    (out_dir / f"{stem}-cues.md").write_text(
        cues_to_markdown(cues), encoding="utf-8"
    )


def cmd_transcribe(args: argparse.Namespace) -> int:
    from .transcribe import transcribe

    words = transcribe(args.audio, model_name=args.model)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(args.audio).stem
    (out_dir / f"{stem}-words.json").write_text(
        json.dumps(
            [{"text": w.text, "start": round(w.start, 3), "end": round(w.end, 3)}
             for w in words],
            indent=2,
        ),
        encoding="utf-8",
    )
    _write_captions(words, out_dir, stem)
    _write_cues(words, out_dir, stem)
    print(f"{len(words)} words -> captions + cue sheet in {out_dir}/")
    return 0


def cmd_captions(args: argparse.Namespace) -> int:
    words = _load_words(Path(args.words))
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(args.words).stem.replace("-words", "")
    _write_captions(words, out_dir, stem)
    _write_cues(words, out_dir, stem)
    print(f"{len(words)} words -> captions + cue sheet in {out_dir}/")
    return 0


def cmd_mix(args: argparse.Namespace) -> int:
    from .mix import mix_with_ducking

    out = mix_with_ducking(
        args.narration, args.music, args.out, music_volume=args.volume
    )
    print(f"mixed audio written to {out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="voiceover-sync",
        description="Word-synced captions, cue sheets and ducked music "
                    "from your own voiceover. Local, free, no API keys.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("transcribe", help="voiceover audio -> captions + cues")
    p.add_argument("audio", help="voiceover file (.wav/.mp3/.m4a)")
    p.add_argument("--out", default="out", help="output folder (default: out)")
    p.add_argument("--model", default="small.en",
                   help="faster-whisper model (default: small.en)")
    p.set_defaults(func=cmd_transcribe)

    p = sub.add_parser("captions", help="words.json -> captions + cues")
    p.add_argument("words", help="words.json from any Whisper tool")
    p.add_argument("--out", default="out", help="output folder (default: out)")
    p.set_defaults(func=cmd_captions)

    p = sub.add_parser("mix", help="narration + music -> ducked mix (ffmpeg)")
    p.add_argument("narration")
    p.add_argument("music")
    p.add_argument("--out", default="mix.wav")
    p.add_argument("--volume", type=float, default=0.35,
                   help="music volume before ducking (default: 0.35)")
    p.set_defaults(func=cmd_mix)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (RuntimeError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
