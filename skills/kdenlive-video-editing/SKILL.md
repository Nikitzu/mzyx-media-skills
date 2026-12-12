---
name: kdenlive-video-editing
description: Use when cutting, editing, color-grading, concatenating, transcoding, or exporting VIDEO with Kdenlive or its melt engine. Triggers on "cut these clips", "edit this video", "color grade this footage", "join/concatenate these videos", "add a crossfade", "apply a LUT", "render my Kdenlive project", "export this to 4K/web", "batch-render these projects", or any request to process video files (MP4/MOV/MKV/AVI/.kdenlive/.mlt) on disk. Drives the headless melt renderer bundled in Kdenlive. Prefer this over raw ffmpeg for any edit involving a timeline, grade, transition, or a Kdenlive project file.
---

# Kdenlive / melt video editing (headless)

Kdenlive is the user's free NLE. This skill drives its **headless render engine** (`melt`, the MLT framework CLI bundled inside Kdenlive) to cut, grade, composite, and export video from the command line. It does not click the Kdenlive GUI — it processes media and project files directly through MLT's real pipeline.

## Binary

```
MELT="$(command -v melt || echo /Applications/kdenlive.app/Contents/MacOS/melt)"
```
melt from PATH (Homebrew `mlt`, 7.40 on this Mac) or the copy inside Kdenlive.app; either runs standalone. Use `ffmpeg`/`ffprobe` from PATH the same way. Homebrew's ffmpeg has no `zscale` or `vidstab`; melt's `vidstab` filter is available.

## CRITICAL rules

1. **avfilter parameters MUST use the `av.` prefix.** `avfilter.eq av.contrast=1.2` works; the bare form `contrast=1.2` is **silently ignored** — it renders successfully while applying NO grade. This is the single easiest way to ship a broken edit. Always use `av.<param>`, and when a grade matters, verify a pixel actually changed.
2. **Mirror the source by default — its resolution AND its quality.** The general rule: output matches whatever is in the input file. The user's footage is typically 4K horizontal / 2.7K vertical. Do NOT downscale or re-target quality unless explicitly asked. The render helper's default (`native`) keeps the source resolution and uses CRF 18, which is perceptually transparent — it preserves the source's quality rather than degrading it. Only use a downscale/smaller preset when the user explicitly asks for a smaller deliverable.
3. **Never overwrite source media.** Always render to a separate output path.
4. **The Kdenlive GUI can stay open.** `melt` is independent of the app; no library lock to worry about (unlike darktable).
5. **State the plan before big jobs.** For multi-clip edits or batch renders, say what clips, what grade, what output, and the count first.

## Two ways to work

**A. Direct melt commands** — fast for linear edits: trim, concatenate, crossfade, grade, transcode. Build these inline.

**B. Hand-written MLT XML** — for anything with multiple tracks, overlays, titles, or precise per-clip edits. Write a `.mlt` file, then render it. This is also exactly what a `.kdenlive` project is (MLT XML), so you can render the user's GUI projects the same way.

Use A for simple jobs; reach for B when tracks overlap or the edit has more than a couple of moving parts.

## Exporting (the common case) → use the helper

`<base directory>` is the path shown as "Base directory for this skill" when the skill loads.
```
"<base directory>/scripts/mlt-render.sh" <input.kdenlive|.mlt|media> <output-dir> [--quality native|master|web|1080p|720p] [--name NAME]
```
- `native` (default) — source resolution, CRF 18, high quality. Correct for 4K and 2.7K vertical.
- `master` — source resolution, CRF 16, archival.
- `web` — source resolution, CRF 23, smaller upload files.
- `1080p` / `720p` — only when a smaller deliverable is explicitly requested (aspect preserved).

Renders H.264/AAC MP4 with `+faststart` (web-ready). Prefer the helper for any straight render/transcode; write raw melt commands only for edits it doesn't cover.

## Direct melt grammar (mode A)

**Trim a clip** (in/out are frame numbers):
```
"$MELT" input.mp4 in=50 out=300 -consumer avformat:out.mp4 vcodec=libx264 crf=18 acodec=aac
```

**Concatenate clips** (play in sequence):
```
"$MELT" a.mp4 b.mp4 c.mp4 -consumer avformat:out.mp4 vcodec=libx264 crf=18 acodec=aac
```

**Crossfade between two clips** (12-frame dissolve):
```
"$MELT" a.mp4 out=200 b.mp4 -mix 12 -mixer luma -mixer mix -consumer avformat:out.mp4 vcodec=libx264 crf=18 acodec=aac
```
`-mix N` overlaps the next clip by N frames; `-mixer luma` is the video dissolve, `-mixer mix` cross-fades the audio.

**Grade a clip** (attach a filter to the preceding producer — note `av.`):
```
"$MELT" clip.mp4 -attach avfilter.eq av.contrast=1.1 av.saturation=1.3 av.brightness=0.03 -consumer avformat:out.mp4 vcodec=libx264 crf=18 acodec=aac
```

Always include `vcodec=libx264 crf=18 acodec=aac` (and `pix_fmt=yuv420p progressive=1` for max compatibility) on the consumer for direct commands. CRF keeps quality constant regardless of resolution.

## Color grading reference (all params take the `av.` prefix)

| Filter | Key params (defaults) | Use for |
|---|---|---|
| `avfilter.eq` | `av.contrast`(1) `av.brightness`(0, -1..1) `av.saturation`(1, 0..3) `av.gamma`(1) | quick primary correction |
| `avfilter.colorbalance` | `av.rs av.gs av.bs` (shadows) `av.rm av.gm av.bm` (mids) `av.rh av.gh av.bh` (highlights), each -1..1 | lift/gamma/gain style colour grading |
| `avfilter.colortemperature` | `av.temperature`(6500, in Kelvin) `av.mix`(1) `av.pl`(0) | warm/cool white balance |
| `avfilter.curves` | `av.preset` (e.g. `increase_contrast`, `vintage`, `lighter`) OR `av.all`/`av.r`/`av.g`/`av.b` = `"0/0 0.5/0.6 1/1"` | tone curves, looks |
| `avfilter.lut3d` | `av.file`=path to `.cube` `av.interp`=`tetrahedral` | apply a 3D LUT |
| `avfilter.vibrance` | `av.intensity`(0, -2..2) | saturate muted tones gently |
| `avfilter.hue` | `av.h`(degrees) `av.s`(sat mult) | hue rotation |

Teal-orange starting point, for example: `avfilter.colorbalance av.rs=-0.1 av.bs=0.15 av.rh=0.1 av.bh=-0.1` then `avfilter.vibrance av.intensity=0.4`.

## MLT XML skeleton (mode B)

Set the `<profile>` to the source resolution (4K: 3840x2160; 2.7K vertical: 1520x2704). Each `<producer>` is a clip; attach `<filter>` children for grades; a `<playlist>` is a track; a `<tractor>` combines tracks with `<transition>` for overlays/audio mix.

```xml
<?xml version="1.0"?>
<mlt>
  <profile width="3840" height="2160" frame_rate_num="25" frame_rate_den="1"
           display_aspect_num="16" display_aspect_den="9"
           sample_aspect_num="1" sample_aspect_den="1"/>
  <producer id="clipA" in="0" out="300">
    <property name="resource">/path/to/footage.mp4</property>
    <filter mlt_service="avfilter.eq">
      <property name="av.saturation">1.3</property>
      <property name="av.contrast">1.1</property>
    </filter>
  </producer>
  <producer id="clipB" in="0" out="200">
    <property name="resource">/path/to/second.mp4</property>
  </producer>
  <playlist id="timeline">
    <entry producer="clipA" in="0" out="300"/>
    <entry producer="clipB" in="0" out="200"/>
  </playlist>
</mlt>
```
Render with: `"$MELT" project.mlt -consumer avformat:out.mp4 vcodec=libx264 crf=18 acodec=aac`
Render an existing GUI project the same way: `"$MELT" /path/to/project.kdenlive -consumer avformat:out.mp4 ...`

For multitrack (overlay/PiP/title-over-video), see `references/mlt-xml.md`.

## Reframing horizontal → vertical (9:16) or any crop

A consumer rescale would distort. To turn 16:9 into 9:16 properly, crop then scale with a filter on the producer, e.g. `avfilter.crop` / `frei0r` — this needs mode B. See `references/mlt-xml.md` for the crop+scale pattern.

## What this can and can't do

**Can:** trim, concatenate, crossfade/transitions, primary + secondary colour grade, LUTs, multitrack overlays/titles via XML, transcode, batch-render projects, preserve 4K/2.7K source resolution.
**Can't:** interactive timeline scrubbing, GPU-effect live preview, or motion-tracked masks. For those, the user works in the Kdenlive GUI and this skill renders/automates the result.

## After running
Report output path(s), resolution, and clip/segment count. melt prints per-frame progress to stderr; a non-zero exit or missing output file means the render failed — surface the last stderr lines, don't claim success.
