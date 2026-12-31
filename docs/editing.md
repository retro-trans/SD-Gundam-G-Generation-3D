# Editing and rebuilding

Use a fresh checkout and one readable Japanese cartridge image with the [supported SHA-256](../README.md). Keep the file in the repository root with a .3ds extension. Python 3.8.2 on Windows was used for the game tools. Retro Trans has its own Python environment.

## Extract

```sh
python -m pip install -r tools/requirements.txt
python -X utf8 tools/extract.py --write
python -X utf8 tools/game.py inventory --write
python -X utf8 tools/database.py --write
python -X utf8 tools/blocks.py --write
```

Extraction creates local files in work/source. The Japanese text stays there. Do not commit it. The database and block steps inventory fixed tables and groups of strings.

## Edit

Open [map 43](../work/translation/en/43.en.json) for The Fall of Nora. Preserve event keys, hashes, line counts and control codes. Keep explicit line breaks and any trailing line feeds. Use printable ASCII for event dialogue. A dialogue box has three lines of up to 256 pixels each. Narration in ev500 allows 272 pixels. For terminology, consult the [glossary](../work/glossary/terms.json). For texture lettering, preserve sprite dimensions in [the UI definitions](../work/ui_labels.json).

## Build and verify

```sh
python -X utf8 tools/game.py --write
python -X utf8 tools/font.py --write
python -X utf8 tools/check.py --write
python tools/review_status.py
python tools/simulate_font.py 0.8.0
```

Readback compares the rebuilt data with the English files. A changed line is expected to appear in the review report until reviewed. Check accuracy against the source, edit for clarity and character voice, then proofread in context. Only after reviewing a whole map, record it with a command such as `python tools/review_status.py --record 43`. Recheck the report. For a side-by-side search use `python -X utf8 tools/check.py --find Quattro`. Keep its output local.

The overlay lives in work/output/0.8.0. For a local test copy, place code.ips and the romfs directory together inside the title ID folder described in the README. Boot from a normal save and inspect the affected scene. The simulator uses the packed glyphs and the executable spacing table. The optional --compare switch requires the original local test captures.

## Packaging

Run `python tools/overlay.py` once to create the uncompressed ZIP in work/source used as the target of the release delta. The tool refuses to overwrite it. The ZIP includes reconstructed game data and must stay local. Only the delta, manifest, checksums and validation report are published.

The separate `python tools/package.py --write` command produces a local Python installer for development. It includes apply.py and the codec. It is separate from the Retro Trans release route.

