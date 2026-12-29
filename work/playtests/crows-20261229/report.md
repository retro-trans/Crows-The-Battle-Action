# Playtest report: Crows - The Battle Action (Saturn, English), 2026-12-29

- **Final build:** 0.1.2 (released unchanged as 0.8.0), track 1 SHA-1 `0c1707757cd55684802a38034ac0f8c779cc0bc3`. Menus were first explored on 0.1.0 (`f00b64dc`); 0.1.1 (`17b5026c`) was an intermediate fix.
- **Emulator:** MAME 0.289 `saturnjp`, no window, no sound. BIOS matches overseas v1.01a. CD-block ROM is a blank placeholder. MAME rates this driver "preliminary" and has no savestates for it.
- **Play:** a bot (`tools/mame/bot.lua`) reads positions and health and only presses buttons. EASY level, continues used. The only memory edits were the Bitoh and Kunou checks marked "Debug poke".
- **Launch:** `ID=ha2 BOT=6500 PLAN=... bash tools/mame/run.sh auto.lua 2400 auto_ha2.log` (see `docs/debug_tools.md`).
- **Default controls:** A punch, B kick, C jump, X escape, Y taunt, Z guard, L and R combos, Start pause.

## Stages cleared by normal play
| Stage | Title | Fighter | Rounds |
| --- | --- | --- | --- |
| 1 | TATTOO | Harumichi | 4, one continue |
| 2 | LONELY JOKER | Harumichi | 5 |
| 3 | HOUSEN'S SKINHEAD ARMY | Kunou | 5, continues used |
| 4 | ON THE MOVE! SNAKE HEADS! | Rindaman | title and eyecatch only, then stopped |

## Bugs
| ID | Problem | Status |
| --- | --- | --- |
| B01 | Labels said LINDAMAN, health bar says RINDAMAN | fixed in 0.1.1, verified on 0.1.1 and 0.1.2 |
| B02 | Labels said BITOU, health bar says BITOH | fixed in 0.1.2, verified |
| B03 | Stage 1 boss leaves the screen after a continue; timer freezes and the round never ends (Rindaman) | **open, not caused by the patch:** the original disc gives identical states in all 97 log rows with the same inputs. Original-game bug or MAME fault, not determined. Harumichi continued in the same fight without it. Next: try real hardware or another emulator |

Changed for the fixes: `work/translation/en/ui.en.json` (4 labels) and the glossary.

## Menu checklist
| Path | State |
| --- | --- |
| Opening, title, main menu | visited |
| OPTION: level NORMAL/HARD/EASY, BGM, exit | visited |
| KEY-CONFIG: view, exit | visited; reassigning a button and DEFAULT not tried |
| 1P and 2P select, 2P builder, start of 2P play | visited |
| Builder: all buttons and all 4 prompts | visited (0.1.0, `work/ui/playtest_v0.1.0`) |
| Pause, continue, GAME OVER, ROUND CLEAR, STAGE CLEAR | visited |
| Kunou | unlocked by clearing stage 2 |
| Bitoh | still locked after stage 3; screens seen by debug poke only |
| Stage 1 round 3, both routes | visited |
| Pictures after stages 1-3 | 1 seen fully, 2 and 3 only while fading; no text needing translation seen |

## Not tested
Stages 4 and 5, the ending and credits, 2P beyond the first screen of stage 1, NORMAL and HARD past stage 1, saving, real hardware.
