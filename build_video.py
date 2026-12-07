#!/usr/bin/env python3
"""Build Astral Age: One Minute of Star Magic (video.mp4).

Assembles the entry video from eight original stills in assets/ (each an
original generated image, 1152x2048) and an original synth-pad soundtrack
synthesised here from scratch with the standard library (no samples, no
borrowed music).

Layout: 8 shots x 7 s, 1 s crossfade between shots -> 49 s total, 1080x1920,
30 fps, H.264 + AAC. Each shot drifts slowly (Ken Burns zoom) so every
sampled still is a frame of a shot that genuinely plays.

Usage: python3 build_video.py   (run from the repository root)
Requires: ffmpeg / ffprobe on PATH.
"""

import math
import os
import random
import struct
import subprocess
import sys
import wave

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")
AUDIO_WAV = os.path.join(ROOT, "audio.wav")
VIDEO_MP4 = os.path.join(ROOT, "video.mp4")

SHOT_SECONDS = 7.0
FADE_SECONDS = 1.0
N_SHOTS = 8
FPS = 30
WIDTH, HEIGHT = 1080, 1920
TOTAL_SECONDS = N_SHOTS * SHOT_SECONDS - (N_SHOTS - 1) * FADE_SECONDS  # 49 s

# Dreamy pad chords (Hz), one per ~12.25 s: Am9 - Fmaj7 - Cmaj7 - Em9.
CHORDS = [
    [110.00, 130.81, 164.81, 196.00, 246.94],  # Am9
    [87.31, 110.00, 130.81, 164.81, 220.00],  # Fmaj7
    [98.00, 130.81, 164.81, 196.00, 246.94],  # Cmaj7 (G bass)
    [82.41, 98.00, 123.47, 146.83, 196.00],  # Em9
]
# Sparse pentatonic sparkle melody (Hz) over the pads.
MELODY = [
    (2.0, 440.00), (5.0, 523.25), (9.0, 659.25), (13.0, 587.33),
    (17.0, 783.99), (21.0, 659.25), (25.0, 880.00), (29.0, 783.99),
    (33.0, 659.25), (37.0, 587.33), (41.0, 523.25), (45.0, 440.00),
]


def synth_audio(path: str, seconds: float, sr: int = 44100) -> None:
    """Write a stereo 16-bit WAV of slow synth pads + sparkle melody."""
    rng = random.Random(19870707)  # fixed seed: same audio every build
    n = int(seconds * sr)
    chord_len = seconds / len(CHORDS)
    out = [0.0] * n

    def chord_weight(t: float, idx: int) -> float:
        """Raised-cosine crossfade: 2 s in/out at chord boundaries."""
        start, end = idx * chord_len, (idx + 1) * chord_len
        w = 1.0
        if t - start < 2.0:
            w *= 0.5 - 0.5 * math.cos(math.pi * (t - start) / 2.0)
        if end - t < 2.0:
            w *= 0.5 - 0.5 * math.cos(math.pi * (end - t) / 2.0)
        return w

    # Pad: detuned pairs (chorus warmth) + soft harmonics, slow breathing LFO.
    for i in range(n):
        t = i / sr
        idx = min(int(t / chord_len), len(CHORDS) - 1)
        w = chord_weight(t, idx)
        breathe = 0.85 + 0.15 * math.sin(2 * math.pi * 0.07 * t)
        s = 0.0
        for f in CHORDS[idx]:
            for detune in (-1.003, 1.003):
                s += math.sin(2 * math.pi * f * detune * t)
                s += 0.4 * math.sin(2 * math.pi * 2 * f * detune * t)
                s += 0.15 * math.sin(2 * math.pi * 3 * f * detune * t)
        out[i] = 0.055 * w * breathe * s / len(CHORDS[idx])

    # Sparkle melody: soft sine notes with exponential decay.
    for start, f in MELODY:
        onset = int(start * sr)
        for i in range(onset, min(n, onset + int(3.0 * sr))):
            dt = (i - onset) / sr
            env = math.exp(-dt * 1.1) * min(1.0, dt * 20.0)
            out[i] += 0.10 * env * math.sin(2 * math.pi * f * (i / sr))
            out[i] += 0.03 * env * math.sin(2 * math.pi * 2 * f * (i / sr))

    # A whisper of filtered noise for air, then a master fade in/out.
    noise = 0.0
    peak = 0.0
    samples = []
    for i in range(n):
        t = i / sr
        noise = 0.98 * noise + 0.02 * (rng.random() * 2 - 1)
        v = out[i] + 0.012 * noise
        fade = min(1.0, t / 2.0, max(0.0, (seconds - t) / 2.0))
        v *= fade
        peak = max(peak, abs(v))
        samples.append(v)
    gain = 0.85 / peak if peak > 0 else 1.0
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = b"".join(
            struct.pack("<hh", int(max(-1.0, min(1.0, v * gain)) * 32767),
                        int(max(-1.0, min(1.0, v * gain)) * 32767))
            for v in samples
        )
        wf.writeframes(frames)
    print(f"wrote {path} ({seconds:.1f} s, peak {peak * gain:.2f})")


def build_video() -> None:
    shots = [os.path.join(ASSETS, f"shot{i}.webp") for i in range(1, N_SHOTS + 1)]
    for p in shots:
        if not os.path.exists(p):
            sys.exit(f"missing still: {p}")

    # One zoompan chain per shot, then a chain of 1 s crossfades.
    parts = []
    for i in range(N_SHOTS):
        # Alternate a gentle zoom-in / slow pan so shots feel alive.
        zoom = "1.0+0.00038*on" if i % 2 == 0 else "1.07-0.00038*on"
        parts.append(
            f"[{i}:v]scale=2160:3840,"
            f"zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
            f":d={int(SHOT_SECONDS * FPS)}:s={WIDTH}x{HEIGHT}:fps={FPS},"
            f"format=yuv420p,settb=AVTB[v{i}]"
        )
    chain = ";".join(parts)
    prev = "v0"
    for i in range(1, N_SHOTS):
        # Fade i starts 1 s before the end of the running cut: offsets 6, 12, ...
        offset = i * (SHOT_SECONDS - FADE_SECONDS)
        chain += (
            f";[{prev}][v{i}]xfade=transition=fade:duration={FADE_SECONDS:.0f}"
            f":offset={offset:.1f}[x{i}]"
        )
        prev = f"x{i}"
    chain += (
        f";[{prev}]fade=t=in:st=0:d=1,fade=t=out:st={TOTAL_SECONDS - 1:.0f}:d=1,"
        f"format=yuv420p[vout]"
    )

    inputs = []
    for p in shots:
        inputs += ["-loop", "1", "-t", str(SHOT_SECONDS), "-i", p]
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        *inputs, "-i", AUDIO_WAV,
        "-filter_complex", chain,
        "-map", "[vout]", "-map", f"{N_SHOTS}:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-r", str(FPS), "-c:a", "aac", "-b:a", "160k",
        "-t", str(TOTAL_SECONDS), "-movflags", "+faststart",
        VIDEO_MP4,
    ]
    print("running ffmpeg ...")
    subprocess.run(cmd, check=True)
    print(f"wrote {VIDEO_MP4}")


def main() -> None:
    synth_audio(AUDIO_WAV, TOTAL_SECONDS)
    build_video()


if __name__ == "__main__":
    main()
