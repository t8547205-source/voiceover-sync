# VoiceoverSync

**Word-synced captions, editing cue sheets and ducked music — from your own
voiceover, locally, for free.**

Faceless-short creators record the voice first, then spend longer than the
recording itself nudging captions, cuts and sound effects by ear, guessing
at seconds. VoiceoverSync removes the guessing: it reads the exact start
and end time of every spoken word and builds everything from those times.
Captions never come early or late, because nothing is estimated.

No API keys. No uploads. Your voice never leaves your computer.

![VoiceoverSync demo](assets/demo.gif)

## What it makes

From one voiceover file you get:

- **Captions** — `captions.srt`, `captions.vtt`, and `captions.ass` with
  karaoke timing (each word lights up as it is spoken, ready for
  ffmpeg/CapCut-style vertical videos).
- **A cue sheet** — `cues.json` + `cues.md`: every line start, every pause
  (with a whoosh placed 0.08 s before the cut) and every emphasis word,
  each with an exact time. Place cuts and SFX on the voice, not near it.
- **A ducked mix** — narration over background music that automatically
  drops under the voice and comes back up in the pauses (ffmpeg
  sidechain compression).

## Install

```bash
pip install voiceover-sync            # captions + cues + mix
pip install "voiceover-sync[transcribe]"   # + local Whisper transcription
```

You also need `ffmpeg` on your PATH for the `mix` command.

## Use

```bash
# Voiceover in, everything out (transcribes locally with faster-whisper)
voiceover-sync transcribe my-voiceover.wav --out out/

# Already have word timestamps from another Whisper tool?
voiceover-sync captions words.json --out out/

# Narration over music, ducked automatically
voiceover-sync mix narration.wav music.mp3 --out mix.wav
```

Try it without recording anything:

```bash
voiceover-sync captions examples/words.json --out out/
cat out/words-cues.md
```

## How it works

1. **Transcribe** — faster-whisper (`small.en` by default) writes every
   word with a start and end time.
2. **Group** — words are chunked into short captions (max 4 words /
   28 chars / 2.4 s, breaking early on natural pauses).
3. **Cue** — pauses become cut points, emphasis words become pop points.
4. **Mix** — ffmpeg sidechain compression ducks the music under the voice.

## Why

I make faceless shorts. The voiceover is the one thing that is already
perfect when I record it — everything else should lock to it, not the
other way around. This tool is that lock.

## Roadmap

- [ ] Burn captions into a vertical MP4 in one command
- [ ] Urdu/Hindi voiceover presets (model + caption chunking)
- [ ] SFX placement: render whoosh/pop cues directly into the mix
- [ ] GUI for non-technical creators

## Contributing

Issues and pull requests are welcome. Please include a small `words.json`
that reproduces caption problems — it makes fixes fast.

## License

MIT — see [LICENSE](LICENSE).
