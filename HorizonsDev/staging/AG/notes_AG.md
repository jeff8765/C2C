# Batch AG - the guide to round 6 "Atlas" (pages, hints, great-people names)

Generator `HZ\tools\gen_ag.py` (no arguments; `tools\assemble.py` already calls it as "round 6 guide pages"). Checker
`_work\verify_ag.py`. Inputs kept here: `_work\hints_AG.json`, `_work\gp_names_AG.tsv`. Nothing outside `staging\AG`
and `tools\gen_ag.py` is written.

    python tools\gen_ag.py                 -> 10 pages, 15 hints, 44 names
    python staging\AG\_work\verify_ag.py   -> verify_ag: 2616 checks (481 facts recomputed from the staged XML) ... all passed
    python tools\hz_validate.py staging\AG -> ERRORS: 0   WARNINGS: 0

## Output (same layout as SG)

| file | what |
|---|---|
| `Modules\Horizons\Horizons_AG_CIV4NewConceptInfos.xml` | 10 concepts `CONCEPT_HZ_ATLAS_*` |
| `Modules\Horizons\Horizons_AG_CIV4Hints.xml` | 15 hints `TXT_KEY_HZ_ATLAS_HINT_1..15` |
| `Modules\Horizons\zDepend_Horizons_AG_CIV4UnitInfos.xml` | merge entries (Type + UniqueNames + restated FormationType, exactly as PJ / SG) for 7 great-person units |
| `XML\GameText\Modules\Horizons\Horizons_AG_CIV4GameText.xml` | 79 keys: 20 page keys, 15 hints, 44 names |

## Pages (characters of the page body at the last run)

| # | key | title | chars |
|---|---|---|---|
| 1 | ATLAS_OVERVIEW | A Wider World | 1,868 |
| 2 | ATLAS_EARTH | Wonders of Nature on Earth (1 of 2): how they work, map-size share, discovery gold, landmark rule, first 14 rows | 7,443 |
| 3 | ATLAS_EARTH_2 | Wonders of Nature on Earth (2 of 2) | 7,267 |
| 4 | ATLAS_SPACE | Wonders of the Solar System (1 of 2), by body | 4,856 |
| 5 | ATLAS_SPACE_2 | Wonders of the Solar System (2 of 2) | 4,709 |
| 6 | ATLAS_LANDMARKS | Landmarks, Stories and the Great Survey | 6,691 |
| 7 | ATLAS_SPIRITS | Spirit of the Age | 6,231 |
| 8 | ATLAS_PEOPLES | New Peoples | 5,119 |
| 9 | ATLAS_OUTBOUND | Looking Outward (6 wonders, 15 reports) | 6,673 |
| 10 | ATLAS_WORLDSHIPS | Worldships (yard, 6 ships, halls, Depart, letters) | 4,712 |

Page numbers are assigned after splitting; cross-references are written as `{{N:KEY}}` and filled in at the end, so a
list that grows onto a third page renumbers everything without a code change.

## How the generator stays true to the content

* Every number and name is read from the staged XML / texts at run time: feature yields and flags (AN, AS), every
  building's effects (AB, AA, AO, AX), triggers' techs / obsolete techs / required buildings (AV, AW, AO, AX, AA), the
  survey's choices (AY), civilizations, capitals (first city), leaders, traits (the `...1` twin traits folded), favourite
  civics (AP, AQ), worldship cost / tech / citizens taken / citizens that must stay / hall / culture (read from the Depart
  outcome and its embedded Python), the yard's population gate. The map-size share is parsed from `EARTH_QUOTA` /
  `EARTH_ALL_SIZES` in `staging\AY\Python\Contrib\HzAtlas.py` (ast), the discovery gold from `iFirstGold` in the live
  `Assets\Python\Platyping\NaturalWonders.py`. AV's story titles are read (ast) from the `story(...)` calls of
  `staging\AV\_work\gen_av.py` - they exist nowhere else.
* One effect renderer, `effects()`, puts building tags into words. A tag it does not know STOPS the run (a reviewer's new
  tag can never be silently left off a page). Technology ladders (`Tech*Changes`) are summarised as "more with N later
  technologies".
* Hand-written sentences that make a claim are guarded; the run stops if the content stops supporting them: every wonder
  has `bNoCity` and `bNoImprovement`; the Earth landmarks share one tech and cost; every story and every letter has a
  free choice (no negative number among its effects); no story changes a feature; no outbound report costs gold; each
  spirit ends exactly at the gateway two eras on ("lasts its era and the next"); all civs are human- and AI-playable;
  the yard is orbital-only (CISLUNAR + SOLAR_SYSTEM); the worldships are world units with only UNITAI_MERCHANT (AX's
  finding that the AI never builds them); all ships keep the same 100 citizens; hurry modifiers are shared; the generic
  landmarks' "any natural wonder of the Earth, old or new" is said only if the list is exactly the 22 old + the 28 new.
* Text written here, not in the staged batches: the page prose, the 18 AW story titles (`AW_TITLE` - batch AW has no
  titles), and the one-line subjects of the 15 AO reports and 8 AX letters (`AO_TITLE`, `AX_TITLE`). Each table is
  checked to cover its triggers exactly; a new trigger stops the run until it has a line.
* Splitting: `PAGE_LIMIT` 8,000 characters per page body (rounds 3-5 shipped pages of 1,000 to 12,600; most under 7,600);
  rows are never split, and a split list is spread over pages of about equal length.

**Read by others:** the round-6 catalogue (`catalog\crosscheck_r6.py`, catalog-r6) reads `AW_TITLE`, `AO_TITLE` and
`AX_TITLE` from `tools\gen_ag.py` with `ast.literal_eval` (they must stay top-level literal dicts with these names) and
checks that each title appears in the installed Atlas text. Renaming or moving them breaks that builder - tell catalog-r6.

## verify_ag.py

Does not import the generator; reads the staged XML with its own regular expressions. 2,616 checks, among them 481 facts
recomputed: the plot yield, mountain / hazard / fresh-water / defence rule of all 46 wonders; every Wonder of Nature's
happiness and great-people points, the 18 space landmarks' cost and tech; the Earth landmark cost and tech; the quota for
every world size; the discovery gold; each of the 30 spirits' number and end; each worldship's cost, citizens taken and
city size, hall happiness and world-unit flag; the yard's gate and cost; the 6 outbound wonders' cost and tech; all 16
capitals; the overview counts. Files ASCII, no percent sign, no < > &; titles "Atlas 1 - " to "Atlas 10 - "; every page
at most 12,599 characters (warning above 8,000); every `[LINK=]` target exists; markup limited to BOLD / LINK / NEWLINE /
PARAGRAPH / ICON_BULLET and balanced. Hints: 12-16, unique, and each claim tested (the four mountain wonders, the two
hazards, the three fresh-water wonders, the Sequoias' health, 10 hammers at Language, Duel 8 of 28, spirits never
captured and six that never end, the three old wonders with reports, Alpha Centauri 20 + 100, the yard's 120, halls never
captured). Names: unique, ASCII, a known great-person unit, not in `content\r6\names_existing_r6.tsv` (normalised:
case, accents, punctuation) nor in any earlier `gp_names_*.tsv`, not one of the 17 leaders, present in the merge file
and the text file. Mutation test (four edits to the written text: a ship's citizens, the discovery gold, a spirit's
number, the Duel quota): all four caught.

## Great-people names (44)

Drafted by a research subagent (web sources per row in the `source` column), then checked here against the names
table: 0 collisions. One draft row dropped (Clyde Tombaugh - only a thin link to the round). By type: Scientist 21,
General 6, Artist 5, Prophet 4, Statesman 3, Engineer 3, Great Hunter 2 (Carrel, Dixie) - 7 unit types. Places
(naturalists, explorers, guides, planetary scientists): 18; peoples: 26 - Vietnam 2, Majapahit 2, Chola 2, Kush 1, Swahili 1, Kongo 1, Phoenicia
1, Armenia 3, Georgia 2, Hungary 2, Venice 2, Huns 1 (Onegesius, named by Priscus), Mapuche 1, Shawnee 2, Haiti 2, Gran
Colombia 1 (Sucre is already in the game). No rulers. All dead.
**Second fact check** (review request, 2026-11-13; a separate web pass over all 44 names, dates and deeds; result in
the scratch file `gp_factcheck.tsv`): 36 OK, 4 FIX, 4 DOUBT. Applied:
* Kunjara Mallan (DOUBT: the full name could not be found in the published inscription texts; one reading takes
  "Kunjaramallan" as a title) -> REPLACED by Sekkizhar (Artist, fl. 12th century, author of the Periya Puranam, by
  tradition chief minister of Kulottunga II).
* Feng Jinglan (FIX): in 1928 he named the "Danxia layer"; the term "Danxia landform" is Chen Guoda's (1938) - row reworded.
* Trdat (FIX): fl. widened to c. 980-1010 (he also built at Argina before 989 and at Ani after 1001).
* Pal Kinizsi (FIX): "miller's son" is legend - now "by legend a miller's apprentice".
* Zakaria Mkhargrdzeli (DOUBT): Harichavank and Akhtala are older; he built Harichavank's great church - reworded.
* Florence Dixie (DOUBT): "first widely read description" unsourced - now "described the Paine towers as Cleopatra's
  Needles, bringing them to readers abroad".
* Shoemaker "a founder of planetary geology"; Bunsen "measured temperatures down the water column" (precision).
Least certain now: Sekkizhar (dates by tradition only, fl. under Kulottunga II); Kambar (12th century usual, 9th
proposed - the row says "disputed"); Antonio Manuel ne Vunda as "the first African ambassador to the Holy See" (a
popular first, sourced to Wikipedia / NYT).

## Revision after the two engine reviews (2026-11-13)

* Pacing: read from `HzAtlas.STORY_PACE` (prefix, period, step): stories within `period` turns, at most N on one turn
  (computed from the trigger count), reports `step` turns apart. Letters (AY version 3): `AX_LETTERS` order, the first
  `AX_SPACING` turns after the first departure, each next one `AX_SPACING` turns later; the page lists the letters in
  `AX_LETTERS` order; the run stops if `AX_LETTERS` / `AX_HALLS` do not match the staged triggers / halls. Used only when every story,
  report and letter trigger has `PythonCanDo hzAtlasStoryTurn`; otherwise the pages fall back to "random event".
* Stories now come to the city that has built the wonder's Wonder of Nature (AV / AW `BuildingsRequired` = that building
  + `bPickCity`). `story_shape()` reads each trigger: "keeper" shape (bPickCity + exactly its Wonder of Nature) or the
  first "plot" shape (bOwnPlot, no buildings); any other shape, or a mix of the two, stops the run. With the keeper shape
  the Earth page ("build it early"), the space page (real cost, story needs it too), the stories page (the practical
  advice, with the Earth cost read from AB) and hint 1 say so.
* "No Events" sentence on the overview + a hint. Spirit: chosen on entering an era, removed when it ends (lead's statement
  of the revised AA; not checkable in XML alone). Survey: world-wide answer, partial placement on old / scenario maps,
  late stories. Worldships: hurrying at 100 times is no obstacle for a rich empire; the bFood sentence appears only if
  every ship still has `bFood 1`; round 3's liners (OU, numbers from their help text) named as the way to refill.
* "Near a capital" (Earth page): `CvGame::normalizeRemoveBadFeatures` (engine source, checked by regex at run time) clears
  features with neither food nor production around starting positions; the page names any new Earth wonder without food
  or production (none in AN's revised file: Perito Moreno 0/1/3 and Sossusvlei 0/1/3 now) and the one old exception (Great
  Barrier Reef, food 1).
* Fresh water moved from the features to the landmarks (AN-2); hint rewritten and checked against AB's `bProvidesFreshWater`.
* New effect tags taught: `YieldPerPopChanges`, `CommercePerPopChanges` (hundredths, "per citizen of the city").
* Saves: nothing on the pages (lead's decision pending a test); the Spirit page no longer mentions installs.

## Found while reading all eleven batches side by side

1. **Save compatibility is stated two ways.** `notes_AP.md` / `notes_AQ.md`: "Fresh game required (leader /
   civilization indices shift)". But AY's whole purpose is a running game without the wonders (and `bench\ATLAS_TESTS.md`
   Run D expects the survey in the player's loaded save), and AA describes "install into a running game: the player's own
   game gets exactly one popup". One of the two must give. The pages avoid the claim (Peoples: "chosen when a new game
   is set up"; survey: "a map made before the new wonders existed - an older game, a scenario or a hand-made map").
2. (RESOLVED in the review round: AV's PEAKS now includes EREBUS.) **Erebus is a fourth peak** (AN), but AV's `gen_av.py` kept `PEAKS = {TORRES_DEL_PAINE, MATTERHORN, KAILASH}`, the set
   that bars plot-yield rewards on peaks (a plot reward on an impassable, yield-less peak is wasted). Harmless today -
   Erebus's three choices have no plot reward - but the guard would not stop one.
3. **"All 18 space wonders on every Sol map"** (ROUND6_GUIDE, AS table) is not quite so: AS's own simulation gives
   Shackleton no room on 8.5 percent and Olympus Mons on 5 percent of Duel maps. The page says the second wonder of the
   Moon or Mars "now and then finds no room" on the smallest maps.
4. **AP notes went out of date during this round** (traits of Le Loi, Gajah Mada, al-Hasan, Mvemba changed in the XML
   around 10:26-10:29; the notes table caught up). The pages follow the XML; anyone quoting the notes should re-read.
5. Batch AW has no story titles (AV has); the 18 titles in `AW_TITLE` are mine, written from each story's text - author-AW
   may want to look at them.
6. Not wrong, worth knowing: the Earth landmarks cost 10 hammers (the live pattern) - by far the cheapest buildings of the
   round, which is why the first hint says so; the worldships can be hurried at 100 times the usual gold, which the
   player's 1.3 billion treasury can afford (AX notes it too).
