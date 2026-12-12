# Export QA — a green render log is not a correct render

Read this for the **final QC pass**, after the render. The mistake amateurs and
agents both make: the encode exits 0, so they ship it. But a clean exit says
nothing about black frames, frozen frames, dropped audio, wrong duration, a
grade that silently did nothing, or generation loss from a double-encode. The
discipline: **decode the delivered file back and verify the pixels and samples**,
don't trust the exit code. All checks below are plain `ffmpeg`/`ffprobe`
(on PATH from Homebrew, or bundled in `/Applications/kdenlive.app/Contents/MacOS/`) + optional Pillow — no
GUI, fully headless, scriptable into the build.

## 1. Container / stream sanity (ffprobe — cheapest, run first)

Confirm the file *is what you asked for* before looking at pixels:

```bash
FFP=$(command -v ffprobe || echo /Applications/kdenlive.app/Contents/MacOS/ffprobe)
"$FFP" -v error -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,duration \
      -show_entries format=duration,bit_rate -of default=nw=1 out.mp4
```
Assert against the intended target: both a video **and** an audio stream present
(a missing audio stream is the most common silent failure), resolution and fps
exact, duration within a frame of the timeline length, bitrate sane (a
suspiciously tiny file = something went empty).

## 2. Content defects (ffmpeg detectors — the ones that catch real breakage)

Run these over the whole file; each prints timestamps of offending regions.
Zero hits = pass.

```bash
FF=$(command -v ffmpeg || echo /Applications/kdenlive.app/Contents/MacOS/ffmpeg)
# black + frozen frames (dead render, stuck decode, a gap that went to black)
"$FF" -i out.mp4 -vf "blackdetect=d=0.12:pic_th=0.98,freezedetect=n=-50dB:d=0.5" -an -f null - 2>&1 \
  | grep -E "black_start|freeze_start"
# audio: long silences + overall level (a dead track, or a mix that clipped/vanished)
"$FF" -i out.mp4 -af "silencedetect=n=-48dB:d=2,volumedetect" -vn -f null - 2>&1 \
  | grep -E "silence_start|mean_volume|max_volume"
```
Interpretation:
- **`blackdetect`** hits away from a deliberate fade = a hole in the timeline.
- **`freezedetect`** hits = a stuck frame / a still that outran its footage.
- **`silencedetect`** spanning a region that should have sound = a muted/unrouted track.
- **`max_volume` at or above 0.0 dB** = clipping; **`mean_volume` far below your
  target** (e.g. −30 LUFS-ish when you asked for −14) = loudness pass didn't take.

## 3. Contact sheet at every cut (the eyeball check, automated)

Most visible glitches live *at the cut* — a one-frame flash, a mismatched grade
across a splice, a caption that got cut off. Sample a frame just before and just
after each known cut point (frames from your beat/EDL table) into a labeled grid:

```bash
# one frame at a timestamp; loop over cut times, tile with montage/ffmpeg
"$FF" -ss "$t" -i out.mp4 -frames:v 1 "qa/cut_${t}.png"
```
Two frames per cut, tiled, scanned by eye in seconds. This is the single highest
value/effort check for a montage or beat-synced piece.

## 4. Verify against a reference / a known-good prior render (regression QC)

When you re-grade or re-cut and want proof you changed *only* what you intended,
compare decoded frames — not vibes.

```bash
# aggregate similarity vs a reference render (higher PSNR / SSIM→1.0 = closer)
"$FF" -i candidate.mp4 -i reference.mp4 -lavfi "[0:v][1:v]psnr" -f null - 2>&1 | grep PSNR
"$FF" -i candidate.mp4 -i reference.mp4 -lavfi "[0:v][1:v]ssim" -f null - 2>&1 | grep SSIM
```
For frame-precise work, decode both to PNGs and compute **per-frame MAE**
(mean absolute pixel diff) in Pillow/numpy; report the worst offenders and the
frames at each cut boundary. A per-frame view catches a 3-frame drift that a
whole-file PSNR average washes out.

### The codec-baseline trick (separates "my grade" from "the codec")
Lossy H.264/H.265 changes pixels on its own, so a raw diff between your source
and your export can't tell a real grade change from compression noise. Encode a
**control** — the *ungraded* source through the *same* codec/CRF/pix_fmt — and
measure your graded export's **excess** error over that control. Excess ≈ 0 means
your "grade" did nothing (probably a dropped `av.` prefix — see color-grading);
large excess in regions you didn't touch means the grade leaked.

## 5. Frame-exact addressing (for pulling and joining exact ranges)

To extract or verify an inclusive frame range, address by frame number, not a
fuzzy seek:
```bash
"$FF" -i in.mp4 -vf "select='between(n,120,240)'" -vsync 0 -frames:v 121 range_%03d.png
```
Join rule when concatenating cut segments: **keep the last frame of segment A,
drop the first frame of segment B** (or vice-versa, consistently) so a shared
boundary frame isn't duplicated or dropped. Verify by checking the frame
before / at / after each join in the contact sheet.

## The QC gate (run before you call it done)
1. ffprobe: streams + resolution + fps + duration match intent → **pass**
2. blackdetect / freezedetect / silencedetect / volumedetect: zero unexpected hits → **pass**
3. Contact sheet at every cut: no flashes, grade matches across splices, captions intact → **pass**
4. (If regrade/recut) PSNR/SSIM + per-frame MAE vs the known-good render within tolerance → **pass**

Any fail → fix the timeline/grade/mix, re-render, re-run the gate. Only assert
"done" for the checks the evidence actually proves.
