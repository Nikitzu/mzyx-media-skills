# Composition & reframe — framing, and horizontal↔vertical without decapitating people

Read this when choosing shots, judging framing, placing titles/graphics in safe areas, or **reframing footage for a different aspect ratio**. The reframe craft maps directly to melt's `avfilter.crop` + profile (see `kdenlive-video-editing/references/mlt-xml.md`, "Reframe 16:9 → 9:16").

## Shot sizes (the vocabulary)

Each size does a job; *varying* them keeps an edit alive and signals intent:
- **Wide / establishing** — where we are, the geography. Use to open a scene/orient the viewer.
- **Medium** — the conversational workhorse; person + context.
- **Close-up** — emotion, importance, detail. The CU is how you tell the viewer "this matters." Spend them deliberately.
- **Extreme close-up** — intensity, a key detail (eyes, hands, a product feature).
Cut *between sizes* (wide→medium→close) to build a scene; cutting between two shots of the same size and angle reads as a jump cut (see editing-rhythm).

## Framing rules (and when to break them)

- **Rule of thirds**: place the subject / eyes on the thirds lines, not dead center. Centered framing reads as formal/symmetrical (sometimes exactly right — e.g. a confident piece-to-camera); off-center reads as natural and dynamic.
- **Headroom**: a little space above the head — not too much (subject sinks), not clipped (cramped). For tight CUs it's fine to crop the top of the head; that's intimacy, not error.
- **Lead room / nose room**: leave space in the direction a subject looks or moves, so they aren't "looking at the edge." A profile looking right wants space on the right.
- **Eyeline height**: eyes roughly on the upper third is the natural resting place for faces.

## The 180° rule (screen direction)

Keep the camera on one side of an imaginary line between two subjects, so person A is consistently frame-left and person B frame-right across cuts. Cross the line and they appear to swap sides — disorienting. This is why screen direction must be consistent (someone exiting frame-right enters the next shot frame-left). When you must cross, do it with an on-screen move or a neutral head-on shot to bridge.

## Reframing aspect ratios — the core technical craft here

Different platforms need different shapes: **16:9** (YouTube/landscape), **9:16** (Reels/TikTok/Shorts/Stories), **1:1** (feed posts), **4:5** (Instagram portrait, more screen than 1:1). The user's footage is typically 4K-horizontal and 2.7K-vertical.

**Never just squash to fit.** A consumer rescale distorts faces. To change aspect you **crop a window** out of the source and let it fill the new frame — and *where* you put that window is an editorial decision:

- **Keep the subject in the crop.** The whole risk of horizontal→vertical is cutting the subject's head off or framing them at the edge. Find where the subject is and center the crop window on them, respecting headroom and lead room (above).
- **Pan the window when the subject moves.** A static center-crop loses a subject who walks across a wide frame. For important moves, shift the crop's `av.x` over time (keyframed crop in the GUI, or segment the clip and crop each segment to follow the action).
- **Reframe ≠ free.** Cropping into 4K to make 9:16 throws away pixels but 4K→1080-tall vertical still has resolution to spare. Cropping into 1080 footage will soften — prefer the highest-res source.

Crop a centered 9:16 slice out of a 3840×2160 (4K) frame — width = 2160 × 9/16 ≈ 1215, full height, centered (`av.x` = (3840−1215)/2 ≈ 1312):
```xml
<profile width="1080" height="1920" display_aspect_num="9" display_aspect_den="16"
         frame_rate_num="25" frame_rate_den="1" sample_aspect_num="1" sample_aspect_den="1"/>
<producer id="src" in="0" out="300">
  <property name="resource">/path/horizontal-4k.mp4</property>
  <filter mlt_service="avfilter.crop">
    <property name="av.w">1215</property><property name="av.h">2160</property>
    <property name="av.x">1312</property><property name="av.y">0</property>
  </filter>
</producer>
```
Move `av.x` toward 0 to favor a left-framed subject, toward (3840−1215) for a right-framed one. The cropped window scales to the vertical profile automatically. (Same idea for 1:1 or 4:5 — set the profile, crop a matching window.)

**Following a moving subject (drone shots, people walking).** A fixed `av.x` loses a subject that crosses the frame. `scripts/jev-reframe.py` asks TypeSafe's Jev where the subject is (a Box question) in a frame every 0.5 s, and moves the crop window along a line between those points:

```bash
python3 "<base directory>/scripts/jev-reframe.py" clip.mp4 "the boat" --aspect 9:16 --out clip-vertical.mp4
# prints the ffmpeg crop filter too, for a melt or ffmpeg build of your own
```

Measured on a test clip with a known path: Box put the subject's centre within 0.01 of the frame width, and the subject stayed at 0.47 to 0.52 of the vertical frame for the whole pass. Write the subject the way it looks ("the red rectangle", "the white boat"), not where you think it is: a wrong detail ("on the grass" for something above the grass) makes Jev's "is it visible?" check say no, and the crop then holds still rather than chase a guess. Frames where the subject is missing or unsure (a cut, the subject leaving frame) also hold the last position. Use `--smooth 1` or more if real footage makes the box jitter, `--every` lower for fast movers.

Costs and limits: one request per sampled frame, about 3,900 input tokens each (a 60 s clip at 0.5 s is 120 requests). Frames leave the machine for TypeSafe. Box is a TypeSafe preview feature, so check a contact sheet of the result. Needs `TYPESAFE_API_KEY` or the keychain item `typesafe-api-key`.

**When cropping loses too much** (e.g. two people at opposite edges of a wide), the alternatives: a **blurred-background fill** (source centered at full width over a blurred, scaled copy of itself filling the vertical frame) — acceptable for talking-head/social; or **letterbox** (fit whole frame, bars top/bottom) — honest but wastes screen on mobile. Prefer a smart crop; fall back to blur-fill; letterbox last.

## Safe areas & title placement

- Keep essential graphics/text within the **action-safe** (~90%) and titles within **title-safe** (~80%) region — platform UI (captions, usernames, buttons) and screen edges eat the outer margin, *especially* the bottom third on TikTok/Reels.
- **Lower-thirds** sit in the lower third but inside title-safe — not jammed to the very bottom where the platform's caption/UI overlaps.
- **Legibility**: text needs contrast against the footage — a subtle scrim/shadow/box behind it, a clean sans for captions, sized to read on a phone. Never let a title fight a busy background.
- **Don't fight the footage**: graphics support, they don't compete. If a title obscures the subject, move it or the shot.

## Captions (burn-in placement)
Social is watched silent — captions aren't optional (see delivery-specs.md for the workflow). Place them centered, in the safe zone above the platform UI, high-contrast, a few words at a time. Burn-in for platforms that don't show uploaded subtitle tracks reliably.
