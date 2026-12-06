---
title: kdenlive-video-editing
order: 11
group: Skills
---

# kdenlive-video-editing

Drives Kdenlive's `melt` engine and its bundled `ffmpeg` from the command line: trims, joins, transitions, LUTs, project files and renders, without opening the app.

```bash
melt project.mlt -consumer avformat:cut.mp4
```

Prefer it over plain `ffmpeg` for anything with a timeline, a grade, a transition or a Kdenlive project.
