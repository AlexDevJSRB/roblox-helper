#!/bin/bash
# Daily web/mobile snapshots for web-google-analyst (called at the end of game-idea-scout/scripts/daily.sh). Network only, no tokens.
# Playables, CrazyGames, Poki, App Store ≈ 1 min; Google Play ≈ 5–10 min. Each step capped at 30 min; one failing source does not stop the rest.
K="$(cd "$(dirname "$0")" && pwd)"; PY=/usr/local/bin/python3; [ -x "$PY" ] || PY=python3
lim() { perl -e 'alarm shift; exec @ARGV or die "exec: $!"' 1800 "$@"; }
echo "== web $(date '+%F %T')"
for s in "yt snapshot" "cg snapshot" "poki snapshot" "as snapshot" "gp snapshot"; do
  lim $PY "$K/market.py" $s 2>&1 | grep -v '^  …' | tail -2; echo "$s rc=${PIPESTATUS[0]}"
done
