# Color grading — balance, match, then look

Read this for the **color pass** (after picture lock). Grading is done in a strict order; skipping to "the look" first is the #1 amateur mistake. Execution is `melt` avfilters — **every parameter takes the `av.` prefix or it is silently ignored and applies no grade** (`av.contrast=1.1`, never `contrast=1.1`). When a grade matters, verify a pixel actually changed. See `kdenlive-video-editing` for the filter table.

## The grade order (never skip a step)

1. **Balance / neutralize.** Remove unwanted color casts and set a correct white balance so the image is *neutral and true* before you do anything creative. Grey things should look grey; whites white. This is the foundation — a look applied over a green-tinted source looks green-and-stylized, not stylized.
2. **Primary correction.** Set overall exposure and contrast for the *whole frame*: lift the shadows to where you want black, set the highlights, place the midtones. Get a full, pleasing tonal range.
3. **Match shots.** Make every shot in a sequence look like it belongs to the same scene/camera/moment. This is invisible work and the difference between pro and amateur. Match black point, white point, midtone brightness, and white balance shot-to-shot. *Do this before the look* — a look layered over mismatched shots still looks wrong.
4. **Secondary correction.** Isolated, targeted fixes: skin tone, sky, a distracting colored object. (melt's avfilter grading is mostly global; for true masked secondaries the user works in the Kdenlive GUI — this pass is often "good enough" with global tools + careful primaries.)
5. **The look.** Only now apply the creative style — a mood, a LUT, a film emulation. The look sits *on top of* a correct, matched image.

## Reading the image (scopes beat eyeballs)

Your monitor lies (brightness, ambient light, your adapting eye). Pros trust **scopes**, not their eyes, for technical decisions. You can render a frame with scope overlays for analysis via ffmpeg:
```
# waveform (luma/exposure) — bright = high, look for clipping at top/crushing at bottom
ffmpeg -i in.mp4 -vf "waveform=intensity=0.1:mode=column" -frames:v 1 wave.png
# vectorscope (hue/saturation) — the diagonal line toward the upper-left is the SKIN-TONE line
ffmpeg -i in.mp4 -vf "vectorscope=mode=color3" -frames:v 1 vector.png
```
(`ffmpeg` on PATH, or bundled in Kdenlive.app.) What to look for:
- **Waveform**: signal should generally span without clipping highlights (flat-topped at the ceiling = blown) or crushing shadows (mashed at the floor = lost detail), unless that's an intentional look.
- **Vectorscope**: skin tones of all ethnicities fall along the same **skin-tone line** (toward magenta/orange). If faces sit off that line, white balance is off — fix it in the balance step.

## Skin tone is sacred

Audiences instantly read "wrong" skin. Protect it: after a look, check faces still land on the skin-tone line and don't go orange, green, or magenta. If a creative grade trashes skin, dial it back or you'd need a masked secondary (GUI). Healthy skin > a cool Instagram filter.

## The filters, by intent (all params need `av.`)

| Intent | Filter & params | Notes |
|---|---|---|
| Exposure / contrast / saturation | `avfilter.eq` `av.brightness`(−1..1) `av.contrast`(1=neutral) `av.saturation`(0..3) `av.gamma` | primary correction workhorse |
| Lift / gamma / gain color (3-way) | `avfilter.colorbalance` `av.rs av.gs av.bs`(shadows) `av.rm…`(mids) `av.rh…`(highlights), each −1..1 | the colorist's main tool for *matching* and *looks* |
| White balance | `avfilter.colortemperature` `av.temperature`(Kelvin, 6500=neutral) | warm <6500, cool >6500 — use in the *balance* step |
| Tone curves / looks | `avfilter.curves` `av.preset`(e.g. `increase_contrast`,`vintage`) or `av.all/av.r/av.g/av.b="0/0 0.5/0.6 1/1"` | film-like contrast, faded blacks |
| Apply a 3D LUT | `avfilter.lut3d` `av.file=look.cube` `av.interp=tetrahedral` | the cleanest way to ship a consistent look across shots |
| Gentle saturation of muted tones | `avfilter.vibrance` `av.intensity`(−2..2) | protects already-saturated skin better than raw saturation |

## Looks worth knowing (the *why*, then the recipe)

- **Teal & orange** — the most common cinematic look because skin (orange) and its complement (teal) maximize separation: faces pop off cool backgrounds. Push shadows/background toward teal, keep skin warm:
  `avfilter.colorbalance av.rs=-0.08 av.bs=0.12 av.rh=0.08 av.bh=-0.06` then `avfilter.vibrance av.intensity=0.3`. Don't overdo it — if skin goes orange-orange, you've gone too far.
- **Warm / golden** — comfort, nostalgia, "magic hour." Raise temperature slightly, lift mids: `avfilter.colortemperature av.temperature=5200` + `avfilter.eq av.gamma=1.05`.
- **Cool / clinical / tense** — modern thriller, tech. Lower temp, slightly crush blacks: `avfilter.colortemperature av.temperature=7800` + `avfilter.curves av.preset=increase_contrast`.
- **Faded film** — lift the black point so shadows aren't pure black (raises the curve's bottom-left): `avfilter.curves av.all="0/0.07 0.5/0.5 1/0.95"`. Reads as analog/vintage.

## Consistency = a LUT

The professional way to make 50 shots share one look is **not** to hand-grade each. Establish the look once (in the GUI, or as a `.cube` LUT), then `avfilter.lut3d av.file=look.cube` across every clip. Taste stays with the human (build the look once); the machine replays it everywhere — same principle as a darktable style for photos. Always **balance + match first**, *then* the LUT, or the shared look amplifies the mismatches underneath it.

## Data-driven auto-grade (a safe neutral starting point, not a look)

Before any creative grade, you can let the footage measure itself and apply a
*bounded, conservative* technical correction — the automated version of the
balance + primary steps. Measure the frame's statistics with `signalstats`, then
nudge toward neutral. The discipline that makes this safe: **bound every move**
(≈ ±8%, contrast ~0.94–1.08) so auto-grade only ever cleans up, never restyles —
a wild auto-grade is worse than none.

```bash
# read per-frame luma/saturation stats (sample ~10 frames across the clip)
"$FF" -i in.mp4 -vf "signalstats,metadata=print:file=-" -frames:v 300 -f null - 2>&1 \
  | grep -E "lavfi.signalstats.(YAVG|YMIN|YMAX|SATAVG)"
```
Turn the readings into a small correction: if `YAVG` sits low, lift brightness a
touch; if `YMAX−YMIN` is narrow (flat, low-contrast — typical of log/flat
profiles), add a little contrast; if `SATAVG` is low, a small vibrance bump.
Clamp each to the bounded range and apply through `avfilter.eq` /
`avfilter.vibrance` (still `av.` prefixed). This is exactly the move that rescues
a flat D-Log/S-Log clip to a neutral baseline before you place the look — and it
maps one-to-one onto a darktable exposure/contrast auto-preset for stills.

## HDR → SDR: the washed-out iPhone/mirrorless failure mode

Footage shot HDR (iPhone Dolby Vision, many mirrorless HLG/PQ profiles) looks
**grey, flat, and desaturated** when dropped onto an SDR timeline and exported —
because the HDR signal was never tonemapped down. Detect it from the container:

```bash
"$FFP" -v error -select_streams v:0 \
  -show_entries stream=color_transfer,color_primaries,color_space -of default=nw=1 in.mp4
```
`color_transfer` of `smpte2084` (PQ) or `arib-std-b67` (HLG) = HDR source →
tonemap it *before* grading, or every grade fights a broken base:

Homebrew's ffmpeg has no `zscale`, so the usual `zscale,tonemap,zscale` chain fails
here. Generate a LUT that does the same job (PQ or HLG curve, Hable highlight
roll-off, BT.709 out) and apply it with `lut3d`:

```bash
uv run --with numpy python "<base directory>/scripts/hdr-to-sdr-lut.py" --transfer pq --peak 1000 hdr.cube   # or --transfer hlg
ffmpeg -i in.mp4 -vf "lut3d=hdr.cube,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,format=yuv420p" -c:v libx264 -crf 16 sdr.mp4
```
Measured on a PQ test clip: each level from black to 4000 nits landed within 0.005
of the expected value, and HDR reference white (203 nits) lands at 71% of SDR white.
`--peak` is the mastering peak: raise it if highlights clip, lower it if the image
looks dim. Keep `setparams`: without it the output carries no BT.709 tags and players guess.
The LUT converts the transfer curve only; a BT.2020 to 709 gamut matrix made real DJI
footage oversaturated.
Note: a container tag can also *lie* the other way — footage tagged `bt709` that
is actually log (DJI D-Log M is the classic case). Trust an A/B test on one
reference frame over the tag when the image looks flat but the tag says SDR.

## Pitfalls
- **Oversaturation** — the most common amateur tell. Pull back; use `vibrance` over `saturation`.
- **Crushed blacks / blown highlights** — lost detail you can't recover. Check the waveform.
- **Grading before matching** — looks wrong no matter how good the look.
- **Forgetting the `av.` prefix** — renders clean, applies nothing. The silent failure. Verify a pixel changed.
