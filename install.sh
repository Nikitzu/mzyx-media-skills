#!/usr/bin/env bash
# Install these video-editing skills into Claude Code by symlinking each
# skill directory into ~/.claude/skills/. Re-runnable (idempotent).
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
mkdir -p "$DEST"

for skill in "$REPO"/skills/*/; do
  name="$(basename "$skill")"
  target="$DEST/$name"
  if [ -L "$target" ]; then
    rm "$target"
  elif [ -e "$target" ]; then
    echo "! $name already exists in $DEST and is not a symlink — backing up to $name.bak"
    mv "$target" "$target.bak"
  fi
  ln -s "${skill%/}" "$target"
  echo "linked $name -> $target"
done

echo
echo "Done. Restart Claude Code (or /reload) so it picks up the skills."
echo "Requires: Kdenlive.app (bundles ffmpeg/ffprobe/melt) for video,"
echo "darktable (darktable-cli) for photo, and 'uv' for beat-sync analysis."
