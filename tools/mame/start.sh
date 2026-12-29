#!/bin/bash
# usage: start.sh ID SECONDS - start a live session with a fresh copy of the clean save memory (new IDs only)
M="$(cd "$(dirname "$0")/../../work/emulator/mame"; pwd)"; mkdir -p "$M/live_$1"; [ -d "$M/nv_$1" ] || cp -r "$M/nv_b" "$M/nv_$1"
ID=$1 exec bash "$(dirname "$0")/run.sh" live.lua ${2:-7200} live_$1.log
