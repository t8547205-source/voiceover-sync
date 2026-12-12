#!/usr/bin/env python3
"""Render the README demo GIF/MP4 for VoiceoverSync (Pillow + ffmpeg)."""
import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
WORDS = json.loads((ROOT / "examples" / "words.json").read_text())
W, H, FPS, DUR = 960, 540, 12, 7.5
BG = (13, 17, 23)
PANEL = (22, 27, 34)
BORDER = (48, 54, 61)
TEXT = (230, 237, 243)
MUTED = (139, 148, 158)
ACCENT = (255, 210, 63)
GREEN = (63, 185, 80)
BLUE = (88, 166, 255)

F = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def chunks():
    out, cur = [], []
    for w in WORDS:
        if cur and (len(cur) >= 4 or w["start"] - cur[-1]["end"] > 0.45):
            out.append(cur)
            cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    return out


CHUNKS = chunks()
CMD = "$ voiceover-sync transcribe voiceover.wav"


def draw_frame(t):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((40, 28), "VoiceoverSync", font=font(FB, 34), fill=TEXT)
    d.text((42, 72), "Word-synced captions from your own voiceover",
           font=font(F, 17), fill=MUTED)

    # terminal panel (left)
    d.rounded_rectangle([40, 120, 560, 330], 12, fill=PANEL, outline=BORDER)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([58 + i * 22, 136, 70 + i * 22, 148], fill=c)
    typed = CMD[: int(len(CMD) * min(1.0, t / 1.1))]
    d.text((58, 168), typed, font=font(FM, 16), fill=TEXT)
    if t > 1.25:
        d.text((58, 200), "12 words -> captions + cue sheet in out/",
               font=font(FM, 16), fill=GREEN)
    if t > 6.1:
        for i, name in enumerate(["captions.srt", "captions.ass (karaoke)",
                                  "cue sheet.md", "ducked mix.wav"]):
            d.text((58, 238 + i * 24), f"✓ {name}",
                   font=font(FM, 15), fill=BLUE)

    # phone (right)
    px, py, pw, ph = 640, 105, 250, 400
    d.rounded_rectangle([px, py, px + pw, py + ph], 28,
                        fill=(5, 8, 12), outline=BORDER, width=3)
    # waveform bars
    for i in range(24):
        x = px + 25 + i * 8.5
        amp = 8 + 26 * abs(math.sin(t * 6 + i * 0.9)) if 1.2 < t < 6.2 else 6
        d.line([x, py + 120 - amp, x, py + 120 + amp], fill=BLUE, width=4)
    d.text((px + pw // 2, py + 165), "your voiceover", anchor="mm",
           font=font(F, 15), fill=MUTED)

    # captions inside phone
    ct = t - 1.2
    if 0 <= ct <= 5.0:
        for chunk in CHUNKS:
            if chunk[0]["start"] <= ct <= chunk[-1]["end"] + 0.25:
                # wrap chunk words into lines of <= 18 chars
                lines, line = [], []
                for w in chunk:
                    if line and len(" ".join(x["text"] for x in line)) + len(w["text"]) > 14:
                        lines.append(line)
                        line = []
                    line.append(w)
                if line:
                    lines.append(line)
                y = py + 255
                for line in lines:
                    widths = [d.textlength(w["text"], font=font(FB, 23)) for w in line]
                    total = sum(widths) + 10 * (len(line) - 1)
                    x = px + (pw - total) / 2
                    for w, ww in zip(line, widths):
                        active = w["start"] <= ct <= w["end"]
                        d.text((x, y), w["text"], font=font(FB, 23),
                               fill=ACCENT if active else TEXT,
                               stroke_width=2, stroke_fill=(0, 0, 0))
                        x += ww + 10
                    y += 40
                break

    # progress bar
    d.rectangle([40, H - 42, W - 40, H - 34], fill=PANEL)
    bar_w = max(9, (W - 80) * t / DUR)
    d.rectangle([40, H - 42, 40 + bar_w, H - 34], fill=ACCENT)
    return img


def main():
    out_dir = ROOT / "assets"
    out_dir.mkdir(exist_ok=True)
    frames = Path("/tmp/vs-demo-frames")
    frames.mkdir(exist_ok=True)
    n = int(FPS * DUR)
    for i in range(n):
        draw_frame(i / FPS).save(frames / f"f{i:03d}.png")
    gif = out_dir / "demo.gif"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-framerate", str(FPS),
        "-i", str(frames / "f%03d.png"),
        "-vf", "split[s0][s1];[s0]palettegen=max_colors=128[p];"
               "[s1][p]paletteuse=dither=bayer",
        str(gif)], check=True)
    mp4 = out_dir / "demo.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-framerate", str(FPS),
        "-i", str(frames / "f%03d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(mp4)], check=True)
    print(gif, gif.stat().st_size)
    print(mp4, mp4.stat().st_size)


if __name__ == "__main__":
    sys.exit(main())
