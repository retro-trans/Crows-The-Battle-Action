# Changelog

## 0.8.0 - 2026-12-29 (first public release)
- Same disc, byte for byte, as the playtested 0.1.2 build, under the public version number.
- Released as an xdelta patch for track 1, with a `.cue` file.

## Repository - 2026-12-29
- Added README and noncommercial licenses. `tools/mame/run.sh` takes the MAME folder from `MAME_DIR`; the drawing tools create their output folder.

## 0.1.2 - 2026-12-29 (local test build, not released)
- Tatsuya "Bitou" is now "Bitoh" on player select and in the builder, matching the game's own health bar (B02).

## 0.1.1 - 2026-12-29 (local test build, not released)
- "Lindaman" is now "Rindaman" on player select and in the builder, matching the game's own health bar (B01).
- Tools: live MAME controller, fighter bot and unattended playthrough script.

## 0.1.0 - 2026-12-28 (local test build, not released)
- First English build. 80 pre-drawn text graphics replaced: opening narration (24), stage titles (3), combination builder (49), player-select names (4).
- Tools: disc reader, graphics codecs, LZSS re-encoder, proportional text compositor, builder, verifier, SH-2 disassembler.
- Playtested in MAME: 78 of 80 records seen in game, no defects found. Stage titles 2-4 and the two locked fighters were shown with debug pokes. Not run on real hardware.
- Tools: silent MAME driver with input plan, snapshots, memory poke and RAM dump.
