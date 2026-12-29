# Tools and formats

Run from the project root with Python 3.11 (needs numpy, pillow, capstone; the drawing tools use the Arial, Arial Narrow Bold and Impact fonts from `C:/Windows/Fonts`).

| Command | Use |
| --- | --- |
| `tools/disc.py extract` | list and extract the disc to `work/source/disc` |
| `tools/build.py preview` | draw every English record to `work/source/render/en.png` |
| `tools/build.py build VERSION` | write the patched disc to `work/output` |
| `tools/verify.py VERSION` | compare the build with the original, per record and sector |
| `tools/run_game_lz.py VERSION FILE` | run the game's own unpacker on a `.CMP` |
| `tools/layout.py` | compose the narration pages, Japanese and English |
| `tools/render_screens.py cmp / op / maps / eye / dat2 PREFIX` | render original artwork |
| `tools/render_chars.py NAME...` | render a `*_C.BIN` set |
| `tools/disasm.py ADDR LEN` | SH-2 disassembly with literal values |
| `tools/strip_jp.py` | check translation files before a commit |

A record ID such as `BUILD/12` is file and texture index. `work/ui/elements.json` maps it to offset, size and screen position.

## Formats
- Bank `.BIN`: u32 count, u32 offsets, then `code, w, h`; `7070` = 16 colours + 4bpp, `5050` = 256 colours + 8bpp.
- `.CMP`: little-endian packed size, LZSS, 4 KiB ring from 0xFEE, match length 3-18.
- `*_C.BIN`: header of 8 u32, `w, h, mode` table, 4bpp pixels, palette.
- `.DAT` / `.S2D`: 8bpp cells, two-word map of 16x16 characters, 256 colours.

## Addresses (`0SL.BIN` loads at 06004000)
| Address | Meaning |
| --- | --- |
| 06004234 | load file to address |
| 060366f4 / 060367ec | LZSS unpack / wrapper that reads the size |
| 06074094, 0607432c | opening textures: size and VRAM table, source list |
| 06074030 | narration positions (x + 40, y) |
| 060758f4, 06075964 | eyecatch textures: size and VRAM table, source list |
| 0609086c | stage number used by the stage-title screen |
| 06089f20 | player-select slot: 0 Kunou, 1 Harumichi, 2 Rindaman, 3 Bitoh |
| 060a0020 + 0x160*n | fighter records (0 = 1P, 1 = 2P): +0 flags, +4 X, +0xC depth, +0xAA health |

## Emulator (MAME, no window, no sound)
`tools/mame/run.sh` needs MAME 0.289 or later; set `MAME_DIR` to its folder. Working files live in `work/emulator/mame` (git-ignored): `roms/saturnjp/sega_101.bin` is the BIOS, `nv_ID` the save memory.

    ID=test PLAN="960:A,2300:Start" SHOTS="1200-3000/120" bash tools/mame/run.sh drive.lua 60 test.log

- `ID` names the run, so several can run at once. Copy `nv_b` to `nv_ID` first: its clock is already set.
- `PLAN` is `frame:Button[:hold]`; `SHOTS` is `from-to/step`; `POKE` is `address=byte@from-to` in hex.
- `CUE` selects another disc. `dump.lua` with `DUMP=frame,...` also saves work RAM.
- `tools/contact.py DIR OUT COLUMNS` puts the snapshots on one sheet.
- `start.sh ID` and `live.py ID "tap Start 60; shot"` control a running session step by step.
- `auto.lua` plays unattended with the bot (`bot.lua`) from frame `BOT`. The bot reads positions and health but only presses buttons.
- From a set clock: 960 A starts the game, 2300 Start skips the opening, 2600 and 3000 Start pick 1P, and player select accepts input from about 3400.

## Not built yet
Savestates (MAME does not support them for Saturn), hot reload and scene preview from `debug_tools_guide.md`.
