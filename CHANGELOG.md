# 0.1.0 — 2026-12-30

First local English preview. English was inferred from the repository instructions.

- Added read-only cartridge extraction, CPK table inspection, CRILAYLA compression and decompression, script and database rebuilding, record lookup, and clean-image patch verification.
- Added proportional ASCII spacing for dialogue, narration and font16a UI labels. Rebuilt eight UI texture sheets.
- Inserted 361 dialogue and narration records across map folders 43, 44, 45, 49, 52 and 53. Preserved two spacing records. Updated branch targets for recognized conditional jumps and generator-count events.
- Inserted 4,648 database fields, including name variants, placeholders for empty slots, weapons, units, warships, abilities, stage objectives, controls, rewards, missions and guidance. Added 152 operator prompts, 29 executable messages and 84 texture labels.
- Verified a clean patch application, fresh headless boot, opening dialogue, deployment, mission conditions, ship commands, control help, movement selection, save and fresh-boot reload. See docs/status.md for the outstanding work. No GitHub release.


## 0.1.1

- Added English event text on maps 01, 02, 04, 06 and 08 through 17. Updated the rebuild, check, test and packaging scripts for this version. Added dialogue wrapping and exact-match reuse.
- Completed a first pass on all 2576 recognized script records including 12 recovered with alternate terminators and two preserved separators. Kept internal counter IDs unchanged.
- Added 1092 map combat messages, 400 more operator lines and 134 ability and damage descriptions. All 216 navigation entries retained. Excluded unreviewed local gallery drafts.
- Checked decompression and readback, widths for event messages, a clean-image patch run and restoration of the prior ZIP via xdelta. No release.

## 0.1.2

- Updated battle, gallery, configuration, formation, deployment, results and stage selection sheets. Expanded in-place text for AR, SD, music titles, lists and rewards. Added a minimum coverage regression test.

- Added the ship profiles and seven character profiles. Verified clean installation, headless boot, loading and combat controls.

## 0.1.3

- Completed the first pass on all 281 nonempty unit profiles. Added completeness and decompressed size checks. Verified archive readback, clean patch application, save load and phase confirmation.
- Added all 278 character profiles, checked draft IDs, read back built data, and aligned Turn A names with the official cast page. Added a cached profile viewer.

## 0.1.4

- Added ETC1 decoding for save graphics. Began stage and battle graphics.
- Added all 43 route titles and opening title graphics, 48 save labels, battle actions, 13 tutorial pages and map status labels. Added RGB565 and RGBA8 round-trip checks. Checked label margins and revised tutorial examples.

- Verified the portable patch and replayed map and combat controls in Azahar. Shortened the weapon hint and adjusted narrow status labels after the replay.

## 0.1.5
- Added terrain database support and sprite rectangle extraction for small UI text.
- Added Spirit icons, gallery and sort titles, home and list menus, AR and QR graphics, 72 executable labels, battle report and combat effects. Shortened the combat weapon prompt for the visible left panel.

- Verified installation and playback through the weapon hint and battle animation.

## 0.1.6

- Added English credit roles, character names and series headings while retaining original staff and cast name spellings.

- Verified clean application, first G Break, save and reload on a disposable profile.

## 0.1.7

- Repaired percentage formatting in 83 display lines. Added a build guard, raised contrast and aligned small Spirit abbreviations. Clean application and live Focus and Guts checks passed.

## 0.1.8

- Translated 1288 gallery fields, removed four Japanese stat suffixes, corrected Awakening and revised 12 lines of The Fall of Nora. Verified the clean overlay and all three types of profile in play.

## 0.1.9

- Reviewed scripts 44 to 46, fixed two overwide lines, separated results heading from glow, fixed formation edges and added explicit retention checks. Verified the White Wolf transition and clean application.

## 0.1.10

- Translated the deployment badge on 43 banners, aligned the support tutorial with Aid icons, and reviewed White Wolf. Clean installation, White Wolf deployment and tutorial verified.

## 0.1.11

- Applied proportional spacing to battle names. Verified Genoace Custom and Gafran [MS] on opposing sides and tested a clean install.

## 0.1.12

- Corrected Analyze, menu headings, training costs and stat labels. Reviewed maps 47, 48, 50, 51 and 53. Guarded final line feeds and verified clean installation.

## 0.1.13

- Completed campaign editorial review. Added script fingerprints, checked all 43 unmatched percent markers, verified the normal White Wolf route and the opening of map 53 via separate QA routing. Clean installation and delta restoration passed.

## 0.1.14

- Translated the startup notice, fixed English credit spacing and a deployment graphic, and revised six operators’ prompts. Added texture comparisons and checks for joined dialogue in the finale. Verified a clean installation, the previous ZIP restoration and local emulator routes.

## 0.1.15

- Adjusted the Spirit panel to avoid cursor overlap and shortened the ship roster heading. Verified both in fresh boots. See the playtest gallery for B01 and B02.

## 0.1.16

- Translated Sell and Analyze, shortened reader prompts and added width checks. Verified unit and parts sale prompts, AR pages and QR prompts in Azahar.

## 0.1.17

- Reordered the remaining-turn counter. Verified turns 1 and 2 of The Day the World Ends on the map and in movement range.

## 0.1.18

- Translated the inactive Utility and Display commands, cleaned Ship and Spirits headings and shortened the Analyze price label to Cost. Replayed all eight fixes on unassisted 0.1.18.

## 0.1.19

- Switched the English dialogue, credit glyphs and translated UI labels to Fusion Pixel. Added license notices, a native-size simulation and three in-game foreground comparisons. All three matched.

## 0.1.20-preview (local font trial)

- Tested larger Fusion Pixel lettering on Quattro’s retreat in The Fall of Nora. The three lines measured 198, 176 and 221 px. See work/ui/quattro20/quattro.png and live/session.log. This isolated preview uses the shared Latin font and test combat boosts. It is unsuitable for installation. The 0.1.19 output remains unchanged.

## 0.8.0

- First public English patch for the Japanese Nintendo 3DS cartridge CTR-P-AGJJ. Retro Trans Automatic and manual xdelta3 both produce the same overlay ZIP.
- Retains the original 12 px Fusion Pixel font and verified 0.1.19 game files. The larger lettering trial and test-only combat adjustments are excluded.
