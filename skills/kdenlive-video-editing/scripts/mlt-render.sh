#!/usr/bin/env bash
# mlt-render.sh — render a Kdenlive/MLT project (or a single media file) to H.264
# using melt from PATH (Homebrew), or the copy bundled inside Kdenlive.
#
# DEFAULT BEHAVIOUR: keep the SOURCE resolution (no rescale). This is what you want for
# 4K horizontal and 2.7K vertical footage — CRF quality encoding adapts to any resolution,
# so the same preset produces correctly-sized 4K or 2.7K output automatically.
#
# Usage:
#   mlt-render.sh <input.kdenlive|.mlt|media-file> <output-dir> [--quality native|master|web|1080p|720p] [--name BASENAME]
#
# Quality presets:
#   native  -> source resolution, CRF 18   high quality, recommended default
#   master  -> source resolution, CRF 16   archival / near-lossless, larger files
#   web     -> source resolution, CRF 23   smaller files for upload, same resolution
#   1080p   -> downscale to 1920x1080, CRF 20   (only when you explicitly want smaller)
#   720p    -> downscale to 1280x720,  CRF 23
#
# Source media is never modified. Downscale presets preserve aspect via the consumer;
# for vertical 9:16 reframing of horizontal footage use a crop filter (see the skill).

set -euo pipefail

MELT="$(command -v melt || echo /Applications/kdenlive.app/Contents/MacOS/melt)"
[ -x "$MELT" ] || { echo "melt not found: install it (brew install mlt) or Kdenlive" >&2; exit 1; }

INPUT="${1:-}"; OUTDIR="${2:-}"
[ -n "$INPUT" ] && [ -n "$OUTDIR" ] || { echo "usage: mlt-render.sh <input> <output-dir> [--quality ...] [--name ...]" >&2; exit 2; }
[ -f "$INPUT" ] || { echo "input not found: $INPUT" >&2; exit 2; }
shift 2

QUALITY="native"; NAME=""
while [ $# -gt 0 ]; do
  case "$1" in
    --quality) QUALITY="$2"; shift 2;;
    --name)    NAME="$2";    shift 2;;
    *) echo "unknown arg: $1" >&2; exit 2;;
  esac
done

[ -n "$NAME" ] || NAME="$(basename "${INPUT%.*}")"
mkdir -p "$OUTDIR"

# preset -> crf, downscale width/height (0 = keep source resolution)
case "$QUALITY" in
  native) CRF=18; W=0;    H=0;;
  master) CRF=16; W=0;    H=0;;
  web)    CRF=23; W=0;    H=0;;
  1080p)  CRF=20; W=1920; H=1080;;
  720p)   CRF=23; W=1280; H=720;;
  *) echo "unknown quality: $QUALITY (native|master|web|1080p|720p)" >&2; exit 2;;
esac

OUT="$OUTDIR/${NAME}_${QUALITY}.mp4"
cmd=("$MELT" "$INPUT" -consumer avformat:"$OUT"
  vcodec=libx264 crf="$CRF" preset=medium pix_fmt=yuv420p progressive=1
  acodec=aac ab=256k movflags=+faststart)
[ "$W" != "0" ] && cmd+=(width="$W" height="$H")

echo ">> rendering '$QUALITY' (CRF $CRF, resolution: ${W:-source}) -> $OUT"
"${cmd[@]}" 2>&1 | tail -2
echo "done -> $OUT"
