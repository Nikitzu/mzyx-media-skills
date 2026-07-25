#!/usr/bin/env bash
# dt-export.sh — batch develop/export photos through darktable's headless engine.
#
# Usage:
#   dt-export.sh <input-dir-or-file> <output-dir> [--style NAME] [--xmp FILE] \
#                [--variants web,print,social,full] [--ext jpg|png|tif]
#
# Variants (max bounding box, longest side):
#   web    -> 2048px  jpg  sRGB      (online sharing)
#   social -> 1080px  jpg  sRGB      (instagram/stories source)
#   print  -> 0 (full) tif  AdobeRGB  (16-bit, for printing)
#   full   -> 0 (full) jpg  sRGB      (full-res jpeg)
# Default variants: web
#
# Originals are never modified. The darktable GUI may stay open (uses :memory: library).

set -euo pipefail

DT="/Applications/darktable.app/Contents/MacOS/darktable-cli"
[ -x "$DT" ] || { echo "darktable-cli not found at $DT" >&2; exit 1; }

INPUT="${1:-}"; OUTDIR="${2:-}"
[ -n "$INPUT" ] && [ -n "$OUTDIR" ] || { echo "usage: dt-export.sh <input> <output-dir> [--style N] [--xmp F] [--variants ...] [--ext ...]" >&2; exit 2; }
[ -e "$INPUT" ] || { echo "input not found: $INPUT" >&2; exit 2; }
shift 2

STYLE=""; XMP=""; VARIANTS="web"; FORCE_EXT=""
while [ $# -gt 0 ]; do
  case "$1" in
    --style)    STYLE="$2"; shift 2;;
    --xmp)      XMP="$2";   shift 2;;
    --variants) VARIANTS="$2"; shift 2;;
    --ext)      FORCE_EXT="$2"; shift 2;;
    *) echo "unknown arg: $1" >&2; exit 2;;
  esac
done

mkdir -p "$OUTDIR"

run_variant() {
  local name="$1" w="$2" h="$3" ext="$4" icc="$5"
  [ -n "$FORCE_EXT" ] && ext="$FORCE_EXT"
  local sub="$OUTDIR/$name"; mkdir -p "$sub"
  local out
  if [ -d "$INPUT" ]; then out="$sub/\$(FILE_NAME).$ext"; else out="$sub/$(basename "${INPUT%.*}").$ext"; fi

  local -a cmd=("$DT" "$INPUT")
  [ -n "$XMP" ] && cmd+=("$XMP")
  cmd+=("$out" --width "$w" --height "$h" --hq true --upscale false --out-ext "$ext" --icc-type "$icc")
  [ -n "$STYLE" ] && cmd+=(--style "$STYLE" --style-overwrite)
  cmd+=(--apply-custom-presets false --core --library :memory:)

  echo ">> variant '$name' (${w:-full}px, $ext, $icc) -> $sub"
  "${cmd[@]}"
}

IFS=',' read -ra V <<< "$VARIANTS"
for v in "${V[@]}"; do
  case "$v" in
    web)    run_variant web    2048 2048 jpg SRGB;;
    social) run_variant social 1080 1080 jpg SRGB;;
    print)  run_variant print  0    0    tif ADOBERGB;;
    full)   run_variant full   0    0    jpg SRGB;;
    *) echo "unknown variant: $v (use web,social,print,full)" >&2; exit 2;;
  esac
done

echo "done. output in: $OUTDIR"
