# Review of batch LA (the Fathom) - r11-rev-t6, 2026-11-28, on the FINAL plan

All changes are in `_work\gen_la.py` (marked `review r11-rev-t6`) and `_work\verify_la.py`; the staged files are what
the generator writes. Original state copied to the scratchpad before the first change.

## 1. Rebuild and re-check

| check | before (author's staged files) | after |
|---|---|---|
| `gen_la.py` | 6 PROVISIONAL technologies at hand-back | all 7 from the plan, no PROVISIONAL line; 13 buildings, 1 unit, 70 text keys, 26 art rows |
| `validate_r11.py staging\LA` | ERRORS 12, WARNINGS 2 (prices off the final plan) | **ERRORS 0, WARNINGS 2** (the two R9-M3 terrain gates kept on purpose, decision 10) |
| `verify_la.py` | (old prices) | **ERRORS 0**, WARNINGS 4 (wonders within 15 percent above the era median: informational) |
| `names_r11.py --batch LA` | 0 clashes | **0 clashes** |

Plan cells: Diving Bell 59 (Medieval), Helmet Diving 92 / Submarine Cables 93 (Industrial, cost_col 70), Offshore
Engineering 115, Saturation Diving 119, Underwater Habitats 119 (Atomic, cost_col 85), Extraterrestrial Submersibles
161 (Transhuman, cost_col 119). The swap of Offshore Engineering / Underwater Habitats (report 9a) changes no content:
each building and wonder sits on its own subject's technology. Neither spare was placed.

**techs_LA.tsv lines 7-8**: the "broken paste" was the OE quote source `research\factfetch\fetch_039...` in an
ordinary Python string - `\f` is a FORM FEED, and every reader's `splitlines()` broke the row there. The source now
uses forward slashes; the file has 8 clean rows. The same form feeds (and `\r`) had garbled the path in
`notes_LA.md`, `factcheck_LA.md` and LF's `factcheck_LF.md`: repaired.

## 2. Rulings applied

- **"Winchester Cathedral" renamed** to **Winchester Diving Works** (display name, pedia, strategy, icon brief; Type
  `BUILDING_HZ_WINCHESTER_CATHEDRAL` unchanged; `names_r11.py --mine LA`: free; nearest are city names). The pedia now
  opens with the diver's work of 1906-1911; the icon is a diving helmet at a flooded pit below the wall. It stays
  coastal through its Recompression Chamber.
- **Helmet Diver DROPPED**: its seven builds (BUILD_TUNNEL, the three reef lighthouses, BUILD_TIDAL_HARNESS,
  BUILD_SEA_MILL, BUILD_HZ_ARTIFICIAL_REEF) are all in UR's Bucket Dredger (and Platform Supply Vessel) build lists
  (`staging\UR\Modules\Horizons\Horizons_UR_CIV4UnitInfos.xml`). The WN Hydrophone Array question is moot.
- **Offshore Platform re-home WITHDRAWN**: `rehome_check_r11.py UNIT_OFFSHORE_PLATFORM TECH_HZ_OFFSHORE_ENGINEERING`
  says SAFE-LATER, but Offshore Engineering sits at new column 115, 16 columns after Plastics (99) - beyond the
  author's condition (108 or earlier) and round 8's d <= +9 for anything but a wonder. `rehome_LA.tsv` is empty.
- **Terrain-gate warnings** of the Kraken Mare Survey Station and the Europan Hydrobot Bay: kept (decision 10).
- **Capstone** Porthcurno Cable Station: trimmed to the rule at the final price - 1.5 x 1740 x Industrial median
  5.63 / 1000 = 14.7; was 19.3, now **14.8** (gold 3 -> 2; Great Merchant points and education removed; the two
  GlobalBuildingExtraCommerces lines, +10 percent foreign trade and the tradition stay). `bForceNoPrereqScaling 1`
  right after `PrereqAmountBuildings`, as round 8's CAPSTONE_BELL (CU): the count stays 2 + 2 on the Giant map. No
  coastal change needed (already coastal; tradition FATHOM is amphibious, NA).
- **World Wonders** at the final (dearer) prices: three Atomic wonders fell under the Atomic median 5.24 per 1,000 and
  were raised: Sealab II 4.68 -> **5.44** (research 14 -> 16, happiness 1 -> 2), Oil Rocks 4.91 -> **5.68** (production
  14 -> 16, happiness 2 -> 3), Aquarius Reef Base 4.64 -> **5.43** (research 16 -> 20, health 2 -> 3). Winchester
  Diving Works 5.92 (Industrial 5.63). All far under 1.6 x. No empire-wide line (Cable Station's trade route is local;
  precedent Telegraph Station).
- **Unit 8-column rule**: Titan Submarine, Extraterrestrial Submersibles (161) -> Recon Probe at Planet Scouting (174):
  13 columns; its dock (Titan Airport, Abyss Colonization 157) comes earlier. Its iCost 2700 is under the column's
  median unit cost (6575): kept on purpose - it is a weaker, Titan-only copy of the live Orbital Surveyor (3000, five
  columns earlier), and a recon boat at the median of a military column would never be trained. Coordinator may
  overrule.

## 3-4. Facts and quotations

Sources: helper report `research\factfetch\fetch_039_a8ca6e578d.md` (= 037 completed) and pages fetched by me
(en.wikipedia raw: George F. Bond, Nemi ships, Convention for the Protection of Submarine Telegraph Cables, Ekofisk
oil field, Aquarius Reef Base, SEALAB, Valentia Island, William Walker (diver); en.wikisource Sidereal Messenger;
en.wikiquote Jacques-Yves Cousteau).

| item | finding | text now |
|---|---|---|
| Saturation Diving quote | the author's fragment is the opening of Bond's summary of Genesis; the full blockquote is on "George F. Bond" | the verified second sentence: "It would now appear that we can safely station men at any point on the submerged continental shelf ..." |
| Underwater Habitats quote | the Silent World sentence (memory) is on no fetched page, not on en.wikiquote | honest epigraph: the title of Cousteau's Conshelf Two film "World Without Sun" (1964; report item 14) |
| Submarine Cables quote | directors' message verbatim on "Transatlantic telegraph cable" (report item 8) | unchanged |
| Extraterrestrial Submersibles quote | "four PLANETS, never seen from the very beginning of the world up to our own times" verbatim on Wikisource (Carlos 1880) | unchanged |
| Diving Bell quote | Aristotle wording as on "Diving bell" (report item 1) | unchanged |
| Lake Nemi (de Lorena 1535) | "Diving bell": de Lorena built and tested a bell for a wreck "in a lake near Rome"; "Nemi ships" names only De Marchi's dive of 1535 | "built and tested a diving bell ... to explore a Roman wreck in a lake near Rome"; GP note likewise |
| Stenuit 1962 off Villefranche | SEALAB: Mediterranean, 61 m, one day, 6 September 1962; no place | "61 metres in the Mediterranean" |
| Moir's Hudson River airlock | NOT FOUND (report item 7) | sentence removed (general wording on chambers kept) |
| Paris convention 14 March 1884 | confirmed (Paris, 14 March 1884) | kept; the interpretive "one of the first treaties" removed |
| Dover-Calais 1851 | protected cable September 1851 (report item 9) | kept |
| Ekofisk 1969 | discovered 1969 | kept |
| Atlantic cable depth "more than three kilometres" | not on the pages | removed |
| Oil Rocks "first offshore oil platform" | Guinness: "oldest offshore oil platform" (report item 15) | "oldest" |
| Porthcurno "between the wars ... to Europe, Africa, India and the Americas" | page: "as many as 14 cables" at its peak, largest station in the world; no date, no destinations | "at its peak as many as fourteen cables ... the largest cable station in the world" |
| Aquarius distance | pages disagree (5.4 vs 3.5 miles) | "some distance off Key Largo" |
| Aquarius buoy, helium in Sealab, Valentia | confirmed (life-support buoy; helium communication; Valentia's first permanent link) | kept |
| Eastern Telegraph Company at Porthcurno | formed 1872 (report item 10) | kept |

Not re-checked (left as the author's W sources): Vasa's Swedish and Finnish divers, the Titan Submarine's 900 W, the
GP dates of Siebe, Deane, Pasley, Thomson, Field, Pender (standard reference dates).

## 5-7. Text rules, engine sense, art

ASCII, no percent sign, word windows (validator: the Winchester pedia was 162 words after the rewrite, now inside
160). No "leads to" / "grew out of" (all arrows of Helmet Diving, Submarine Cables, Offshore Engineering, Saturation
Diving, Underwater Habitats, Extraterrestrial Submersibles are LAYOUT arrows; no text names them); no era names. No
brands or living companies as items (Troll A only in a pedia; "Eastern Telegraph Company" is a defunct body).
Engine: coast gate `bWater` on every Earth building; space buildings TITANIC / JOVIAN with the live FB5 terrain gates,
under the Transhuman caps (40 / 60 commerce, 6 / 15 production, 1 / 5 happiness, 1 / 2 slots), no food. The wonders
use `iPrereqPopulation` (continuous) - a live tag the core wonders use; left as written. Art: the Helmet Diver's row
is gone; briefs say shape, material and setting; the new Winchester icon (helmet at a flooded pit) differs from the
Recompression Chamber (steel cylinder).

## Open / for the coordinator

- Titan Submarine price below the column median (reason above).
