#!/usr/bin/env bash
# Usage: sky.sh [auto|day|night] <out>   Copies the right artwork for the time in Karachi.
set -euo pipefail
want="${1:-auto}"; out="$2"; now=$((10#$(TZ=Asia/Karachi date +%H%M)))
if [ "$want" != day ] && [ "$want" != night ]; then
  if [ "$now" -ge 615 ] && [ "$now" -lt 1815 ]; then want=day; else want=night; fi
fi
mkdir -p "$out"
for f in assets/*.svg; do
  n="$(basename "$f" .svg)"
  case "$n" in *-night) continue ;; esac
  if [ "$want" = night ]; then cp "assets/$n-night.svg" "$out/$n.svg"; else cp "$f" "$out/$n.svg"; fi
done
echo "$want" > "$out/sky.txt"
