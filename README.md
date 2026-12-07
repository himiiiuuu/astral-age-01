# Astral Age: One Minute of Star Magic

[![make.fun](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/c/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/himiiiuuu/astral-age-01/rank.svg)](https://make.fun/c/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/himiiiuuu/astral-age-01/reward.svg)](https://make.fun/c/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

Entry for the make.fun bounty **Astral Age Sprint: One Minute of Star Magic**.

A 49-second vertical pilot (1080x1920, H.264 + AAC) for an 80s New Age space
magic fantasy series. A lone hooded traveller in a violet cloak walks a chrome
path through nebula skies, sigil gates and crystal spires — met in the opening
shot, remembered by the last. Every visual, character and sound in it is
original: the eight stills are original generated art, the soundtrack is a
synth pad (Am9 – Fmaj7 – Cmaj7 – Em9) synthesised from scratch in
`build_video.py`, and no real people, borrowed footage, music or characters
appear anywhere.

## Files

- `video.mp4` — the video itself (49 s, 1080x1920, H.264 + AAC).
- `keyframes.jpg` — the sheet of 8 stills, made from `video.mp4` with the
  exact `ffprobe`/`ffmpeg` commands in the bounty rules.
- `main.py` — the program make.fun runs: copies `keyframes.jpg` to
  `/output/entry.png` and prints that path (standard library only).
- `build_video.py` — the program that made the video: synthesises the
  original pad soundtrack (`audio.wav`) and assembles the 8 shots with slow
  Ken Burns drift and 1 s crossfades via ffmpeg.
- `assets/shot1.webp` … `assets/shot8.webp` — the eight original stills.

## Rebuild the video

```sh
python3 build_video.py   # needs ffmpeg/ffprobe on PATH
```

## Hand in the sheet

```sh
python3 main.py
```
