# Batch FD - notes (r13-fd, 2026-12-05)

Round 13 "Deep Time", Act I "The Thaw". Everything staged is written by `_work\gen_fd.py` (`--check` = self-check,
writes nothing). Never hand-edit the staged XML.

## What was built

- 24 stories, four per state T0-T5 (ranks 0-3; 23 `during`, T5 rank 3 "The last mammoths" `after`), 50 choices,
  pure XML on KE's pattern: iWeight -1, `PythonCanDo canDoHzDeepTimeStory` (DT), bPickCity, no plot, no terrain or
  feature lists, no technology prerequisite, ObsoleteTechs TECH_CLASSICAL_LIFESTYLE. Choices: gold 30+15 (T0-T2) or
  35+20 (T3-T5), culture 60 / 80, or one free specialist (Priest, Artist, Scientist, Engineer); every story has a
  free choice; nothing is destroyed. Popup bodies 97-110 words; each names the real place in the telling and the
  player's city once, at the end.
- 8 World Wonders + 2 National Wonders (table: `_work\table_FD.tsv`), all Prehistoric, cost = house rule at the
  cost column, value by `tools\wonder_rebalance.py` (imported read-only):

  | wonder | tech (col) | iCost | x median |
  |---|---|---|---|
  | Ohalo II | Gathering (2) | 90 | 1.15 |
  | Xianren Cave | Cooking (5) | 180 | 1.07 |
  | Chauvet Cave | Natural Pigments (6) | 210 | 1.03 |
  | Mammoth-Bone Huts of Mezhyrich | Bone Working (8) | 270 | 1.10 |
  | Sungir Burials | Bead Making (10) | 336 | 1.01 |
  | Shigir Idol | Woodworking (11) | 372 | 1.02 |
  | Cave of Swimmers | Pictographs (12) | 408 | 1.04 |
  | Star Carr | Ritual Masks (14) | 480 | 1.02 |
  | NW Yana Rhinoceros Horn Site | Sewing (7) | 80 | 2.04 |
  | NW Cantre'r Gwaelod | Oral Tradition (3) | 40 | 2.10 |

- `stories_FD.tsv` (trigger state phase rank, for DT's pacer), `_work\markers_for_DT.tsv`, `art_FD.tsv` (also in
  `_work`): 20 wonder rows (icon 64x64 + splash 720x480) and 24 event pictures (256x256, ids `hz_fd_<name>`, the
  path in EventArt is `Art/Event_Images/Horizons/hz_fd_<name>.dds`). No portraits, no text in any picture.
- `_work\stories_table_FD.tsv` (every story with choices, words, sources and the source facts), `factcheck_FD.md`.

## How the Act I gate holds (rule 14, cut-off column 34)

- Wonders: every FD BuildingInfo names BUILDING_HZ_MARK_ICE_AGE in PrereqInCityBuildings. DT creates the marker
  (iCost -1, never buildable) and grants it only in a game whose record says the map was made glacial (DECISIONS_R13
  11). In the running game no city has it, so none of the ten can be built.
- Stories: iWeight -1 means the trigger only fires through its PythonCanDo; `canDoHzDeepTimeStory` (DT) checks the
  story's state / phase / rank from stories_FD.tsv, and Act I states T0-T5 only exist in an Ice Age game.
- validate_r13 confirms: "R13-ICE / R13-STORY 34 cut-off lines not counted: FD entries gated by the Ice Age marker,
  triggers gated by a DT hook".

## Deviations

- Cantre'r Gwaelod names BOTH markers (ICE_AGE and DROWNED_LAND; PrereqInCityBuildings is an AND list). The brief
  says "gated on DROWNED_LAND"; validate_r13 R13-ICE demands the Ice Age marker on every FD buildable. Both are
  granted together in practice (DROWNED_LAND is only granted in Ice Age games), so play is unchanged.
- Zhokhov sled dogs (the brief's idea for a National Wonder) replaced by the Yana Rhinoceros Horn Site: Zhokhov is
  already told in the live pedia of TECH_HZ_SLEDGES and the core has a Sled Dog Trainer.
- Colinda point dropped (DT's Shelf Plain pedia tells it); Tassili left to YA (its src holds Tassili and the African
  humid period; note for the coordinator: the green Sahara is touched here by Gobero, Megachad and the Cave of
  Swimmers - YA should not re-tell those three); Jomon transgression dropped (no usable source). Dolni Vestonice is
  taken (pack WW, column 14).
- Ohalo II (90) and Cantre'r Gwaelod (40) are cheap because their technologies sit at columns 2 and 3; the house
  rule is applied as written. They are small in effect too (value ratio 1.15 / 2.10).
- Story ranks 0-3 only (DT allows 0-5): four stories per state, as the brief asks.

## Validator and checks

- `python tools\validate_r13.py staging\FD`: ERRORS 0, WARNINGS 0 (output `_work\validate_out.txt`).
  Two complaints were raised by the first runs and cleared: R13-ICE on Cantre'r Gwaelod (fixed as above) and the
  R11-CUT that followed from it. validate_r12 is not the right tool for round 13 (59 R11-CUT errors on triggers
  without a technology, which round 13 gates through DT's hook instead).
- `python tools\names_r13.py --batch FD`: 0 clashes (`_work\names_out.txt`); near matches are word fragments only
  (Halo, Idol, Mammoth). EVENTTRIGGER_HZ_DG_MAMMOTH (live, the modern Mammoth Steppe Reserve) is a different subject
  from T5 "The last mammoths" (Wrangel Island, 4,000 years ago).
- `gen_fd.py` self-check: every Type exists (live, decided or ours), all 138 text keys new against the live game
  and other staged batches, ASCII, no percent sign or markup characters, word ranges, envelope, distinct choice
  kinds, source file present for every item.

## UNVERIFIED

- Sources are English Wikipedia extracts only (fetched 2026-12-05); no primary paper was read. Figures are given as
  the pages give them, rounded and hedged ("about", "some").
- "Sungir ... probably in a warm spell" rests on the page's pollen statement (interstadial GI 5).
- Not seen in game: popup layout, button text length in the event screen, the wonder Help line in the city screen.
- Art defines (ART_DEF_BUILDING_HZ_*, ART_DEF_MOVIE_HZ_*) are left to the art tools, as KB did in round 12.
- DT's hook name and marker Types are taken from DT's staging (`gen_dt.py`, `HzDeepTime.py`) as of today; if DT
  renames them, change the constants HOOK / ICE / DROWNED in gen_fd.py and re-run.
