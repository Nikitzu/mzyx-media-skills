# Audio & mixing — the half of video people forget

Read this for the **sound pass**. Viewers tolerate imperfect picture but abandon bad audio within seconds — sound carries more of the perceived quality than the image does. Execution is `ffmpeg` (bundled at `/Applications/kdenlive.app/Contents/MacOS/ffmpeg`) for filters and loudness, and melt audio tracks for layering. Build the mix in layers, in this order.

## The mix hierarchy (build in this order, each serves the one above)

1. **Dialogue / voiceover — the priority.** Everything else exists to support it. It must be clear, consistent in level, and intelligible. Fix this first; mix everything else *relative to* it.
2. **Music.** Chosen for *emotion*, not just "a vibe." Sits *under* the voice — always ducked (see below). It shapes the feeling; it does not compete with the words.
3. **Sound effects / emphasis.** Whooshes on transitions, impacts on cuts, UI clicks, emphasis hits. Used sparingly and consistently; they punctuate, they don't decorate.
4. **Ambience / room tone.** The quiet bed of "the space" — room tone, traffic, wind, birds. Its absence is felt as dead, sterile, obviously-edited silence. A continuous low ambience bed glues cuts together and hides edits in the dialogue. This is the secret layer amateurs skip.

## Dialogue: make it clear first

- **Level**: bring dialogue to a consistent, comfortable level. Normalize loudness (below), not just peaks.
- **Noise reduction**: remove hiss/hum/air-conditioner with FFT denoise. Start gentle — over-denoised voice sounds underwater/robotic:
  ```
  ffmpeg -i in.wav -af "afftdn=nf=-25" out.wav        # nf = noise floor in dB; -20 gentle, -30 aggressive
  ```
- **High-pass** to cut rumble/plosives below the voice (voice lives ~80Hz–12kHz):
  ```
  ffmpeg -i in.wav -af "highpass=f=80" out.wav
  ```
- **De-ess** harsh "sss": `ffmpeg -i in.wav -af "deesser" out.wav`.
- **Light compression** to even out loud/soft delivery so every word sits in the same range:
  ```
  ffmpeg -i in.wav -af "acompressor=threshold=-18dB:ratio=3:attack=20:release=200" out.wav
  ```

## Loudness: master to the platform target (this is non-negotiable for pro delivery)

Don't master to *peaks* — master to **integrated loudness (LUFS)**, the standard every platform uses. Each platform normalizes to a target; deliver at it so your video isn't auto-turned-down or pumped up:

| Target | LUFS (integrated) | True peak |
|---|---|---|
| YouTube | −14 LUFS | −1 dBTP |
| Instagram / TikTok / Reels | −14 LUFS | −1 dBTP |
| Podcast / spoken | −16 LUFS | −1.5 dBTP |
| Broadcast (EBU R128) | −23 LUFS | −1 dBTP |

Use **two-pass `loudnorm`** (measure, then correct — far more accurate than one-pass):
```
# pass 1: measure (reads the printed JSON: input_i, input_tp, input_lra, input_thresh)
ffmpeg -i in.wav -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null -
# pass 2: apply with measured values
ffmpeg -i in.wav -af loudnorm=I=-14:TP=-1:LRA=11:measured_I=<i>:measured_TP=<tp>:measured_LRA=<lra>:measured_thresh=<thresh>:linear=true out.wav
```

## Music ducking — the move that makes mixes sound professional

Music at a fixed level either drowns the voice or sits uselessly low. The pro solution is **sidechain ducking**: the music automatically dips whenever the voice is present, then rises in the gaps. The viewer never consciously notices — they just understand every word *and* feel the music.
```
ffmpeg -i music.wav -i voice.wav -filter_complex \
"[0:a][1:a]sidechaincompress=threshold=0.05:ratio=8:attack=20:release=400[ducked]" \
-map "[ducked]" ducked_music.wav
```
Then mix the ducked music under the voice. Rule of thumb: under speech, music should sit roughly 12–18 dB below the dialogue; in instrumental gaps it can come up.

## Combining layers
Mix multiple beds with `amix` (then loudnorm the *result*, not each part):
```
ffmpeg -i voice.wav -i ducked_music.wav -i ambience.wav -filter_complex \
"[0:a][1:a][2:a]amix=inputs=3:duration=longest:weights=1 0.5 0.25[out]" -map "[out]" mix.wav
```
For layering inside the edit itself, use separate melt audio tracks with a `mix` transition and per-track volume (`avfilter.volume av.volume=0.3`) — see `kdenlive-video-editing/references/mlt-xml.md`.

## SFX vocabulary — punctuate, don't decorate

Pick the sound family by the **kind of piece**, not by the on-screen event. A cinematic/promo edit uses a *film* vocabulary; reaching for game-UI sounds (click / pluck / glass tap) makes it read as a phone game — a repeatedly-fatal mistake in practice. The working cinematic set:

| Family | Use | Typical length |
|---|---|---|
| **whoosh** | camera moves, fast reframes, elements flying in/out | 0.8–2.3s |
| **impact** | a landing, a snap-to, a title stamping down | 0.5–4s |
| **riser** | tension build into a reveal or the finale | 4–5s |
| **sparkle / shimmer** | light reveals, scan sweeps, a closing glint | 2–4.5s |
| **transition** | one soft hit per scene change / brand settle | 0.5–1.3s |

Keep the SFX layer as a **declarative pin table** — a list of `{frame, file, volume}` with each row commented to its picture action ("hero move: whoosh up on the pop"), rather than dropping sounds by feel. Pin frames **relative to the shot start** (`shot.from + offset`, or `beatF(n)` on a synced piece — see `beat-sync.md`), never as bare absolute frames: change one shot's length and everything downstream re-times itself instead of going stale.

## The riser → impact → sparkle phrase (the finale句式)

The single most reusable sound shape for a big moment (especially an outro/payoff): build, hit, ring out.

```
riser  (starts as the assembly/build begins)
   → ~35f later → impact  (the payoff lands; the loudest single SFX in the piece)
      → ~25f later → sparkle  (the ring-out / afterglow)
```

Everything else is small: scene change = one soft transition; a title appears = one unified swoosh; a click/confirm = one sharp accent (give it the highest SFX loudness so it reads as *the* interaction).

## Repeated hits — kill the machine-gun effect

When the same action fires many times in a row (list items dropping in, strikes landing), identical repeated samples sound mechanical. Three moves, combined — no pitch-shifting needed:

1. **Alternate two near-identical samples** (A/B/A/B…).
2. **Ladder the volume down** along the run (e.g. 0.40 → 0.37 → 0.34 → 0.31 → 0.28 → 0.25) for a natural distance/decay feel.
3. **Tighten the interval to match the on-screen acceleration** (8f → 3f). When they get too dense to resolve individually, **let the whole run fade into a single whoosh** — the ear can't separate blurred repeats any more than the eye can.

Target: a run you can *count the rhythm of*, not a stutter.

## Layer levels & headroom
Sit the music bed low enough to leave room for SFX and voice (a fixed bed around −9 to −12 dB under dialogue, ~0.34 linear as a starting point) and let SFX span a range (roughly 0.2–0.6 linear) so **loudness itself signals importance** — the key interaction hit loudest, the tail of a repeat run quietest. Sound is done *after* picture is locked: any change to shot length/order means re-pinning the SFX table against the new timeline (a fixed part of "the timeline moved" cleanup).

## Music selection (taste, briefly)
- Match the track's **energy and tempo to the cut rate** you're going for (and cut picture to its beat — see editing-rhythm).
- Let the music's **structure** drive structure: drop the beat on the reveal, pull music out for an emotional/quiet beat then bring it back.
- **Silence is a tool.** Cutting the music out entirely for a moment hits harder than any swell.
- Watch licensing for published work (royalty-free / licensed only).

## Diagnosing bad audio
- **"Sounds amateur / hollow"** → no ambience bed; add room tone under everything.
- **"Can't hear the words over the music"** → not ducked; apply sidechain.
- **"Levels jump around"** → no loudness normalization + no dialogue compression.
- **"Voice sounds harsh/boomy"** → needs high-pass (boom) or de-ess (harsh).
- **"Too quiet/loud vs other videos"** → not mastered to the platform LUFS target.
