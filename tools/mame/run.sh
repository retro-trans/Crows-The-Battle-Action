#!/bin/bash
# usage: run.sh LUA SECONDS LOG [extra args] - silent, windowless MAME kept inside work/emulator/mame
cd "$(dirname "$0")/../../work/emulator/mame"; R="$(cd ../../..; pwd -W)"
CUE="${CUE:-$R/work/output/Crows - The Battle Action (English v0.8.0).cue}"
L=$1; S=$2; G=$3; shift 3; I=${ID:-main}; mkdir -p nv_$I snap_$I
M="${MAME_DIR:-/d/Tools/MAME}"; W="$(cd "$M"; pwd -W)"
exec "$M/mame.exe" saturnjp -bios 101 -cdrom "$CUE" -rompath roms -homepath . -cfg_directory cfg_$I -nvram_directory nv_$I -snapshot_directory snap_$I -inipath . -pluginspath "$W/plugins" -hashpath "$W/hash" \
 -video none -sound none -nothrottle -skip_gameinfo -seconds_to_run $S -autoboot_delay 0 -autoboot_script "$R/tools/mame/$L" "$@" > $G 2>&1
