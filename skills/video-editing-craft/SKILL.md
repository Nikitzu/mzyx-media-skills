---
name: video-editing-craft
description: Use this whenever you are editing, assembling, cutting, structuring, color-grading, mixing, or finishing a VIDEO and want it to be GOOD, not just technically rendered. This is the editorial judgment layer — how a professional editor thinks about story, pacing, when to cut, how to grade for mood, how to mix sound, how to frame and reframe, and how to finish for a platform. Trigger it on "make this video good", "edit this footage", "put these clips together", "what's the best way to cut this", "grade this for a cinematic look", "this edit feels off", "tighten this", "make it punchy", "fix the pacing", or any creative video decision, even when the user only names a mechanical task. It pairs with the tool skills (kdenlive-video-editing drives melt, darktable for stills) which are the HANDS; this skill is the BRAIN and EYE that decides what the hands should do and why. Consult it before reaching for melt or ffmpeg parameters so the result reflects craft, not random parameter nudging.
metadata:
  requires:
    - Nikitzu/kdenlive-video-editing
---

# Video editing craft — thinking like a professional editor

This skill is the **editorial judgment** behind the user's video tools. The tool skills (`kdenlive-video-editing` → the `melt` engine; the bundled `ffmpeg`; `darktable` for stills) execute commands. This skill decides *which* commands, *in what order*, and *why* — so the output reads as a deliberately crafted piece, not a pile of clips with arbitrary filters.

The single most important shift: **a video is built, not adjusted.** Amateurs open footage and start tweaking sliders. Professionals work in passes — story before timing, timing before sound, sound and picture locked before any look. Each pass answers one question and resists the temptation to polish what isn't yet structurally sound. Grading a sequence whose cuts don't work is wasted effort; you're polishing a draft you're about to rewrite.

## The creed (apply these everywhere)

- **Story first.** Every cut serves the thing the viewer is supposed to feel or understand next. If a shot doesn't advance that, it goes — however pretty it is. "Kill your darlings."
- **The first 3 seconds decide retention.** Open on the strongest moment, motion, or question. Never open on a slate, a slow fade-up, or throat-clearing. Especially brutal on vertical/short-form.
- **Audio is half the video.** Viewers forgive soft picture; they bail on bad sound. Clear dialogue and clean levels matter more than any visual effect.
- **Cut on motion.** A cut hidden inside an action (a turn, a step, a reach) is invisible; a cut on a still frame is felt. When in doubt, cut where something moves.
- **The straight cut is the default; every transition must be motivated.** A dissolve means time passing or a softening of mood. A wipe/whip means energy or location jump. If you can't say what a transition *means*, use a cut.
- **Match before you stylize.** Make shots in a sequence look like they belong together (exposure, white balance, framing) *before* you push a creative look across them. A gorgeous grade on mismatched shots still looks wrong.
- **Consistency beats flashiness.** A coherent piece with three repeated, intentional moves beats one with twenty one-off tricks. Pick a vocabulary and stick to it.
- **Serve attention, not cleverness.** Pacing, sound, and framing exist to guide the eye and ear. If a choice draws attention to the edit instead of the content, cut it.

## The workflow spine — work in passes, in this order

Picture-lock before you polish. Do not grade or sound-design a cut that may still change.

1. **Understand the footage.** Before deciding anything, know what you have. Watch it / extract frames + a transcript so decisions are content-aware, not blind. Note the best moments ("selects"), the usable takes, the sync points, the energy. → see `references/story-structure.md` (Selects & assembly).
2. **Find the spine.** What is this video *about* in one sentence, and what is the through-line that carries the viewer from first frame to last? Everything hangs off this. → `references/story-structure.md`.
3. **Assembly (story order, no polish).** Lay the selects in the order that tells the story / "radio edit" for talking pieces — get the *sequence and words* right with zero attention to timing finesse. It will be too long. Good.
4. **Rough cut (pacing).** Now make it move. Tighten, remove dead air, shape the energy curve, decide where it breathes and where it drives. This is where most of the quality is won or lost. → `references/editing-rhythm.md`.
5. **Fine cut (frame-accurate).** Cut on action, place J- and L-cuts so audio leads/trails picture, smooth every transition, fix continuity. Lock picture here. → `references/editing-rhythm.md`.
6. **Sound pass.** In order: dialogue/VO clarity → music (chosen for the emotion, ducked under voice) → SFX/emphasis → ambience/room tone → final mix to a platform loudness target. → `references/audio-mixing.md`.
7. **Color pass.** In order: balance (neutralize) → primary (exposure/contrast) → match shots to each other → secondary (skin, sky, isolated fixes) → the look. → `references/color-grading.md`.
8. **Titles & graphics.** Lower-thirds, captions, end cards — legible, on-brand, inside safe areas, never fighting the footage. → `references/composition-reframe.md` (safe areas) + `references/delivery-specs.md` (captions).
9. **Deliver.** Reframe per platform if needed, confirm aspect/safe-area/loudness/caption requirements for the target, render at source quality — then **QC the rendered file, don't trust the exit code**: decode it back and check streams/black/freeze/silence/loudness + a contact sheet at every cut. → `references/delivery-specs.md` + `references/composition-reframe.md` + `references/export-qa.md`.

## Routing — judgment here, execution in the tool skills

| When you're deciding… | Read this reference (the *why*) | Execute with (the *how*) |
|---|---|---|
| What to keep, what order, the hook & arc | `references/story-structure.md` | melt trim/concat (kdenlive skill) |
| When/how to cut, pacing, transitions | `references/editing-rhythm.md` | melt `-mix`, in/out, MLT XML |
| Cutting to a music grid, frame-accurate beat sync | `references/beat-sync.md` | librosa grid-fit + `beatF()` → melt/ffmpeg cut frames; beat_this for live or drifting tempo and bar starts; librosa onsets and sections |
| Finding the shots in raw footage | `references/editing-rhythm.md` (scene detection) | PySceneDetect `detect-hist` |
| Cutting talking footage on words or pauses | `references/story-structure.md` (cutting on words) | whisperX word alignment; ffmpeg `silencedetect` |
| Exposure, contrast, mood, shot matching, looks/LUTs | `references/color-grading.md` | melt `avfilter.eq/colorbalance/curves/lut3d` (`av.` prefix!) |
| Dialogue clarity, loudness, music ducking, ambience | `references/audio-mixing.md` | ffmpeg `loudnorm`/`afftdn`/sidechain; melt audio tracks |
| Framing, shot sizes, horizontal↔vertical reframe | `references/composition-reframe.md` | melt `avfilter.crop` + profile (see kdenlive `references/mlt-xml.md`); `scripts/jev-reframe.py` to follow a moving subject |
| Platform specs, aspect, safe areas, captions, codec intent | `references/delivery-specs.md` | `mlt-render.sh` presets; ffmpeg subtitle burn-in |
| QC the finished render — verify it's actually correct | `references/export-qa.md` | ffprobe + `blackdetect`/`freezedetect`/`silencedetect`/`volumedetect`; PSNR/SSIM; contact sheet at cuts |

Each reference encodes the craft *and* points at the exact command on this machine's stack. `<base directory>` in a command is the path shown as "Base directory for this skill" when the skill loads. Load only the reference(s) the current pass needs — they're written to stand alone.

## How to talk to the user about an edit

- **State the plan in editorial terms first**, then the mechanics. "I'll open on the reaction shot for a stronger hook, tighten the middle by ~20%, J-cut into the interview so the voice leads, then a warm grade and a music bed ducked under the VO" — not "I'll run melt with these filters."
- **Name the trade-off when there is one.** "Faster pacing reads as energetic but loses the emotional beat at 0:40 — which do you want?" Give a recommendation, not a menu.
- **When the user says it "feels off,"** diagnose against the creed before touching parameters: is it a story problem (wrong order/too long), a rhythm problem (cuts not on motion, no energy shape), a sound problem (muddy dialogue, no ambience), or a look problem (mismatched shots)? The fix lives in the matching reference.

## What this skill is not
It is not a renderer and not a substitute for the user's taste. It encodes *how professionals decide* and connects those decisions to the real commands. For a genuinely new creative look the user hasn't specified, propose 1–2 concrete directions with reasoning rather than inventing silently — and for stills, remember a dialed-in **darktable style** captures taste once and replays it everywhere.
