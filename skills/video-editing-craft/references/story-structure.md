# Story & structure — what to keep, in what order

Read this for the **understand / spine / assembly** passes — *before* any cutting finesse. Structure is decided here; rhythm (editing-rhythm.md) refines it later. No tool executes "story" — this is pure judgment that then drives which clips you trim and concat.

## Understand the footage first (be content-aware, never edit blind)

You cannot make good editorial decisions about footage you haven't seen. Before deciding anything:
- **Watch it / sample it.** Extract frames so you can actually see the content, and (for spoken footage) get a transcript so you can edit on the words:
  ```
  ffmpeg -i in.mp4 -vf fps=1/2 frames/%03d.jpg          # one frame every 2s to survey content
  ffmpeg -i in.mp4 -vf "select='gt(scene,0.1)',showinfo" -vsync vfr scenes/%03d.jpg   # frames at scene changes
  ```
  (`ffmpeg` is bundled in Kdenlive.app.) Seeing frames costs image tokens but makes every downstream decision real instead of guessed.
- **Log selects.** Note the best moments, the usable takes, the strongest line readings, the sync points, the energy peaks. The edit is built *from* the selects, not from the raw tape in order.

## Find the spine

State, in **one sentence**, what this video is about and what carries the viewer from first frame to last. Examples: "A day in the life that builds to the sunset payoff." "Three tips, each proven by a clip, landing on a CTA." "An emotional arc from struggle to breakthrough." Everything serves the spine; anything that doesn't is a darling to kill. If you can't state the spine, you can't cut — clarify with the user first.

## Assembly: story order before timing

Lay selects in the order that tells the story, with **zero attention to pacing finesse**. For spoken pieces this is the "radio edit" — get the *words and sequence* right first; you'll tighten timing in the rough cut. It will be too long. That's correct — you can't tighten a structure that isn't there yet. Trim/concat with melt:
```
"$MELT" sel1.mp4 sel2.mp4 sel3.mp4 -consumer avformat:assembly.mp4 vcodec=libx264 crf=18 acodec=aac
```

### Cutting on words (talking head, interview, voiceover)

A radio edit needs each word's start and end to the frame. Transcript timestamps are not good enough for that. Measured on speech with known phrase edges: whisper.cpp and faster-whisper placed phrase edges 0.2 to 1 s off, often stretching the last word into the pause. whisperX aligns every word to the audio and placed phrase starts within 22 ms and ends 40 to 100 ms early:

```python
# uv run --with whisperx --python 3.11 python words.py
import whisperx
audio = whisperx.load_audio("audio.wav")
r = whisperx.load_model("base.en", "cpu", compute_type="int8").transcribe(audio, batch_size=4)
am, meta = whisperx.load_align_model(language_code="en", device="cpu")
words = [w for s in whisperx.align(r["segments"], am, meta, audio, "cpu")["segments"] for w in s["words"] if "start" in w]
# each w: {"word", "start", "end", "score"}
```

The first run downloads about 400 MB of models and took 47 s; later runs are faster. Pad every out point by 100 to 150 ms so the last sound of a word is not clipped.

For cuts at pauses only (removing dead air between sentences), no transcript is needed: ffmpeg's silence detector found every pause edge within 7 ms.

```bash
ffmpeg -i audio.wav -af silencedetect=noise=-35dB:d=0.25 -f null - 2>&1 | grep -E "silence_(start|end)"
```

Raise `noise` toward -30 dB for a noisy room, and lengthen `d` to keep natural breaths. Both were measured on clean synthetic speech; a noisy room or music under the voice will be worse, so listen to every cut.

## The hook — earn the first 3 seconds

Retention is decided immediately, and brutally so on vertical/short-form where a thumb is hovering. Rules:
- **Open on your strongest moment**, a motion, or an unanswered question — never a slow fade-up, a logo, a slate, or throat-clearing.
- **Front-load the payoff or the promise.** Show a flash of where this is going ("by the end, this empty room becomes…") then deliver.
- **No dead air at the top.** Trim every frame before the first interesting thing.

## Structures by format (match the shape to the platform)

- **Short-form vertical (Reels/TikTok/Shorts, ≤60s)**: Hook (0–3s) → rapid value/payoff delivery → loop or hard CTA. Relentless pace, no setup, captions on (watched silent). The hook *is* the strategy.
- **YouTube (mid-form)**: Hook/cold-open → brief promise of what's coming → body in clear segments → payoff → CTA/outro. Re-hook every ~30–60s with a new question or visual change to fight drop-off. Avoid long intros.
- **Documentary / narrative**: Classic arc — setup → rising tension/complication → climax → resolution. Earn emotional beats; give them room (slower pace, see editing-rhythm "build then release").
- **Promo / product**: Problem → solution → proof/benefit → CTA. Tight, benefit-led, every shot sells.
- **Montage / highlight reel**: No narration needed; structure by *energy* — build intensity, cut to music, peak, button. Order by escalation, not chronology.

## The three-act feel (even in 30 seconds)

Almost any watchable video has: a **beginning** that hooks and sets up, a **middle** that develops and builds (the longest part, and where things should *escalate* not plateau), and an **end** that pays off and resolves. Even a 30-second clip benefits from this shape. The most common structural failure is a saggy, plateaued middle — keep raising the stakes/interest, or cut the slack.

## Pre-cut planning (when there's a lot of footage)
For a big project, plan before touching the timeline: spine sentence → list of selects with rough timecodes → an order (a paper edit / shot list). Then assemble. Cutting straight into raw footage with no plan produces meandering edits — the structure decision is cheaper and clearer made on paper first.

## Diagnosing structure problems
- **"Loses me partway"** → saggy middle; escalate or cut, and add re-hooks.
- **"Doesn't grab me"** → weak hook; open on the strongest moment, kill the intro.
- **"Feels pointless / meandering"** → no spine; define the one-sentence through-line, then cut everything that doesn't serve it.
- **"Ends flat"** → no payoff/resolution; the structure promised something the end didn't deliver.
(If the order is right but it *drags* or feels *choppy*, that's a rhythm problem → editing-rhythm.md.)
