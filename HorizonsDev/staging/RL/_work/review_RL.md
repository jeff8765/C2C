# Review of batch RL (the Tongue) - r11-rev-t4, 2026-11-28, on the FINAL plan

All changes through `_work/gen_rl.py` (and two checks added to `_work/verify_rl.py`); no generated file hand-edited, no
Type or art id renamed.

## 1. Rebuild and re-check

| check | before (staged files of 05:34) | after |
|---|---|---|
| `validate_r11.py staging\RL` | ERRORS 9, WARNINGS 4 (unknown tech Interspecies Communication x2, seven prices off the plan's cost columns, 4 unreferenced tech text keys) | ERRORS 0, WARNINGS 0 |
| `names_r11.py --batch RL` | 0 clashes | 0 clashes |
| `verify_rl.py` | ERRORS 0 (on a provisional Interspecies row) | ERRORS 0, WARNINGS 0 |
| generator | `PROVISIONAL: TECH_HZ_INTERSPECIES_COMMUNICATION` | no PROVISIONAL line |

Remaining RL technologies in new-grid column order: Lexicography 45 (Classical), Standard Languages 69 (Renaissance),
Sign Languages 75 (Renaissance), Decipherment 75 (Renaissance, moved from Industrial), Constructed Languages 94
(Industrial), Machine Translation 116 (Atomic), Colony Dialects 170 (Stellar).

**Dropped: Interspecies Communication** (decision 18). Its four texts and its `techs_RL.tsv` row are gone
(`DROPPED_TECHS` in the generator). It had no space building; its two Earth buildings moved to the next earlier
thread technology, Machine Translation (Atomic), an honest home: hydrophone listening stations are of the 1950s-70s,
and the Dominica reserve's scientists apply machine learning to the codas in the hope of translating them (the
technology pedia now says so in its last sentence). Re-scaled to Atomic: Cetacean Listening Station +5 research
+2 culture, education 6 (was +8 / +4 / 10); the Reserve's bonus per station +2 research (was +3). Machine
Translation now holds the thread's fourth World Wonder (it had none). The Language rung on Interspecies Communication:
staged IE already carries its replacement rung `CIVIC_HZ_HABITAT_CREOLES` on Colony Dialects (170) - between
Telepathic (Mind Uploading 156) and Xenosemiotic (Astroanthropology 176), so the ladder position is unchanged; the
civics reviewer confirms. IE's `gen_ie.py` still names `BUILDING_HZ_CETACEAN_LISTENING_STATION` in a pairing (Type
unchanged, building now on Machine Translation 116).

Era labels: Decipherment is Renaissance now; no RL text names an era of its own technology (checked). Layout
arrows: every "grew out of", "grew up beside", "opened the way to", "leads (on) to" sentence was removed (Lexicography:
Calligraphy; Standard Languages: Encyclopedism; Decipherment: Comparative Religion, not a neighbour in the plan;
Constructed Languages: Linguistics / Telegraph / International Organizations; Machine Translation: Information
Theory / Computer Science / Universal Translator; Colony Dialects: Deep Space Colonies / Cultural Evolution /
Astroanthropology). The generated Strategy texts no longer end on "; it leads to <technology>" (`strategy_text`).
Remaining true neighbours named: Printing Press (required_by), Nationalism (required_by), Compulsory Education
(required_by), Archeology and Lithography (AND prerequisites of Decipherment), Psychiatry ("doctors of the mind",
the real arrow).

## 2. Rulings

- Re-homes (`rehome_check_r11.py --table`, final plan): School for the Deaf and Institut National de Jeunes Sourds
  Psychiatry 74 -> Sign Languages 75, SAFE-SAME, together; Rosetta Stone Archeology 71 -> Decipherment 75 (+4),
  SAFE-LATER, nothing stranded; together: nothing waits longer. ACCEPTED, rows updated; tech Strategy texts name them.
- Capstone `BUILDING_HZ_CAPSTONE_TONGUE` (Decipherment, 4th of 7): trimmed to the rule exactly - target 1.5 x 1160 x
  4.07 / 1000 = 7.08; now every Hall of Glosses and every Language Academy +1 culture = 7.2 (was 29.1: own commerce,
  Great Scientist points, education removed). `bForceNoPrereqScaling 1` right after `PrereqAmountBuildings`, as the
  installed round-8 capstone `BUILDING_HZ_CAPSTONE_BELL` (CU) has it - NOTE for the coordinator: of the 20 installed
  round-8 thread capstones only BELL carries the tag (CL's LENS and the others scale with the map); I followed
  decision 13's purpose (2 + 2 on the Giant map). FreePromoTypes kept (NA staged).
- Capstone display name: "Philological Society" is a LIVING learned society (philsoc.org.uk) and 0.87-near the live
  "Philosophical Society" -> renamed **New English Dictionary** (the dictionary's historical title, 1884-1928; the
  pedia tells the Society's work). Type unchanged (NA, LG name it by Type).
- World Wonders vs core era median: Shuowen Jiezi 9.52 / 7.97 = 1.19; Hunminjeongeum 8.22 -> 6.20 / 4.07 = 1.52
  (every Library +1 research +1 culture -> +1 culture); Esperanto Museum 7.10 / 5.63 = 1.26; Dominica Reserve 5.73 /
  5.24 = 1.09 (Atomic). No trade route in every city; the only empire-wide line on a core building is +1 culture per
  Library (mild). Foreign-trade percents are local.
- Units, 8-column rule on the new grid: Epigraphic Expedition (Decipherment 75) -> Motorcycle 87 / Long-Range Patrol
  101: 26 columns (verify_rl now checks this). Its merge edges from Adventurer (56) and Survey Party (70) add a target
  and never hide earlier. Dragomans (69) have no upgrade (obsolete at Machine Translation 116). Unit price: the
  column-median rule gave the Epigraphic Expedition 2320 (cost_levels_r8 median_unit at cost_col 60 equals its
  max_unit - a skewed column); live recon neighbours cost 285 / 400 / 450 / 630 -> 440 (clone + 10 percent),
  `UNIT_COST_OVERRIDE`, accepted by verify_rl. Neither unit is in UNITS_PLAN_R11.

## 3-4. Facts and quotations (saved report `research\factfetch\fetch_070_adb9f81bf3.md` + my own page fetches)

Quotations: Johnson, Nebrija (es.wikisource prologue), Weaver, Veditz verbatim. Darwin: identical in en.wikisource
Descent of Man ch. III (1874 ed.) - source line updated. Ventris: "the Knossos and Pylos tablets must, after all, be
written in Greek" was found printed nowhere -> REPLACED by the continuation of the same 1 July 1952 talk as Wikipedia
"Linear B" prints it: "A difficult and archaic Greek, seeing that it's five hundred years older than Homer, and written
in a rather abbreviated form, but Greek nevertheless." (Wittgenstein went with Interspecies Communication.)

Corrections: Hesychius "in the fifth century AD ... about fifty thousand" -> "in late antiquity ... more than fifty
thousand" (WRONG in the report). Behistun: the "Kurdish boy / squeezes of the Babylonian text 1847" detail was not
found -> "with the help of a local boy who could climb where he could not ... in 1847 he sent a full copy to Europe"
(both found). Dominica: 788 km2 / ship corridors / "some two hundred" not found -> "nearly eight hundred square
kilometres" (Wikipedia List of national parks of Dominica: 300 sq mi / 800 km2, AP 13 Nov 2023), rules worded
generally; project since 2005 confirmed (Wikipedia Sperm whale). Berthier: November 1834 not found (fr.wikipedia has
"6eme banquet en 1840") -> "in the 1830s"; his society founded 1838 (en.wikipedia) now named. Jeunes de langues: 18 Nov
1669 by a council decree on Colbert's report, Turkish first, Arabic and Persian later -> text says so. Esperanto: the
Nuremberg club's Volapuk past not found -> removed; Esperanto Museum's 1929 Hofburg opening not found -> "reopened in
1947 in a wing of the Hofburg" (found). OED "A to Ant" not found -> "the first part appeared in 1884". Watlington's
name not on the pages -> "a Navy engineer at a secret hydrophone station off Bermuda". Tristan da Cunha: "settled from
1816" -> families who stayed on after the garrison left in 1817 (found; first settler was 1810). Pitcairn 15 January
1790 confirmed.

## 5-7. Text rules, engine sense, art

ASCII, no percent sign, word windows (verify_rl). Living organisations: capstone renamed (above); kept "Translation
Bureau" and "Esperanto Society" as generic kinds of institution (the pedias tell the class, Canada's bureau is one
example). XML read against live neighbours: capstone tag order matches CU's BELL; `bWater` gates on both whale
buildings; space buildings under R9 caps (commerce 50/90, slots <= 1, no percent, no food). Art briefs: one-line
shape / material / colour, nine ordinary buildings of distinct silhouette; the Interspecies tech icon row went with
the tech.

## Open

- KZ (the catalogue batch) still lists "Interspecies Communication (column to come)" and the old capstone name: it
  needs its regeneration in the integration pass.
- Coordinator: bForceNoPrereqScaling on round-11 capstones follows CU's BELL, not the majority of round-8 capstones.
