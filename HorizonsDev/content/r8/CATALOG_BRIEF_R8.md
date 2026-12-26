# Round 8 "Crescendo" - brief for the catalogue builder

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`.

The player asked (2026-11-15): "Can you update the catalogue artifact to include all 8 rounds?" The Horizons
Catalogue is a published web page (a claude.ai Artifact, "Horizons Catalogue",
`https://claude.ai/artifact/ARRh9dVCGBKJHDo33yD6ce`) that lists every addition of the pack with its picture and its
real numbers. It covers rounds 1 to 7 today. You extend its builder in `HZ\catalog` so that it also covers round 8,
build it, check it, and hand the coordinator a page that is ready to publish. You do NOT publish (the coordinator
does, with the Artifact tool) and you never start the game.

## Read first

1. `HZ\content\r8\AGENT_RULES_R8.md`, `HZ\content\r8\DECISIONS_R8.md` (how to report: no message to `main`, end
   your turn with a final text).
2. `HZ\README.md`, the entry `catalog\` (how the page is built: `build_data.py`, `build_images.py`,
   `assemble_page.py`, `dryrun.js`, `crosscheck*.py`, `publish_plan.py`, the help dump) and `HZ\catalog\build_r7.py`
   + `crosscheck_r7.py` (how round 7 was added: follow that pattern with `build_r8.py` / `crosscheck_r8.py`).
3. `HZ\content\ROUND8_GUIDE.md` sections 1 to 3 (what round 8 is: 20 threads, five destinies, the Great Filters,
   the first-time areas) and `HZ\tools\R8_TOOLS.md` (the batches and file kinds; `HZ\final\` is the exact tree that
   is installed in the game since 15:46 today - read the round's content from `final\` or from `HZ\staging\<B>`,
   whichever the round-7 builder did).

## What the page must show for round 8

Everything a player can meet, each with its picture, its name, where it sits (technology, era) and its real effect:
the 175 new technologies in their 20 threads and six destiny / Filter groups (the round-7 tech view extended to
316); buildings, National and World Wonders (with their splash pictures); the five destinies as a section of their
own - for each its road: stations in order, what each needs, the finale, the Epilogue reward, and the four new
victories; the Great Filters (twelve crises: warning, trial, lesson); units (about 110) with their upgrade lines;
promotions and unit combats (107) in their lines; six religions; eight corporations; the Preparedness property and
its levels; three specialists; espionage missions; sixteen animals; twenty-four native cultures; improvements and
routes; projects; 48 civics incl. the new category "Purpose"; 63 stories; 53 guide pages; and the re-homed
buildings (`content\r8\tools_wip\rehome_all_r8.tsv`, rows with `accepted` = yes). Keep every earlier round as it
is. The page's own design, navigation and tone stay: respect the existing template, tokens and page script, add
tabs or sections in the same manner (the page already groups by round and kind; decide where each new kind lives so
that 8 rounds stay navigable - a round filter that works across every tab is worth having).

Numbers come from the XML that is installed, and the wording of effects from the GAME: the builder stops on a
missing or stale row of `catalog\help_dump.tsv`, which a game run writes (`ctl:dump`). The bench owner `r8-bench`
is testing round 8 in the game now and will write the dump for you: decide first what the dump must cover for the
new kinds (the round-7 dump covers buildings, technologies, civics; units, promotions, religions, corporations,
projects, improvements, specialists, missions are new - look in `HZ\bench` at how `ctl:dump` is produced and
extend it yourself if the dump code lives in the bench's Python hook; never while the game runs: ask `r8-bench`
by message when you may edit, and for the run). Send `r8-bench` ONE message with exactly what you need; it reads it
when its current test part ends. Until the dump arrives, build everything else; where the game gives no help text
for a kind, show the XML's numbers in the page's own wording and say so in your final text.

## The Artifact's limits (hard)

* The page file: at most 16 MB; no `<!DOCTYPE>`, `<html>`, `<head>`, `<body>` tags of its own (the publish step
  wraps it); a `<title>` that stays "Horizons Catalogue"; colours as tokens with light and dark values as the
  template has them; no horizontal scrolling at phone width; nothing loaded from other hosts (scripts only from
  cdnjs / jsDelivr / unpkg with exact versions; images only from the page's own published files or `data:` URIs).
* Published files beside the page: each binary at most 15 MB; **at most 511 files and 256 MB in one version; at
  most 255 files and 64 MB in one publish call.** Today the page has 454 files: one icon atlas and about 450
  single splash pictures (`catalog\files.json`, `catalog\site\img\s\*.jpg`). Round 8 adds 195 splashes and 122
  event pictures, so single files no longer fit: pack splashes and event pictures of ALL rounds into sheets (for
  example 24 per sheet, shown with CSS background position or drawn to a canvas, the full-size view included),
  and the icons into as many atlases as needed. Aim for fewer than 150 files in all. Keep picture quality as it
  is; say the total size.
* The old single files must be removed from the Artifact when the new version goes up: write the publish plan
  (`catalog\publish_plan.py` exists - extend it): the page path, the map published-path -> local file for every
  file to add or replace, the list of published paths to remove, split into calls of at most 255 files / 64 MB.

## Checks before you hand over

`node catalog\dryrun.js` (the page script runs without error on the new data, every tab renders, every picture
reference resolves to a sheet cell that exists); `crosscheck_r8.py` (every round-8 item of the installed XML is on
the page exactly once, with the numbers of the XML and, where the dump has it, the game's help text); the counts
per kind against `python HZ\tools\validate_r8.py` totals / `HZ\final`; the page at phone width and in both themes
(read the page's CSS; if you have a way to render it, look once). No fabricated numbers: an item whose data you
could not read is listed in your final text, not shown with guesses.

## Final text (at most 12 lines)

The page path and size; the number of published files and their total size; the publish plan path and how many
calls it needs; counts per kind for round 8 and the page's total; what the crosscheck and the dry run say; what
is shown without the game's help text; anything the coordinator must decide.
