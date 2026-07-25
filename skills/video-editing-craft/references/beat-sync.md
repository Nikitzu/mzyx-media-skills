# Beat sync — cutting picture to the music grid (frame-accurate)

Read this when there's a **strong-rhythm music bed** and cuts/emphasis must land on the beat. This is the difference between "montage that feels amateur" and one that feels professional — and the #4 cause in the editing-rhythm "feels off" list. Goal: every hard cut and emphasis SFX within **≤3 frames** of a real beat (the perceptual threshold; ≤1.5f is ideal).

Tool stack on this machine: audio analysis in **python + librosa** (the accurate path); frame cutting in **melt/ffmpeg**; verification by extracting the rendered audio back out. librosa is not in system python — run one-off scripts with `uv run --with librosa --with scipy --python 3.11 script.py`.

> A prior real-footage reel (the KF drone edit) beat-synced with `aubio` bar-math: workable, but the detected BPM was a subdivision and the bar had to be reverse-engineered by hand. The librosa **grid-fit** below gives the true BPM and phase directly and adds a render-back check — prefer it.

## When to enable

Decide at the top, during "understand the footage":
- **Music already chosen** → run the analysis below *first*, then storyboard so every cut point is anchored to a beat number.
- **Music not chosen yet** → don't force-sync. Cut to content energy; pick and beat-align music later only if the piece wants it (hype/montage does; an emotional or dialogue piece usually doesn't).

## 1. Measure the beat grid — do NOT trust `beat_track`'s tempo scalar

`librosa.beat.beat_track` returns a *tempo number* that can be off by 2%+ (measured 129.2 vs a true 131.97) — but the *beat-time sequence* it returns is good. Fit a straight line to the whole sequence (least squares) to recover the true period `T` and phase `t0`:

```python
import numpy as np, librosa

y, sr = librosa.load("bgm.mp3", sr=None, mono=True)
tempo, beats = librosa.beat.beat_track(y=y, sr=sr, tightness=400, units="time")

i = np.arange(len(beats))
A = np.vstack([i, np.ones_like(i)]).T
(T, t0), *_ = np.linalg.lstsq(A, beats, rcond=None)   # t_i ≈ t0 + i*T
bpm = 60.0 / T
residual = beats - (t0 + i * T)
print(f"BPM={bpm:.2f}  t0={t0:.4f}s  T={T:.5f}s  resid ±{np.abs(residual).max()*1000:.0f}ms")
```

**Acceptance:** residual ≤ ±15 ms (half a frame at 30fps) → machine/programmed drums, grid is trustworthy. Large residual → a live/variable-tempo track; fit in segments, each with its own `t0`/`T`. For vocal-heavy or dense arrangements where `beat_track` wanders, split percussion first with `librosa.effects.hpss` and analyze that.

**Bars, not just beats.** Cut boundaries usually want *downbeats* (every 4th beat in 4/4), and shot lengths want whole-bar multiples so the piece breathes on the grid: `bar = 4 * T`. Longer holds = 2 or 3 bars. (The KF reel used bar = 1.674s; 2-bar shots = 3.348s.)

## 2. Locate the kick / accent beats — where the big hits pin

The 2–3 biggest cuts (open, peak, resolve) should land on the *strongest* beats, not just any beat. Find them from the kick band:

```python
from scipy.signal import butter, sosfilt
sos = butter(4, [40, 160], btype="band", fs=sr, output="sos")   # kick band
env = librosa.onset.onset_strength(y=sosfilt(sos, y), sr=sr)
times = librosa.times_like(env, sr=sr)
for n in range(int((times[-1]-t0)/T)):
    t = t0 + n*T
    e = env[np.argmin(np.abs(times - t))]
    # record (beat n, energy e); sort desc → top hits = big-slam candidate beats
```

Two products for the plan:
- **Energy map** — which beat the drop lands on, where the breakdown/quiet section sits. Shape the edit's energy curve against it (a breakdown is a natural place to let picture breathe).
- **Top-hit beat list** — pin the 2–3 loudest slams here.

**Gotcha (measured):** a big hit was pinned to a half-beat (b52.5) while the strongest kick was on the integer beat (b52) → render-back showed +5.75f error. Strong-drum accents are almost always on integer beats; only pin off-beat with env data to back it, never by ear.

## 3. Express the timeline in beat numbers, not raw frames

Constant-ize the grid and derive every cut frame from a beat number. Even in a shell/`seg`-style build (like the KF `build.sh`), compute durations as whole-bar multiples so cuts fall on downbeats automatically:

```
FPS=30 ; T=0.45465 ; T0=0.2244            # from step 1
beatF() { python3 -c "print(round(($T0 + $1*$T)*$FPS))"; }   # beat n -> frame
BAR=$(python3 -c "print(4*$T)")           # one bar in seconds
# a 2-bar shot duration in seconds = 2*BAR ; cut on downbeats = beatF(0,4,8,...)
```

Design rules:
- **Shot length in bars** (4/8 beats per shot). Accelerating section → step down to half/quarter beats for the run-in (e.g. cut beats `[48, 49.5, 50.5, 51, 51.25]` converging on a hit).
- **Step shots** (one action per beat — a list building, strikes landing) → map one cut per beat directly.
- Change the grid → change two constants (`T0`, `T`) and the whole thing re-times. Keep the SFX pin table on the *same* beat numbers so audio and picture never drift apart.

## 4. Render-back verification (closed loop — always do this)

Measure the beat grid from the *rendered file's* audio (not the source mp3) so encode/alignment offset is caught too, then compare each designed cut frame to the nearest measured beat:

```bash
ffmpeg -i out.mp4 -vn -acodec pcm_s16le /tmp/render-audio.wav
# re-run step-1 grid fit on /tmp/render-audio.wav, then diff:
# for each cut: error_frames = |cut_frame - round((t0 + nearest_n*T)*FPS)|
```

| Verdict | Error |
|---|---|
| Pass | ≤3f (perceptual threshold) |
| Ideal | ≤1.5f |
| Must fix | any cut >3f |

Any over-threshold cut → adjust its beat number / frame offset in step 3, re-render, re-measure until the whole table passes.

## Tool notes
- librosa/scipy: `uv run --with librosa --with scipy --python 3.11 script.py`.
- Vocal/complex tracks drift → `librosa.effects.hpss` to isolate percussion before fitting.
- Variable-tempo (DJ transitions, accelerando) → segment and fit each part separately.
