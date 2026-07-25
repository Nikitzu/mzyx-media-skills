# mzyx-media-skills

Portable Claude Code skills for **photo and video editing** on headless creative
stacks (Kdenlive/melt/ffmpeg for video, darktable for stills). Clone on any Mac,
run `./install.sh`, done.

Three skills, paired as *brain* and *hands*:

| Skill | Domain | Role | Covers |
|---|---|---|---|
| **video-editing-craft** | Video | Brain / eye | Editorial judgment: story, pacing, when to cut, beat sync, sound design, color mood, framing, delivery. |
| **kdenlive-video-editing** | Video | Hands | Drives `melt` + bundled `ffmpeg` headlessly (GUI never opens): trims, concat, transitions, LUTs, MLT XML, render presets. |
| **darktable-photo-editing** | Photo | Hands | Drives `darktable-cli` headlessly: RAW develop, grading, apply a saved style across a batch, web/print export. |

`video-editing-craft` is the video entry point; it routes to
`kdenlive-video-editing` for execution.

## Install (any Mac)

```bash
git clone <this-repo-url> mzyx-media-skills
cd mzyx-media-skills
./install.sh          # symlinks each skill into ~/.claude/skills/
```

Restart Claude Code afterward. Override the target with
`CLAUDE_SKILLS_DIR=/path ./install.sh`. Re-running is safe (idempotent; backs up
any non-symlink conflict to `*.bak`).

### Requirements
- **Kdenlive.app** — bundles `ffmpeg`, `ffprobe`, `melt` at
  `/Applications/kdenlive.app/Contents/MacOS/`. Called directly; GUI never opens.
- **darktable** — provides `darktable-cli` (photo skill only).
- **uv** — beat-sync only; librosa/scipy run one-off via
  `uv run --with librosa --with scipy --python 3.11 script.py`.

## Layout

```
skills/
├── video-editing-craft/
│   ├── SKILL.md
│   └── references/
│       ├── story-structure.md      # selects, spine, assembly order, the hook
│       ├── editing-rhythm.md       # cut on motion, Rule of Six, J/L-cuts, pacing
│       ├── beat-sync.md            # librosa grid-fit BPM, whole-bar cuts, render-back ≤3f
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

## Provenance
Built from real edits on this stack (e.g. a 2.7K vertical beat-synced drone reel).
`beat-sync.md` and the SFX-vocabulary / riser→impact→sparkle material were adapted
(medium-agnostic, real-footage native) from the
[video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) methodology
docs; that project's Remotion motion-graphics machinery is **not** included here
(different domain).
