# Text coverage (v0.8.0)

The game has no encoded script and no text renderer. Everything the player reads is pre-drawn.

| Source | Contents | Status |
| --- | --- | --- |
| `SPRDAT.CMP` 0-23 | opening narration | translated (24) |
| `SPR_EYE.CMP` 1-3 | stage titles | translated (3); 0 and 4 are already English |
| `BUILD.BIN` | names, 30 move plates, 4 icons, buttons, prompts | translated (49) |
| `CHARSLCT.BIN` 8-11 | names | translated (4) |
| `CFG.BIN`, `END.BIN`, `EFFCT_C.BIN` | options, credits, HUD | already English |
| `BGCEL.CMP`, `EYE_BG*`, `DEMO*`, `END*.S2D`, `C_SERBG*`, `LOG_*` | artwork | no translatable UI text |
| 43 `*_C.BIN` sets | characters, doors, effects | no UI text |

## Kept in Japanese on purpose
- Title logo (`TITLE.DAT`, `SPRDAT` 79, `OPTI_BG0.S2D`): series logo, already contains the word CROWS.
- Shop signs, graffiti and posters in stage art, the player-select wall and `DEMO02`: scenery.
- `CRWS_ABS.TXT`, `CRWS_BIB.TXT`: ISO metadata; no reference to either name was found among the strings listed from the program.
- Voices and other audio: not subtitled, not reviewed.

## Verification
| Check | Result |
| --- | --- |
| Text records inserted | 80 / 80 |
| Bytes changed outside those records | 0 |
| Sector EDC/ECC on the 104 changed sectors | valid |
| Game's own unpack routine on both rebuilt `.CMP` files | output correct |
| xdelta applied to a clean track 1 | identical to the build |
| Emulator playtest (MAME 0.289, silent) | 78 / 80 records seen in game, no defects found |
| Real hardware | **not tested** |

## Open review points
- Rindaman, Ryushin and Bitoh match the health-bar names in the original game. The family name reading Kunou is still provisional.
- One translator did all three review passes; no independent review has been made.

## Hardware notes
File sizes, disc layout, program code, VRAM layout and sprite sizes are unchanged. Only pixels differ. No known hardware risk, but it has not been run on real hardware.

## Playtest coverage (separate from text coverage)
Full details and gallery: `work/playtests/crows-20261229/report.md`. Earlier images: `work/ui/playtest_v0.1.0/`.

- Stages 1-3 cleared by normal play on 0.1.2, the same disc as 0.8.0, and the stage 4 title reached. All three translated stage titles were seen this way.
- Seen in game: 78 of 80 records. `BUILD` 7 PUNCH and 8 KICK are in no move list seen and may be unused.
- Bitoh is still locked after stage 3, so that fighter's screens were checked with a debug poke.
- Open: B03, a boss lock-up in stage 1 that also happens on the original disc.
- Not tested: stages 4-5, ending, longer 2P play, saving, real hardware.
