#!/bin/bash
# usage: FILM_DIR=project render.sh <l|h|d> scenes.py Scene [Scene ...]
#   l  quick look (854x480, 10 fps)     h  the film (1920x1080, 30 fps)     d  the slide variant (DECK=1, 1920x1080, 20 fps)
# One scene = one file. Never run two renders into the same media directory at once: the LaTeX cache collides.
set -u
here="$(cd "$(dirname "$0")" && pwd)"; export PYTHONPATH="$here:${PYTHONPATH:-}"
export FILM_DIR="${FILM_DIR:-$PWD}"; cd "$FILM_DIR"
q=$1; f=$2; shift 2
for s in "$@"; do
  case $q in
    h) args="-r 1920,1080 --fps 30"; md=media_h; out=out_h_${s}.mp4; deck=0 ;;
    d) args="-r 1920,1080 --fps 20"; md=media_d; out=out_d_${s}.mp4; deck=1 ;;
    *) args="-r 854,480 --fps 10";   md=media_l; out=out_l_${s}.mp4; deck=0 ;;
  esac
  DECK=$deck manim $args --disable_caching --progress_bar none -v WARNING --media_dir $md -o ${s}.tmp.mp4 "$f" "$s" 2>&1 | grep -vE "^\s*$|Manim Community" | tail -8
  o=$(find $md -name "${s}.tmp.mp4" | head -1); [ -n "$o" ] && mv "$o" "$out"     # renamed only when the render finished
done
