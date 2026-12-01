#!/usr/bin/env bash
# Copy skills into Claude Code's skills folder.
# Usage:
#   ./install.sh                 -> all skills into ~/.claude/skills
#   ./install.sh tiktok viral    -> only sources whose folder name matches any keyword
#   TARGET=.claude/skills ./install.sh   -> install into a project instead
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
TARGET="${TARGET:-$HOME/.claude/skills}"
mkdir -p "$TARGET"
count=0
for src in "$ROOT"/vendor/*/; do
  vendor="$(basename "$src")"
  if [ "$#" -gt 0 ]; then
    match=0; for k in "$@"; do [[ "${vendor,,}" == *"${k,,}"* ]] && match=1; done
    [ "$match" -eq 1 ] || continue
  fi
  prefix="$(echo "$vendor" | cut -d_ -f1 | tr '[:upper:]' '[:lower:]')"
  while IFS= read -r -d '' f; do
    dir="$(dirname "$f")"
    name="$(basename "$dir")"; [ "$dir" = "${src%/}" ] && name="$vendor"
    dest="$TARGET/${prefix}--${name}"
    rm -rf "$dest"; cp -R "$dir" "$dest"; count=$((count+1))
  done < <(find "$src" -name SKILL.md -print0)
done
echo "Installed $count skills into $TARGET"
