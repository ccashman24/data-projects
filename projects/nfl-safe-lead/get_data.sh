#!/bin/sh
# Download nflverse play-by-play, four seasons at a time. Skips files already here.
# Usage: sh get_data.sh [first_season] [last_season]
here=$(cd "$(dirname "$0")" && pwd)
cd "$here/data/raw" || exit 1

if [ "$1" = "--one" ]; then
    f="play_by_play_$2.parquet"
    [ -f "$f" ] && exit 0
    url="https://github.com/nflverse/nflverse-data/releases/download/pbp/$f"
    if curl -sSfL --retry 2 --max-time 180 -o "$f.part" "$url"; then
        mv "$f.part" "$f"
    else
        rm -f "$f.part"
        echo "FAILED $2" >&2
        exit 1
    fi
    exit 0
fi

seq "${1:-2010}" "${2:-2025}" | xargs -n 1 -P 4 sh "$here/get_data.sh" --one
