# mzyx-media-skills

My own Claude Code plugin for **photo and video editing** on headless creative
stacks — Kdenlive/melt/ffmpeg for video, darktable for stills. Editorial craft
plus the tool layers that execute it, built and tuned on real work.

Three skills, paired as *brain* and *hands*:

| Skill | Domain | Role | Covers |
| --- | --- | --- | --- |
| **video-editing-craft** | Video | Brain / eye | Editorial judgment: story, pacing, when to cut, beat sync, sound design, color mood, framing, delivery. |
| **kdenlive-video-editing** | Video | Hands | Drives `melt` + bundled `ffmpeg` headlessly (GUI never opens): trims, concat, transitions, LUTs, MLT XML, render presets. |
| **darktable-photo-editing** | Photo | Hands | Drives `darktable-cli` headlessly: RAW develop, grading, apply a saved style across a batch, web/print export. |

`video-editing-craft` is the video entry point; it routes to
`kdenlive-video-editing` for execution.

## Install

This repo is a Claude Code plugin (self-contained marketplace). On any machine:

```
/plugin marketplace add Nikitzu/mzyx-media-skills
/plugin install mzyx-media-skills@nikitzu-media-skills
```

Or add it from a local clone during development:

```
/plugin marketplace add /path/to/mzyx-media-skills
```

Restart Claude Code afterward so the skills register.

### Requirements
- **Kdenlive.app** — bundles `ffmpeg`, `ffprobe`, `melt` at
  `/Applications/kdenlive.app/Contents/MacOS/`. Called directly; GUI never opens. Without Kdenlive, Homebrew's `mlt` and `ffmpeg` work the same way and are found on PATH first.
- **darktable** — provides `darktable-cli` (photo skill only).
- **uv** for the analysis tools, each run one-off with nothing installed globally:
  librosa (beats, onsets, sections), beat_this (live or drifting tempo, bar starts),
  PySceneDetect (shot detection) and whisperX (word timing for cuts), e.g.
  `uv run --with librosa --with scipy --python 3.11 script.py`. beat_this and
  whisperX download their models (about 80 MB and 400 MB) on first use.
- **whisper.cpp** (`whisper-cli`) for subtitles, with its model downloaded once
  (see `delivery-specs.md`).

## Layout

```
skills/
├── video-editing-craft/
│   ├── SKILL.md
│   └── references/
│       ├── story-structure.md      # selects, spine, assembly order, the hook
│       ├── editing-rhythm.md       # cut on motion, Rule of Six, J/L-cuts, pacing
│       ├── beat-sync.md            # librosa grid-fit BPM, beat_this, onsets, sections, render-back ≤3f
│       ├── audio-mixing.md         # mix hierarchy, ducking, LUFS, SFX vocab, riser→impact→sparkle
│       ├── color-grading.md        # balance→primary→match→secondary→look
│       ├── composition-reframe.md  # shot sizes, 180°, horizontal↔vertical reframe
│       └── delivery-specs.md       # platform aspect/safe-area/loudness/codec
├── kdenlive-video-editing/
│   ├── SKILL.md
│   ├── references/mlt-xml.md
│   └── scripts/mlt-render.sh
└── darktable-photo-editing/
    ├── SKILL.md
    └── scripts/dt-export.sh
```

## Credits

Original work, built from real edits on this stack (e.g. a 2.7K vertical
beat-synced drone reel). One methodology piece — the beat-analysis and
sound-design approach in `beat-sync.md` and parts of `audio-mixing.md` — was
adapted, rewritten and made medium-agnostic from
[video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft); its
Remotion motion-graphics machinery is not used here. See `NOTICE`.
