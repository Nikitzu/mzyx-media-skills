# Delivery & specs — finishing for the target

Read this for the **deliver** pass: matching the export to where it's going, captions, and quality intent. Execution is `mlt-render.sh` (the kdenlive skill's render helper) and `ffmpeg` (bundled) for subtitle work. The guiding principle from the user's stack: **output mirrors the source resolution and quality by default — never auto-downscale** unless a smaller deliverable is explicitly requested.

## Know the target before you render

Editorial decisions (pacing, aspect, captions) depend on *where it's going*. Confirm the platform, then deliver to its shape and norms.

| Platform | Aspect | Typical res | Loudness | Captions | Notes |
|---|---|---|---|---|---|
| YouTube (landscape) | 16:9 | up to source (4K fine) | −14 LUFS | recommended | front-load hook; chapters help |
| YouTube Shorts | 9:16 | 1080×1920 | −14 LUFS | yes | ≤60s, vertical |
| Instagram Reels / TikTok | 9:16 | 1080×1920 | −14 LUFS | **yes (silent viewing)** | keep UI-safe zones clear |
| Instagram feed | 1:1 or 4:5 | 1080×1080 / 1080×1350 | −14 LUFS | yes | 4:5 wins more screen than 1:1 |
| Instagram Stories | 9:16 | 1080×1920 | −14 LUFS | yes | 15s segments |
| Podcast (video) | 16:9 | source | −16 LUFS | optional | speech loudness target |
| Broadcast / archive | 16:9 | source / master | −23 LUFS (EBU R128) | per spec | highest quality master |

Aspect/reframe craft → `composition-reframe.md`. Loudness targets → `audio-mixing.md`.

## Rendering — preserve the source by default

Use the render helper; its default keeps source resolution at CRF 18 (perceptually transparent), correct for both 4K-horizontal and 2.7K-vertical:
```
~/.claude/skills/kdenlive-video-editing/scripts/mlt-render.sh <input> <out-dir> [--quality native|master|web|1080p|720p] [--name NAME]
```
- **native** (default) — source resolution, CRF 18. The right answer almost always.
- **master** — CRF 16, archival/near-lossless. Use for the *master* you keep, then derive platform versions from it.
- **web** — CRF 23, smaller upload, same resolution.
- **1080p / 720p** — only when a smaller deliverable is explicitly asked for.

**Quality intent**: edit and master at the highest quality, *then* derive per-platform exports from that master — never edit from an already-compressed export (generation loss compounds). One high-quality master → many targeted deliveries.

## Captions & subtitles (essential for social, good practice everywhere)

Most social video is watched **muted** — uncaptioned content simply doesn't land. Workflow:

1. **Transcribe.** `whisper.cpp` is installed and produces an SRT locally for free. Whisper wants 16kHz mono WAV, so extract audio first, then transcribe:
   ```
   /Applications/kdenlive.app/Contents/MacOS/ffmpeg -i in.mp4 -ar 16000 -ac 1 audio.wav -y
   whisper-cli -m ~/.cache/whisper-cpp/ggml-base.en.bin -f audio.wav -osrt -of subs   # -> subs.srt
   ```
   Binary is `whisper-cli`; the `base.en` model (English, fast) is expected at `~/.cache/whisper-cpp/ggml-base.en.bin`. It is not installed with whisper.cpp; download it once (148 MB, SHA-1 `137c40403d78fd54d454da0f9bd998f78703390c`):
   ```
   mkdir -p ~/.cache/whisper-cpp && curl -L -o ~/.cache/whisper-cpp/ggml-base.en.bin https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.en.bin
   ```
   Subtitle timing from whisper.cpp is fine for captions but too loose for cutting; for cuts on words see story-structure.md. For other languages or higher accuracy, download a larger/multilingual model (e.g. `ggml-small.bin`) from huggingface.co/ggerganov/whisper.cpp and point `-m` at it. Always sanity-check the SRT — auto-transcripts need a proofread pass before burn-in.
2. **Soft subtitles** (toggleable, preferred for YouTube which renders uploaded tracks) — mux the SRT as a track:
   ```
   ffmpeg -i in.mp4 -i subs.srt -c copy -c:s mov_text -metadata:s:s:0 language=eng out.mp4
   ```
3. **Burned-in** (baked into pixels — needed for TikTok/Reels/Stories where uploaded tracks are unreliable, and for guaranteed styling):
   ```
   ffmpeg -i in.mp4 -vf "subtitles=subs.srt:force_style='FontName=Helvetica,FontSize=20,PrimaryColour=&HFFFFFF&,OutlineColour=&H000000&,BorderStyle=3,Alignment=2,MarginV=120'" -c:a copy out.mp4
   ```
   `Alignment=2` = bottom-center; raise `MarginV` to lift captions above the platform UI/safe zone (see composition-reframe). High contrast (white fill + dark outline/box via `BorderStyle=3`) so they read on any footage. Keep to a few words on screen at once.

## Codec & container intent (don't over-think it, do get it right)
- **H.264 + AAC in MP4 with `+faststart`** is the universal delivery default — plays everywhere, streams progressively (the render helper does this). Stick with it for any platform upload.
- **CRF, not bitrate targets**, for quality-first delivery: CRF holds quality constant and adapts the bitrate to the content/resolution, so the same setting is right for 4K and vertical. Lower CRF = higher quality/bigger file (18 transparent, 16 archival, 23 web).
- **H.265/HEVC** only if a smaller file at equal quality is specifically needed *and* the destination supports it — H.264 is the safer interoperable choice.

## QC checklist before you call it done
- **Hook**: does the first 3 seconds earn attention? (story-structure)
- **Aspect & safe areas**: correct shape for the platform; nothing important under the UI zone. (composition-reframe)
- **Audio**: mastered to the platform LUFS; dialogue clear; music ducked; no clipping. (audio-mixing)
- **Color**: shots matched; skin tones true; no clipping/crushing. (color-grading)
- **Captions**: present and legible if it's social/silent-viewed.
- **The render actually succeeded**: output file exists and is non-zero; melt/ffmpeg exit 0. A clean log but missing/empty file means it failed — surface the last stderr lines, never claim success blind.
