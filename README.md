# SD Gundam G Generation 3D — translation project

An English fan translation of the Japanese Nintendo 3DS cartridge **SD Gundam G Generation 3D** (CTR-P-AGJJ, title ID `0004000000071A00`). The patch adds English dialogue, menus, unit and pilot information, mission objectives and credits.

## Contribute

Help proofread character voices, check optional Break Trigger scenes or test on real hardware. Join the [Retro translation Discord](https://discord.gg/nZBZfTDfCP) or [open an issue](https://github.com/retro-trans/SD-Gundam-G-Generation-3D/issues). Please include the stage, turn, action, patch version and a screenshot. Keep game files out of reports.

## Play it

[Download English v0.8.0](https://github.com/retro-trans/SD-Gundam-G-Generation-3D/releases/tag/v0.8.0). This first release builds a ZIP of mod files from your own cartridge image. The image stays unchanged.

### Apply

| Platform | Edition | Required input | Full patch |
| --- | --- | --- | --- |
| Nintendo 3DS | Japan, CTR-P-AGJJ | Readable, unmodified `.3ds`, NCCH version 2, 1,073,741,824 bytes | [GG3D-English-v0.8.0.xdelta](https://github.com/retro-trans/SD-Gundam-G-Generation-3D/releases/download/v0.8.0/GG3D-English-v0.8.0.xdelta) |

Source SHA-256 is `ab02381246969198c6f6bcc44b2d7d862f364eca803c4342d0cc81c4bd00a933`. Other images, updates and DLC are outside the tested scope.

1. Open [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest) and refresh the catalog in **Automatic**. Browse to your original image, select **Latest** and choose a new output ZIP. Click **Patch**.
2. Extract the ZIP. It contains a folder named `0004000000071A00` with `code.ips` and `romfs/data.cpk`. Keep both files together.
3. Close the game and back up your saves. For Azahar, copy the title folder into `load/mods/` in your user directory. For Luma3DS, copy it into `luma/titles/` on the SD card and enable game patching. Hardware testing is still needed.
4. Start the original game. To revert, remove the installed translation folder. Avoid combining it with other mods for this title.

For manual installation, use **Apply xdelta** in Retro Trans or run xdelta3 and continue from step 2.

```sh
xdelta3 -d -s "game.3ds" GG3D-English-v0.8.0.xdelta GG3D-English.zip
```

[Release checksums](https://github.com/retro-trans/SD-Gundam-G-Generation-3D/releases/download/v0.8.0/SHA256SUMS.txt) cover the downloads. The [build manifest](https://github.com/retro-trans/SD-Gundam-G-Generation-3D/releases/download/v0.8.0/BUILD-MANIFEST.json) identifies the input and output. Existing in-game saves loaded during emulator testing. Keep a backup and avoid using save states across patch versions.

## Check the translation

After a [local build](docs/editing.md), run `python tools/review_status.py` to see which dialogue records changed since review and which differ from the built patch. Run `python tools/simulate_font.py 0.8.0` to inspect the packed font and preview dialogue in `work/ui/fusion19/simulation.png`.

## Translate it

Follow the [editing guide](docs/editing.md) to extract your image, edit the English JSON, rebuild the overlay and verify the text. Start with a short line from a stage you can replay.

## What is here

| Path | Purpose |
| --- | --- |
| [English text](work/translation/en) | Map dialogue, database text, prompts and credits |
| [Glossary](work/glossary/terms.json) | Names and terminology |
| [UI labels](work/ui_labels.json) | Text and texture coordinates |
| [Tools](tools) | Extraction, insertion, font rendering, packaging and checks |
| [Review notes](docs/editorial.md) | Translation decisions by scene |

## Using these tools

Use Python 3.8 with the [pinned packages](tools/requirements.txt) and keep assertions enabled. Run commands from the project root. Building requires local disk space for extracted and rebuilt game data. Players only need a patcher.

## Do not sell this

You must supply your own copy of the game. Noncommercial forks and further translations with credit are welcome. The original tools use PolyForm Noncommercial 1.0.0 and the translation uses CC BY-NC 4.0. See [license and attribution](LICENSE.md). Do not distribute the reconstructed overlay or game image.

## Credits

- **pow** — project lead.
- OpenAI Codex assisted with translation, editorial review, tool development and testing.
- [Fusion Pixel](https://github.com/TakWolf/fusion-pixel-font) by TakWolf and contributors supplies the proportional 12 px Latin font. See the [font license](tools/fusion12/OFL.txt).
- [Azahar](https://github.com/azahar-emu/azahar) for emulator testing, [Retro Trans](https://github.com/retro-trans/retro-trans-tools) and [xdelta](https://github.com/jmacd/xdelta) for patching.

## Status

All 2,576 identified campaign records across 43 maps passed readback and review checks, including two intentional spacing records. The build also checks 244 executable text entries and 1,412 texture regions. These counts do not establish full human proofreading or complete gameplay coverage.

Testing included three assisted stage clears, deliberate defeat, recovery, save and load, and unassisted UI checks. The full campaign, physical card recognition and hardware remain unverified. Some original logos and artwork retain Japanese. See the [changelog](CHANGELOG.md).
