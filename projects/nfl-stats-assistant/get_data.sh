#!/bin/sh
# Download what build_db.py needs: nflverse play-by-play (shared with nfl-safe-lead) and the player list.
here=$(cd "$(dirname "$0")" && pwd)
sh "$here/../nfl-safe-lead/get_data.sh" || exit 1
mkdir -p "$here/data/raw"
f="$here/data/raw/players.parquet"
[ -f "$f" ] && exit 0
curl -sSfL --retry 2 --max-time 180 -o "$f.part" \
    https://github.com/nflverse/nflverse-data/releases/download/players/players.parquet && mv "$f.part" "$f"
