# Editing & rhythm — when and how to cut

Read this for the **rough cut and fine cut** passes: pacing, where to place a cut, transitions, continuity. This is where a sequence becomes good or stays mediocre. Tool execution is `melt` (in/out frame trims, `-mix` for transitions, MLT XML for precise multitrack); see `kdenlive-video-editing`.

## The one rule that matters most: cut on motion

A cut placed *inside* a movement — mid-turn, mid-step, mid-gesture, mid-reach — is invisible because the eye is tracking the motion and skips over the splice. A cut on a static frame is *felt* as a jolt. So: find the action, cut during it. For dialogue, cut to a person slightly *before* or *as* they start reacting, not after.

To find the frame, you need frame accuracy. Convert seconds→frames with the source fps (`frames = seconds × fps`; check fps with `"$MELT" file.mp4 -consumer xml | grep frame_rate`). Trim with in/out:
```
"$MELT" clip.mp4 in=<startframe> out=<endframe> -consumer avformat:out.mp4 vcodec=libx264 crf=18 acodec=aac
```

## Auto-finding cut points in continuous footage (scene detection)

For a long uncut take or a screen-recording where you need to find where the
content actually changes, let ffmpeg score inter-frame difference instead of
scrubbing by hand. It reads out a timestamp every time the frame changes more
than a threshold:

```bash
"$FF" -i in.mp4 -vf "select='gt(scene,0.3)',metadata=print:file=-" -an -f null - 2>&1 \
  | grep -E "pts_time|scene_score"
```
Measured on a test video with known cuts: at **0.3** ffmpeg missed one of four
hard cuts, and at any threshold down to 0.05 it missed a dissolve and a cut
between two shots of similar colour. It gave no false hits on heavy motion. So
use it only as a quick pass, at **0.1**, and drop hits closer than ~0.4 s.

For a real list of shots use PySceneDetect's histogram detector, which found all
four hard cuts, the similar-colour cut and the dissolve (marked twice inside the
fade) on the same video, with no false hits:

```bash
uv run --with scenedetect --with opencv-python-headless --python 3.11 \
  scenedetect -i in.mp4 -o shots detect-hist list-scenes -n
# prints a scene table and a comma-separated list of cut timecodes
```

`detect-adaptive` caught the dissolve but missed the similar-colour cut;
`detect-hash` gave false hits on fast motion. Both runs were on synthetic test
patterns, so check real footage against a contact sheet. These are *candidate* boundaries — the machine finds where something
changed; you still apply the Rule of Six below to decide which are real cuts and
exactly which frame. Pull an evidence frame ±0.2s around each hit into a contact
sheet to eyeball before committing.

## Walter Murch's Rule of Six — how to choose a cut point

When deciding where to cut, satisfy these in priority order (the percentages are Murch's weighting of what makes a cut "right"):

1. **Emotion (51%)** — does the cut serve what the audience should *feel*? This outranks everything. A technically perfect cut that kills the emotion is the wrong cut.
2. **Story (23%)** — does it advance the narrative?
3. **Rhythm (10%)** — does it happen at a moment that feels right *in the flow*?
4. **Eye-trace (7%)** — does it respect where the viewer is looking on screen? Cut so the point of interest doesn't teleport across the frame.
5. **Two-dimensional plane / screen direction (5%)** — the 180° rule (see composition-reframe).
6. **Three-dimensional continuity (4%)** — physical match across the cut.

The lesson: if you must violate something, violate from the bottom. Sacrifice perfect continuity to keep the emotion. Never the reverse.

## J-cuts and L-cuts — the backbone of smooth editing

Hard cuts where picture and sound switch on the same frame feel abrupt and "edited." Offsetting them is what makes professional work flow:

- **J-cut**: the *audio* of the next shot starts *before* its picture. You hear the next scene/speaker, then see them. Great for leading into a new location or letting a question's answer be heard before we cut to the answerer. Pulls the viewer forward.
- **L-cut**: the audio of the current shot *continues over* the next shot's picture. We cut to a listener's reaction while the speaker keeps talking. The workhorse of interview/dialogue editing.

Execute with separate audio and video tracks in MLT XML: place the producer's video `in/out` on one track and let the audio overlap into the adjacent clip's region on another (see `kdenlive-video-editing/references/mlt-xml.md`, "Separate audio track"). The offset is typically a few frames to ~1 second.

## Pacing — shape the energy, don't keep it flat

Pacing is not "fast = good." It's a *curve*. A piece that's all fast is exhausting and reads as having no priorities; all slow is dead. The craft is contrast:

- **Vary shot length deliberately.** Long held shots build tension or let an emotional beat land; rapid short shots build energy or compress time. The *change* in rhythm is what the viewer feels.
- **Build, then release.** Drive the pace up to a peak (a reveal, a punchline, a drop) then give a beat of breathing room. Sustained intensity with no release goes numb.
- **Match cut rate to content energy.** A calm landscape sequence wants long, unhurried shots; an action or hype montage wants cuts on the beat. Mismatched rate is the #1 "feels off" cause.
- **Cut to the music.** When there's a music bed, place hard cuts and emphasis on the beat/downbeat. Find beat timestamps, convert to frames, cut there. This single move makes montages feel professional instantly. For the frame-accurate method (grid-fit BPM, whole-bar shot lengths, render-back verification to ≤3f) → see `references/beat-sync.md`.
- **Trim the heads and tails.** Most amateur edits hold every shot ~15-30% too long. The instinct to "let it breathe" usually means "I'm afraid to cut." Tighten until it feels slightly too fast, then add back one beat. Dead air at the *start* of a shot (before the action) and *end* (after it's over) is where the slack hides.

## Transitions — the cut is the default

99% of cuts should be straight cuts. Reach for a transition only when it *means* something:

- **Dissolve / crossfade** = time passing, or a softening (memory, dream, gentle scene change). Length carries meaning: a fast 6-12 frame dissolve is a soft cut; a slow 1-2s dissolve is a deliberate "time passes." Never use a dissolve just to avoid a hard cut you're unsure about — fix the cut instead.
  ```
  "$MELT" a.mp4 out=200 b.mp4 -mix 12 -mixer luma -mixer mix -consumer avformat:out.mp4 vcodec=libx264 crf=18 acodec=aac
  ```
  (`-mix N` overlaps by N frames; `-mixer luma` = video dissolve, `-mixer mix` = audio crossfade.)
- **Fade to/from black** = a full stop. Start, end, or a major chapter break. Not mid-scene.
- **Whip/zoom/glitch** = high energy, deliberate stylistic vocabulary (vlogs, hype edits). Use *consistently* or not at all — one random whip pan looks like a mistake.
- **Match cut** = two shots linked by shape, motion, or composition across the cut (a circle becomes the sun; a hand-off of motion). The most satisfying transition there is, and it's just a *cut* — placed with intent.

## Continuity — don't break the spell

- **Screen direction**: if someone exits frame-right, they enter the next shot frame-left (the 180° rule keeps spatial logic intact — see composition-reframe).
- **Eyelines** should match (two people in conversation look "toward" each other across the cut).
- **Don't jump-cut the same subject** at a nearly-identical size/angle unless the jump cut is the intended style (vlogs, talking-head tightening). A small size/angle change reads as a mistake; a big one reads as a choice. So either match-cut cleanly or change the shot size by a clear step.

## Diagnosing "this edit feels off"
1. **Boring / draggy** → shots held too long; tighten heads/tails, raise the cut rate, find a stronger hook.
2. **Choppy / jarring** → cuts not on motion; you're cutting on static frames or jumping shot sizes randomly. Move cuts into actions, add J/L-cuts.
3. **No build** → flat energy curve; vary shot length, structure toward a peak.
4. **Montage feels amateur** → cuts not on the beat; align to music.
5. **Confusing** → continuity/screen-direction broken, or the story order is wrong (that's `story-structure.md`, not rhythm).
