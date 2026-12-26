ACCEPTED (r8-rev-units, 2026-11-15) - no BLOCKER, no FIX; notes only

# Review of batch MA (fourteen units, Prehistoric to Classical)

Reviewer: r8-rev-units. Read: `notes_MA.md`, `_work\gen_ma.py` (table and writers), `_work\diff_out.txt`, all staged
XML, every text. My cross-batch checker: `content\r8\review\_work\r8-rev-units\units_check.py` (output `out_MA.txt`):
per unit the tech column, cost / strength / moves against the four nearest live units of the same combat class, map
categories, UnitAIs, gates, art defines (group 0 = own define), text keys, upgrade targets; per merge entry the tags it
holds and the four merge-loss tags of every live definition (core + loaded modules) it would have to restate.

Runs: `hz_validate` 0 / 0; `validate_r8` 0 / 0; `verify_ma` 0 errors; `names_r8 --batch MA` 0 clashes; my checker 0
problems (14 units, 14 merge entries, 14 art defines).

## Findings

1. **NOTE - engine.** Every unit carries `MAPCATEGORY_EARTH`, a `FormationType`, its own art define in mesh group 0
   (button), live technologies only (round 7's Signaling and Geography included), DefaultUnitAI inside UnitAIs, no
   human-only role. The 14 merge entries hold exactly `Type`, `UnitUpgrades`, `FormationType` (DEFAULT); none of the 14
   live units (nor the Megafauna merge on `UNIT_WORKER`) has one of the four other lost tags. Upgrade targets all live.
2. **NOTE - play.** Each unit sits between its line neighbours in cost and strength (table in the notes, confirmed by
   the checker's peers). The two that looked strong on first sight are in line with live precedent: Elephant Archers
   10 at x30 (Elephant Rider 8 at x17, Tower Elephant 11 at x36, one move, no defensive bonus); Corvus Galley +50
   against wooden ships at strength 7 is exactly the live Dromon Fire Ship (7, +50) and Galleass (9, +50). Road
   Builders' 200 work at 170 hammers stay below the animal workers per hammer, as the notes say.
3. **NOTE - facts.** Checked the one UNVERIFIED item: the Lachish reliefs do show the defenders throwing burning
   torches onto the Assyrian siege engines while a crewman douses the ram with a ladle of water (British Museum
   panels; descriptions at worldhistory.org "Assyrian Army Assault on Lachish" and bibleplaces.com "Siege of Lachish
   Wall Relief"). The "from my knowledge" items are standard and right: Gaugamela's fifteen elephants (Arrian 3.8.6),
   the Hydaspes 326 BC, Ashurnasirpal II's Nimrud reliefs c. 865 BC, Herodotus 1.80 on Cyrus' camels (547 BC), Livy
   37.40 on Antiochus' Arab camel riders at Magnesia, Herodotus 5.52-53 on the Royal Road, Via Appia 312 BC, Meng
   Tian's Straight Road from 212 BC (about 700-800 km), the Piazza Armerina hunt mosaic (early fourth century). Also
   spot-checked: Xenophon Anabasis 1.2.9 (Clearchus with 200 Cretan bowmen), Thucydides 2.56 and 4.100, Caesar BG 4.28,
   Strabo 15.1.52 (driver and three bowmen), the Abbott and Leopold II papyri, the Ammassalik maps (Kunit, Holm 1885,
   Nuuk). Tomb Robbers and the Flame Engine read as museum labels. ASCII only.
4. **NOTE - cross-batch edges wanted** (for the coordinator's link pass; entered in `research\coordinator\unit_links.tsv`
   when I finish the unit reviews): Road Builders (x35) -> MB's Medieval / Renaissance worker; Horse Transport (x34) and
   Corvus Galley (x35) -> an MB Medieval transport / war galley if MB has one between x45 and x52.
5. **NOTE - untested in the game**: the four rescaled models and the hero art (Pedro) on the Medjay; upgrade buttons
   from the live units. Cosmetic.
