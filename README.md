# Crows: The Battle Action — translation project

An English translation of **Crows: The Battle Action for SegaSaturn** (Sega Saturn, 1997), and the tools it is built with.
It supports the original Japanese release, **T-16806G V1.001**.

## Contribute

All the text found in the game is translated, but no human has proofread it yet, and only the first three stages have been cleared in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

The parts that most need a player are listed under [Status](#status). A run on a real Saturn would help most.

## Play it

**No patch has been published yet.** Version 0.1.2 is built and in testing. When it is released, the download will be on the
[Releases](https://github.com/retro-trans/Crows-The-Battle-Action/releases) page. Until then you can [build it](#translate-it) from your own disc.

Version 0.1.2 covers all 80 text pictures found in the game:

- The opening narration.
- The Japanese stage titles. The others were already in English.
- The combination builder: move names, buttons and prompts.
- The fighters' names.

Options, health bars and credits were already in English. The title logo, shop signs and graffiti stay as drawn, and voices have no subtitles.

### Apply

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| Sega Saturn | Original (T-16806G V1.001) | Track 1 of the Japanese disc as a raw `.bin` (2352 bytes per sector) | `Crows - The Battle Action (English v0.1.2).xdelta` (not published yet) |

Only track 1 changes. It must match these values:

| | |
| --- | --- |
| Size | 306,670,224 bytes |
| SHA-1 | `3e45749ffddf4c275e9f392947d5d37731403dd1` |
| MD5 | `2d8be5f1778c89e357c7c61aead7a503` |

Use Delta Patcher, or xdelta3 on the command line:

    xdelta3 -d -s "Crows (Japan) (Track 1).bin" "Crows - The Battle Action (English v0.1.2).xdelta" "Crows (English v0.1.2) (Track 1).bin"

The result must have the SHA-1 `0c1707757cd55684802a38034ac0f8c779cc0bc3`. Copy the original `.cue`, change the track 1 file name inside it,
and keep track 2 as it is.

**Start the patched game from a cold boot.** Emulator save states from the Japanese disc keep the old graphics in memory. Saves made with the
Japanese version have not been tested.

## Check the translation

[work/translation/en/ui.en.json](work/translation/en/ui.en.json) lists every English line. With your own disc extracted (the first command
[below](#translate-it)), this draws the opening narration in Japanese and English on one sheet, `work/source/render/narration_pages.png`:

```sh
python tools/layout.py
```

The [playtest report](work/playtests/crows-20261229/report.md) has screenshots from the game.

## Translate it

The game has no text renderer: every word is a picture. The tools draw the lines in `ui.en.json` into those pictures and stop if a line does not fit.

Put these files from your own disc in this folder, with exactly these names:

- `Crows - The Battle Action for SegaSaturn (Japan).cue`
- `Crows - The Battle Action for SegaSaturn (Japan) (Track 1).bin`
- `Crows - The Battle Action for SegaSaturn (Japan) (Track 2).bin`

```sh
python tools/disc.py extract         # extract the disc
#   edit the "text" fields in work/translation/en/ui.en.json
python tools/build.py preview        # draw every record to work/source/render/en.png
python tools/build.py build 0.1.2    # build the disc in work/output
python tools/verify.py 0.1.2         # read the disc back and check it
```

Without any changes this rebuilds the exact 0.1.2 disc above. [docs/debug_tools.md](docs/debug_tools.md) explains record IDs and formats.

## What is here

| Path | Contents |
| --- | --- |
| [docs/debug_tools.md](docs/debug_tools.md) | **start here**: every tool, the file formats and useful addresses |
| [docs/coverage.md](docs/coverage.md) | what is translated, what is not, and how it was checked |
| [tools/](tools) | extraction, drawing, build and checking tools |
| [tools/mame/](tools/mame) | scripts that drive MAME for playtests |
| [work/translation/en/](work/translation/en) | the English translation |
| [work/glossary/](work/glossary) | names and terms |
| [work/ui/](work/ui) | coordinates of every text picture, and screenshots |
| [work/playtests/](work/playtests/crows-20261229/report.md) | playtest report and screenshots |
| [BASE_RULES.md](BASE_RULES.md) | general rules for a project like this |
| [CHANGELOG.md](CHANGELOG.md) | every version and what changed |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

You need Windows and Python 3.11:

```sh
pip install numpy pillow capstone
```

The tools use the Windows fonts Arial, Arial Narrow Bold and Impact. A different version of a font can change the drawn letters and the
checksum. The tools read your disc image and never change it. The patched copy goes to `work/output`.

The playtest scripts also need MAME and a Saturn BIOS of your own. You do not need them to build.

## Do not sell this

This patch is free. Do not sell it, and do not sell anything made with it: no pre-patched discs or images, no loaded memory cards or
consoles, no paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The tools are under
[PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md). The English text, docs and patches are under [CC BY-NC 4.0](LICENSE-TEXT.txt).
[LICENSE.md](LICENSE.md) says what each one covers.

It is an unofficial fan translation of a game that belongs to its owners. This repository has no disc image and no Japanese script. You need
your own copy of the game.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tools, reverse engineering and playtesting were done with Claude (Anthropic), directed by pow. The translation is
machine-produced and then edited by machine passes.

## Status

| | |
| --- | --- |
| Translation | 80 of 80 text pictures found |
| Human proofreading | not started |
| Playtesting | partial, in MAME only, by a script that presses buttons |

**Played in English:** stages 1 to 3 on EASY, and the stage 4 title. 78 of the 80 pictures have been seen in the game. The plain PUNCH and
KICK move names have not, and may be unused.

**Not played yet:** stages 4 and 5, the ending, two-player past the start of stage 1, saving, unlocking Bitoh, and anything on a real Saturn.

**Known problem:** in stage 1, after a continue, the boss can leave the screen and the round never ends. The untouched Japanese disc does the
same with the same button presses in MAME, so the patch does not cause it.

**Name to confirm:** the reading Kunou, for Ryushin Kunou.

[CHANGELOG.md](CHANGELOG.md) lists every version.
