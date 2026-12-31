#!/bin/bash
# Daily roblox-analyst job, called from game-idea-scout/daily.sh (launchd com.gamefactory.scout). No AI, network only.
# 1) score past CCU forecasts → market/forecasts/CHECK.md  2) risers list → market/trends/risers-YYYY-MM-DD.txt (Mondays: weekly trends input)
GF="$(sed -n 's/^- GameFactory: `\(.*\)`.*/\1/p' "$HOME/.claude/CLAUDE.md" | head -1)"
K="$(cd "$(dirname "$0")" && pwd)"; M="$GF/RobloxLibrary/market"; mkdir -p "$M/forecasts" "$M/trends"
PY=/usr/local/bin/python3; [ -x "$PY" ] || PY=python3
echo "== roblox-analyst $(date '+%F %T')"
{ echo "# Проверка прогнозов CCU $(date +%F)"; echo; echo '```'; $PY "$K/ccu.py" forecast-check; echo '```'; } > "$M/forecasts/CHECK.md" 2>&1
$PY "$K/ccu.py" risers --min 300 --max 15000 --max-age 90 > "$M/trends/risers-$(date +%F).txt" 2>&1
find "$M/trends" -name 'risers-*.txt' -mtime +30 -delete
echo "roblox-analyst rc=$?"
