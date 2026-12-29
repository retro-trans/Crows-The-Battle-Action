# Crows: The Battle Action — translation project

An English translation of **Crows: The Battle Action for SegaSaturn** (Sega Saturn, 1997), and the tools it is built with.
It supports the original Japanese release, **T-16806G V1.001**.

## Contribute

All the text found in the game is translated, but no human has proofread it yet, and only the first three stages have been cleared in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

The parts that most need a player are listed under [Status](#status). A run on a real Saturn would help most.

## Play it

The latest release is **[v0.8.0](https://github.com/retro-trans/Crows-The-Battle-Action/releases/tag/v0.8.0)**, the first public one. It covers all
80 text pictures found in the game:

- The opening narration.
- The Japanese stage titles. The others were already in English.
- The combination builder: move names, buttons and prompts.
- The fighters' names.

Options, health bars and credits were already in English. The title logo, shop signs and graffiti stay as drawn, and voices have no subtitles.

### Apply

You need your own disc image, split into one `.bin` per track. Only track 1 is patched.

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| Sega Saturn | Japan (T-16806G V1.001) | Track 1 `.bin`, 306,670,224 bytes | `Crows-The-Battle-Action-English-v0.8.0.xdelta` |

**With Retro Trans**

1. Open [Retro Trans](https://github.com/retro-trans/retro-trans-tools) and refresh the catalog.
2. Under **Automatic**, select your original **track 1 `.bin`**, not the `.cue`, and choose **Latest**.
3. Save the result as `Crows - The Battle Action (English v0.8.0) (Track 1).bin`, in the same folder as your original track 2.
4. Unzip `Crows-The-Battle-Action-CUE-v0.8.0.zip` into that folder and open its `.cue`. It expects track 2 to be called
   `Crows - The Battle Action for SegaSaturn (Japan) (Track 2).bin`.

**By hand:** use DeltaPatcher or xdelta3, then follow steps 3 and 4:

    xdelta3 -d -s "Crows - The Battle Action for SegaSaturn (Japan) (Track 1).bin" Crows-The-Battle-Action-English-v0.8.0.xdelta "Crows - The Battle Action (English v0.8.0) (Track 1).bin"

| | Track 1 SHA-256 |
| --- | --- |
| Original | `d2121f5ca2191baa86c6750836c1137f4c7e330db112d3164e1d138228a0259f` |
| Patched | `66e7545febbe436ecb22ac2136d5ac9ae24c9ffa5555a13d7dc0596fee9332c9` |

A CHD has to be extracted to separate tracks first. A disc image with both tracks in one `.bin` will not work.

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
python tools/build.py build 0.8.0    # build the disc in work/output
python tools/verify.py 0.8.0         # read the disc back and check it
```

Without any changes this rebuilds the exact 0.8.0 disc above. [docs/debug_tools.md](docs/debug_tools.md) explains record IDs and formats.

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
