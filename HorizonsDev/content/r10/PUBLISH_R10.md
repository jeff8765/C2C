# Publishing the catalogue with round 10 "Strata" (2026-11-17)

Round 10 lives in the catalogue's builder, `HorizonsDev\catalog` (`HZ\catalog`), as rounds 7-9. Checks:
`HZ\catalog\CHECK_R10.md` (ALL PASS), written by `HZ\catalog\check_r10.py`. Round 10 was installed and verified at
2026-11-17 15:15:47 (`R10\STAGE5_INSTALLED.txt`); the page is built from the INSTALLED game.

## History of the link

* Version 2 (2026-11-17 15:30): the Strata tab, every line of round 10 worded from the files; two new sheets
  (img/ig/3.webp, img/bt/0.webp). `assemble_page.py --mark-published` was run after it. 53 files (listing:
  `HZ\catalog\target_VpwSQ_files_v2.txt`).
* Next (this build): the game's own help text of round 10 merged (`merge_dump_r10.py`), shown on the Strata tab and in
  round 10's Tiles boxes; the option box in the game's words; the status line without the "worded from its files" note.

## What to publish now (to https://claude.ai/artifact/VpwSQRfwRrvruXjEsBQML6, version 2 as listed 2026-11-17)

**The page only.** `file_path` = `HZ\catalog\horizons-catalogue.installed.html` (8,017,766 bytes, sha256
dce4200b5f62cfdf...): "Round 10 installed 17 November 2026"; identical to `HZ\catalog\horizons-catalogue.html` as built.
(`horizons-catalogue.pending.html`, 8,017,752 bytes, differs in the round-10 status line only.)

**Supporting files: none.** All 52 picture files the page uses are published byte for byte (checked against
`published.sha256`, marked after version 2); nothing is removed. `HZ\catalog\publish\call_r10.json` holds url, file_path,
root (`HZ\catalog\site`) and an empty `files` map; `publish\summary_r10.txt` the plan against the v2 listing. Afterwards
the artifact still holds 53 files (36.9 MB).

After publishing: `python HZ\catalog\assemble_page.py --mark-published`.

## Rebuild (in `HZ\catalog`, in this order; one heavy process at a time)

    python merge_dump_r10.py                       # 0. help_dump_r10.tsv from bench\out\r10_dump\help_dump_more_r10.tsv (the
                                                   #    installed game's help text: 87 improvements, 93 builds, the option);
                                                   #    help_dump.tsv / help_dump_more.tsv stay as published (rounds 1-9)
    python build_data.py "<mod root>" --installed "16 November 2026" --r10-installed "17 November 2026"
                                                   # 1. data.json, images.json, r10_findings.txt, r10_game_vs_files.txt
                                                   #    (about 45 s). Before an install: --r9-final --r10-staged.
    python build_images.py "<mod root>\HorizonsDev\art\prod" --keep=images.json.before-r10.bak
                                                   # 2. img/ig/3 and img/bt/0 (same bytes as published)
    python splice_r10.py                           # 3. r10_views.js into template.html
    python assemble_page.py                        # 4. horizons-catalogue.html, page.js, files.json
    python variant_r10.py "17 November 2026"       # 5. horizons-catalogue.pending.html and .installed.html
    python publish_plan_r10.py                     # 6. publish\call_r10.json, publish\summary_r10.txt (v2 listing)
    python check_r10.py                            # 7. CHECK_R10.md
    python render_r10.py desktop 1280 9800         # 8. optional renders; render_note_r10.md
    python render_r10.py phone 390 16500

## What changed in HZ\catalog (each changed file has a `.before-r10.bak`)

* New: `build_r10.py` (round 10's reader, and since the dump: the game's help text per improvement and build, resource
  characters named from the files, every number and rule of that text compared with the files), `r10_views.js` +
  `splice_r10.py`, `merge_dump_r10.py` (+ `help_dump_r10.tsv`, `help_dump_r10_merge.log`), `strip_r10.py`,
  `check_r10.py`, `variant_r10.py`, `render_r10.py`, `publish_plan_r10.py`, `render_note_r10.md`,
  `target_VpwSQ_files_v1.txt`, `target_VpwSQ_files_v2.txt`, `r10_buttons\`, `data_published_r9.json`.
* `build_data.py`: batches of round 10, `--r10-staged`, `--r10-installed`, round 10's file names and merge kinds, the
  shared readers leave G? improvements / builds / worker merges to build_r10.py, guide group GK, round-10 hints on one
  paragraph, picture kind `button`. `build_images.py`: kind `button`. `dryrun.js`: the Strata tab and the round-10
  switch. `template.html`: through splice_r10.py (status line: "round 10 included" or the count pending).
* Rounds 1-9: the data without round 10 equals the data of the round-9 page in every key; 216 view renders identical.

## Findings about the game (CHECK_R10.md section 8)

* Upgrade times: the game prints the files' iUpgradeTime x 1.05, rounded down, for all 11 complementaries that upgrade
  (game at GAMESPEED_NORMAL): Solar Panels, Sea Mill, Tide Mill 20 -> 21, Hedgerows 25 -> 26, Photovoltaic Park 30 -> 31;
  the others round back to their own figure. The page shows the game's number.
* Name: the game calls IMPROVEMENT_MODERN_WINDMILL "Wind Turbine"; the builder's text lookup gave "Modern Windmill". The
  page uses the game's name.
* Every other compared item agrees (pillage gold, upgrade targets, distances, defence, vision, culture, health, land use
  carried and refused, pollution, river / flatland / peak / fresh-water / irrigation / bombard rules).
* The game's help texts carry no yields; the yields on the page are read from the files. 92 of 93 build help texts are
  empty. No plot hover text was dumped (no Python call for it in this DLL).

## Published 2026-11-17 evening: version 3 (the game's help text merged)

Published by the main session to the same link as version 3: `horizons-catalogue.installed.html` (8,017,766 bytes), the page alone, no supporting file changed. `assemble_page.py --mark-published` was run after it.
