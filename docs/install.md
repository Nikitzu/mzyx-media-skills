---
title: Install
order: 1
group: Start
---

# Install

The media skills are a Claude Code plugin from the mzyx marketplace.

```text
/plugin marketplace add Nikitzu/mzyx-marketplace
/plugin install mzyx-media-skills@mzyx
```

Restart Claude Code, or run `/reload-plugins`.

## Requirements

- **Kdenlive** for video. It bundles `melt`, `ffmpeg` and `ffprobe`; the app never opens.
- **darktable** for photos, through `darktable-cli`.
- **uv** for the analysis tools (beat and section detection, shot detection, word timing). They run on demand and download their models on first use.
- **whisper.cpp** for subtitles.

## How the skills work together

One skill judges the edit and the others carry it out. `video-editing-craft` is the entry point for video and hands the work to `kdenlive-video-editing`.
