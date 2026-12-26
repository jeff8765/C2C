# CENSUS_R14 - what the live game holds from column 35 on, and what round 14 can add

Agent r14-census, 2026-12-05. Read-only. Scripts and raw outputs: `research\_work_census\` (`census_r14.py`,
`threads_r14.py`, `cand_data.py` + `cand_extra.py`, `check_cands.py`, `quickgrep.py`; outputs in `_work_census\out\`).
Re-run: `python census_r14.py <out>` (about 15 s), then `python threads_r14.py <out>`, then `python check_cands.py <out>`.

Scope. "Live" = `<mod>\Assets` as installed (rounds 1-12), loaded with `HZ\survey\c2c_model.py` (MLF module order,
sparse merge, comments dropped). "r13 staged" = BuildingInfos / EventInfos / GameText in `HZ\staging\{DT,DM,FD,YA,DX}`
(not `_work`), counted separately. Dead content is left out: a building or unit whose prereq tech is disabled
(bDisable) or TECH_DUMMY. "Pack" = file path under `Modules\Horizons\`; everything else is "core" (includes the
FutureBuildings modules, which are ours but not the Horizons pack).

Unlock column of an item = highest column among its PrereqTech and TechTypes. Building kinds: WW = iMaxGlobalInstances
not -1; NW = player or team instances not -1; "cult" = SPECIALBUILDING_C2C_CULTURE; "auto" = bAutoBuild or iCost <= 0
(effects, crimes, diseases). "Ordinary buildings" below exclude WW, NW, cult and auto.

Tables beside this paper (all tab-separated, UTF-8):

| file | what |
|---|---|
| density_r14.tsv | one row per column 35..181: techs, buildings, NW, WW, cult, auto, units, civics, projects, each core / pack / r13 |
| density_era_r14.tsv | the same summed per era |
| wonders_col35_r14.tsv | every NW / WW / project from column 35 on: col, era, kind, Type, name, core/pack, batch, tech, cost |
| civics_r14.tsv, civic_options_r14.tsv | every civic with category, tech, column, upkeep, anarchy, iAIWeight, file |
| pack_batches_r14.tsv | every pack batch code with counts and its NW list (thread capstones) |
| threads_r14.tsv | 118 rows: 78 tech threads (r7/r8/r11/r12), 29 wonder batches, 1 NW batch, 10 round themes |
| theme_candidates_r14.tsv | 84 candidate themes with anchors, grep result per anchor, verdict |
| wonder_candidates_r14.tsv | 431 real monuments / works / feats checked; 275 free, 156 already in game |

## A. Density from column 35

Live techs 1,364 not disabled (core 824, pack 540); 120 disabled. The tree ends at column 181:
TECH_KARDASHEV_ASCENSION, alone; its arrow comes from Stellar Engine (column 179). Column 180 is empty.

Era columns (from techs_live_r14.tsv): Classical 35-46, Medieval 47-60, Renaissance 61-77, Industrial 78-95,
Atomic 96-119, Information 120-137, Nanotech 138-151, Transhuman 152-166, Galactic (the Stellar end) 167-181.
Every era opens with a one-tech gate column (35, 47, 61, 78, 96, 120, 138, 152, 167).

Per era (C = core, P = pack; r13 staged in brackets where not zero):

| era | cols | techs C/P | techs per col | ordinary bld C/P | bld per tech | NW C/P | WW C/P (r13) | WW per col | civics C/P | projects C/P |
|---|---|---|---|---|---|---|---|---|---|---|
| Classical | 12 | 59/35 | 7.8 | 155/61 | 4.5 | 11/1 | 67/60 (+2) | 10.8 | 16/17 | 0/5 |
| Medieval | 14 | 54/61 | 8.2 | 94/85 | 3.7 | 21/12 | 53/80 (+3) | 9.7 | 14/14 | 0/6 |
| Renaissance | 17 | 59/80 | 8.2 | 121/123 | 3.6 | 13/37 | 45/98 (+2) | 8.5 | 21/22 | 2/5 |
| Industrial | 18 | 67/83 | 8.3 | 219/148 | 3.8 | 23/36 | 37/99 | 7.6 | 10/17 | 0/7 |
| Atomic | 24 | 102/84 | 7.75 | 283/120 | 3.3 | 24/24 | 87/78 (+1) | 6.9 | 15/25 | 6/11 |
| Information | 18 | 79/48 | 7.1 | 199/81 | 3.2 | 23/5 | 45/55 | 5.6 | 4/22 | 7/10 |
| Nanotech | 14 | 85/35 | 8.6 | 391/246 | 6.3 | 20/24 | 26/47 | 5.2 | 12/11 | 2/5 |
| Transhuman | 15 | 76/40 | 7.7 | 354/224 | 6.3 | 35/22 | 45/50 | 6.3 | 11/20 | 8/9 |
| Galactic | 15 | 51/30 | 5.4 | 331/156 | 8.4 | 35/24 | 63/69 | 8.8 | 31/11 | 0/14 |

Whole game, not dead: ordinary buildings core 3,080 / pack 1,365 / r13 2; NW 233 / 191 / 4; WW 565 / 698 / 16;
culture 400 / 24; auto 698 / 179 / 13; units 1,496 / 373; civics 180 / 183 (366 rows, 363 live); projects 25 / 73.
r13 staged in total: 35 new buildings, 118 events.

Thin places:
- Thin eras, per tech: Information (3.2 buildings per tech, 5.6 WW per column, only 5 pack NW) and Atomic (3.3).
  Medieval to Industrial are also below 4 buildings per tech. Nanotech, Transhuman and Galactic are heavy (6-8), almost all
  of it core FutureBuildings.
- Thin columns: the pack-only era-end columns have 1.3-3 buildings per tech, against 4-7 in the columns next to them:
  40, 45-46, 52, 57-60, 65, 68, 74-77, 86, 89-95, 102, 108, 113-119, 122, 126, 129, 133, 136-137, 146, 150-151, 165-166.
  These are where r7/r8/r11 put new techs; they got techs but few buildings.
- Late wonders are thin everywhere: WW per column falls from 10.8 (Classical) to 5.2 (Nanotech). Real-world candidates also
  run out after 2000 (section D).

The Stellar end. Galactic 167-181 holds 81 techs (5.4 per column, the lowest), but 487 ordinary buildings, 59 NW and
132 WW. Columns 174-179 have 2-7 techs each and 21-50 core buildings each; pack techs there are 0-1 per column. 180 is empty,
181 is Kardashev Ascension. Galactic has the most civics of any era (31 core, mostly FutureBuildings-era sidegrades).
DECISIONS_R14 section 5: interstellar content waits for the player's answer; nothing here assumes it.

## B. Civics

21 categories, 363 live civics (core 180, pack 183). Each category's rungs by column (C = core, P = pack; 0 = the
default with no tech). Full rows with Type, name, tech in civics_r14.tsv.

| category | n | rungs (column + source) | kind | longest stretches without a new civic |
|---|---|---|---|---|
| Government | 21 | 0C 14C 30C 32C 38C 42P 48C 54P 71P 73C 74P 98C 119P 129P 130C 149P 155P 161C 175C 177C 177C | sidegrades | 74-98, 98-119 |
| Rule | 21 | 0C 24C 37C 39C 39P 48C 48C 63C 71C 98C 104P 124P 140C 140C 153C 154C 165P 166P 171C 171C 171P | sidegrades | 71-98, 104-124 |
| Power | 21 | 0C 9P 29C 30C 30C 32C 38C 38P 50P 64C 73C 85P 98C 104P 117P 137P 141C 158P 173C 178C 181C | sidegrades | 117-137 |
| Military | 19 | 0C 9C 15C 21P 36C 36C 41C 49C 58P 66P 67C 73P 91P 100P 134C 141C 159P 172C 177C | sidegrades | 100-134 |
| Religion | 19 | 0C 5C 17C 28C 30C 36P 49C 49C 52P 62C 65P 88C 92P 103P 137P 147P 155C 172C 179C | sidegrades | 103-137, 65-88 |
| Society | 21 | 0C 13C 21C 36C 38C 42P 49C 55P 70C 72C 74P 83C 92P 104P 122P 141C 158P 159C 174C 175P 179C | sidegrades | 122-141 |
| Economy | 21 | 0C 8C 11C 25C 26P 46P 51C 66C 71C 80P 97C 98C 100C 106C 119P 129P 150P 154C 161P 168C 176C | sidegrades | 129-150 |
| Welfare | 19 | 0C 20C 36C 38C 42P 51C 65P 68P 73C 82C 84C 105P 126P 144P 147C 154C 165P 173C 175C | sidegrades | 84-105, 105-126 |
| Currency | 19 | 0C 22C 26P 36C 54P 55C 62C 68P 72C 72C 100C 100P 123C 126P 149P 154C 159P 177C 178C | sidegrades | 72-100, 100-123, 126-149 |
| Workforce | 18 | 0C 4C 21P 29C 45P 49C 66C 84C 86P 87C 104P 122P 134P 147C 158C 159P 177C 178C | sidegrades | 66-84, 104-122, 159-177 |
| Education | 20 | 0C 3C 29C 31P 36C 40P 48C 51C 66C 79P 88C 97C 100P 126P 130C 145C 158C 173C 175P 176C | sidegrades | 100-126 |
| Language | 18 | 0C 1C 25C 29C 40P 54P 69P 70P 88C 94P 103C 109P 116P 127P 148C 156C 170P 176C | LADDER | 127-148 |
| Immigration | 16 | 0C 36C 36C 42P 62P 80P 87C 102P 103C 104P 109P 139P 149C 156P 171C 173C | sidegrades | 109-139 |
| Agriculture | 18 | 0C 20C 22P 36P 49P 51C 71C 72P 73C 83C 98C 106C 116P 129P 141C 159P 173C 176C | sidegrades | 51-71, 141-159 |
| Garbage | 16 | 0C 10C 28P 31C 43C 52P 71C 71C 97C 109C 127P 131P 148C 153P 170C 172C | sidegrades | 71-97 |
| Family (pack) | 11 | 0P 29P 30P 41P 48P 69P 95P 119P 137P 166P 169P | LADDER | 137-166 |
| Urbanism (pack) | 11 | 0P 33P 38P 59P 64P 90P 117P 132P 144P 148P 168P | LADDER | 90-117 |
| Doctrine (pack) | 11 | 0P 30P 44P 55P 68P 91P 100P 135P 144P 161P 170P | LADDER | 100-135 |
| Foreign Affairs (pack) | 14 | 0P 15P 32P 32P 34P 64P 68P 85P 86P 103P 103P 131P 161P 173P | sidegrades | 34-64, 131-161 |
| Justice (pack) | 14 | 0P 28P 37P 50P 64P 64P 71P 85P 104P 131P 140P 146P 153P 172P | sidegrades | 104-131 |
| Purpose (pack) | 15 | 0P 22P 38P 48P 67P 80P 81P 100P 123P 130P 155P 158P 160P 171P 171P | sidegrades | 130-155 |

Military has 2 dead rows and Garbage 1 (not counted above). Ladders: Language (DECISIONS_R11 sections 1 and 6: each rung
at least +3 gold / research over the one before; core tool `tools\language_ladder.py`) and the three pack categories
Family, Urbanism, Doctrine (house rule "a later era is never worse; same-era pairs are sidegrades"). All other categories:
pack civics are sidegrades (PRIMER_R11 4.6).

Pattern: the civic droughts cluster in Atomic and Information, about columns 100-137 (Military 100-134, Religion 103-137,
Society 122-141, Immigration 109-139, Doctrine 100-135, Justice 104-131, Education 100-126). That matches the thin
building eras of section A. A round-14 civic batch has its clearest room there, then in Nanotech 129-159.

How the pack adds civics (sources: r11 `civics\CIVICS_NOTES_R11.md`, r7 `ENGINE_FACTS_R7_CIVIC.md` sections c and e,
PRIMER_R11 4.6):
- Files: `Horizons_<B>_CIV4CivicInfos.xml`, plus `Horizons_<B>_CIV4CivicOptionInfos.xml` for a new category.
  Pack civic batches now: IA 11, IB 11, IC 11, ID 15, IE 17, TI 41, TV 29, VA 14, VB 20, VP 14.
- Generators: `staging\TI\gen_ti.py`, `TV\gen_tv.py`, `VA\gen_va.py`, `VB\gen_vb.py`, `VP\gen_vp.py`,
  `IA..IE\gen_ia.py .. gen_ie.py`.
- Round-11 lessons: never write a merge entry for a live civic (civics do not merge); never move a live civic to another tech;
  a new category needs exactly one effect-free default civic.
- AI: iAIWeight is per city; AI_civicValue walks every building per civic, so +40 civics is about +22% of that work
  (ENGINE_FACTS_R7_CIVIC).

Practical limits:
- No hard limit on categories or civics: the DLL sizes its arrays from the XML count.
- Screen limits are soft. Government, Rule and Economy already have 21 rungs, and the civics screen's icon row overflows
  at 1440 / 1280 width beyond about 20 (CIVICS_NOTES_R11). The Foreign Advisor row widens with each category.
  So adding rungs to the 21-rung categories is the worst choice. Room is in the pack ladders (11 each) and Immigration /
  Garbage (16).
- Each new category costs anarchy-picking clutter for the player and a default civic. Each civic costs AI time per city.

## C. Theme inventory

`threads_r14.tsv` lists every theme already used:
- 78 tech threads, each with code, round, name, subject, its techs, column span, building / NW / WW counts and capstone NW:
  19 from r7 (T?), 20 from r8 (C?), 6 D?, FA/FB, 30 from r11 (R? and L?), and KT from r12;
- 29 wonder batches by subject and era: r1 HP/HA/HC/HR/HI/HT/HN/HL/IG, r2 FW, r3 OW, r4 QF/QC, r6 AO, XA/WT, r9 BX/BY/BQ,
  r11 PA/PB/PC/PF/PG/PH, r12 KB, r13 staged FD/YA, TR;
- 1 NW batch and 10 round themes. r12 is Earthworks (KT techs, KB wonders); r13 Deep Time (DT, DM, FD, YA, DX staged).
The capstone of an r8 / r11 thread is its NW, `BUILDING_HZ_CAPSTONE_<THREAD>` (pack_batches_r14.tsv lists them).

Fresh candidate themes: `theme_candidates_r14.tsv`, 84 checked.
- How each was checked: every anchor got a regex. Each theme got a subject regex. Both were run against the Type and
  the upper-cased name of every live building, project, tech, unit, civic, improvement, bonus, feature, corporation,
  religion, promotion and specialist (core + pack + r13 staged; `names_live_r14.tsv`), and against all live game text
  values (`gametext_live_r14.tsv`, 63,927 keys). I then read the hits by hand and gave each theme a verdict.
- Result: 23 fresh, 28 partial (1-3 live items; the verdict says which), 33 covered (drop).
- Fresh + partial = 51 usable themes: Classical 8, Medieval 8, Renaissance 8, Industrial 8, Modern/Information 9, future 10.
- Main finding: the game is saturated. About 40% of first ideas were already there: taxes, cranes, soap, furniture,
  bicycles, dance, insurance, toys, ski resorts, cable cars, wayfinding, lanterns, coffeehouses, dikes, lifeboats,
  quarantine, ropewalks, honey and more. Every new theme needs its own grep before use.

Usable themes (verdict, span):

| era | theme | verdict |
|---|---|---|
| CLA | the Measure: weights, measures, standards | partial (core Metric System) |
| CLA | the Deed: land records, notaries, cadastre | fresh |
| CLA | the Vessel: containers and packaging | partial (core Cannery) |
| CLA | the Ballot: voting and elections | partial (Womens Suffrage, Digital Voting, Universal Suffrage civic) |
| CLA | the Shorthand: stenography and record-taking | fresh |
| CLA | the Tile: roofs and roofing | fresh |
| CLA | the Windcatcher: passive cooling and ventilation | partial (pack Air Conditioning tech) |
| CLA | the Dew: water harvesting | partial (core Atmospheric Water Generator) |
| MED | the Carillon: bells and bell-founding | fresh |
| MED | the Instrument: scientific instrument makers | fresh |
| MED | the Mill-race: industrial mills | partial (Fulling Mill, Tide Mill) |
| MED | the Passport: identity and travel papers | partial (Climate Passport civic) |
| MED | the Pass: mountain roads and passes | fresh |
| MED | the Fleece: wool and the wool trade | fresh |
| MED | the Bridge Brothers: bridge orders and bridge trusts | fresh |
| MED | the Leprosarium: leprosy care | fresh |
| REN | the Type: typography and type founding | fresh |
| REN | the Patent: invention and its institutions | partial (core Patent Office) |
| REN | the Quill: pens, pencils, ink | partial (Factory Pencils) |
| REN | the Palette: pigments and colour science | partial (prehistoric Natural Pigments) |
| REN | the Proof: pure mathematics | fresh |
| REN | the Tide: hydrography and tide prediction | fresh |
| REN | the Patron: patronage of the arts | partial (core Art Patronage) |
| REN | the Spa: spa towns and balneology | partial (core Health Spa) |
| IND | the Desk: offices and clerical work | fresh |
| IND | the Field Note: anthropology and ethnography | fresh |
| IND | the Survey: social research | partial |
| IND | the Lamp-bearer: nursing | fresh |
| IND | the Bore: tunnelling | partial (tunnel wonders exist) |
| IND | the Signal Box: railway signalling | fresh |
| IND | the Pension: social insurance | partial (National Insurance civic, Social Security Office) |
| IND | the Stamp: postage and philately | partial (UPU Monument) |
| MOD | the Vault: nuclear waste and decommissioning | fresh |
| MOD | the Blue Helmet: peacekeeping | fresh |
| MOD | the Mend: heritage conservation | partial |
| MOD | the Index: information science | partial (Mundaneum) |
| MOD | the Panel: prefabrication and mass housing | partial |
| MOD | the Lifeline: development aid | partial (Marshall Plan) |
| MOD | the Ambulance: emergency medicine and blood | partial |
| MOD | the Veil: privacy | partial (Data Protection Office) |
| MOD | the Blueprint: industrial design | partial (Bauhaus School) |
| FUT | the Long Flight: space medicine | fresh |
| FUT | the Night Sky: dark skies and quiet | fresh |
| FUT | the Air Harvest: food from air and gas | fresh |
| FUT | the Second Life of Things: repair and urban mining | fresh (subject regex not run: "REPAIR" has 44 unrelated hits) |
| FUT | the Clockwork Ark: long-duration engineering | fresh (pack Millennial Institutions tech is nearby) |
| FUT | the Orbit Studio: arts beyond Earth | partial |
| FUT | the Reef: ocean restoration | partial |
| FUT | the Brine: desalination | partial (Desalination Plant) |
| FUT | the Biome: microbiome science | partial |
| FUT | the Fieldwork: planetary field science | partial (Mars Sample Return) |

Each row in the tsv has 4 real anchors (tech / building / wonder names) with a free / TAKEN mark per anchor.
"Partial" anchors marked TAKEN must be swapped before use.

## D. World Wonders from column 35, and candidates

Live WW by era (core / pack): Classical 67/60, Medieval 53/80, Renaissance 45/98, Industrial 37/99, Atomic 87/78,
Information 45/55, Nanotech 26/47, Transhuman 45/50, Galactic 63/69; r13 staged +8. Every one is listed with column, tech
and cost in wonders_col35_r14.tsv. The pack is ahead of core in every era from Medieval to Industrial; it is behind only in
Atomic and Galactic.

Candidates: `wonder_candidates_r14.tsv`, 431 real monuments, institutions, works and feats checked.
- 275 are free, 156 are already in game.
- Free by era of their date: Classical (before 500) 29, Medieval 74, Renaissance 55, Industrial 50, Atomic
  (1900-1969) 32, Information (1970-2029) 23, after 2030 12 (real proposals only: Moon Village, Einstein Telescope, Desertec,
  Atlantropa, Gibraltar tunnel and others).
- How each was checked: a regex on the name and its variants (e.g. `QARAWIYY|KARAOUINE|QARAOUI`, `SCHONBRUNN|SCHOENBRUNN`),
  run against all live Types and names and against all game text.
  - Hits read by hand. 12 were false and are overridden in `check_cands.py` OVERRIDE, with the reason. Examples:
    "Containerless" contains NERL; Henry Parkes is a person, not the Parkes telescope; Tiergarten Schoenbrunn is the zoo.
  - n_text > 0 on 149 free rows: the name appears in some pedia text but no item carries it.
- Columns: `date_col` places the date by linear interpolation inside its era's columns; this is the honest fit.
  `col` is the column of a nearby existing tech given as a hint. The hint is often too early (e.g. "Architecture", 50, for
  1600s mosques). Place by date_col.
- Rule checks: no brands, no living people, no fiction. I removed Chrysler, Seagram, Petronas, Taj Mahal Palace Hotel
  and the like. Borderline names to judge: Rockefeller Center, Tokyo Skytree (a company's tower), Guggenheim Bilbao (a
  foundation).
- Late gap: only 28 free real candidates date after 1990. Late wonders will have to be real proposals and studies
  (marked as such), or projects instead of buildings.

## E. Budgets (from existing papers only; nothing measured here)

| item | figure | source |
|---|---|---|
| memory stop line | 3,846 MB virtual, or a largest free block under about 250 MB | AGENT_RULES / BENCH_R11 |
| memory now | Giant new game peak 2,948 MB (r12, r13); r13 save runs peak 3,067-3,228 MB, largest free block at least 796 MB | BENCH_R12, BENCH_R13 |
| margin to the stop line | about 620-780 MB on save runs | derived |
| cost of round 11 (+202 techs, +572 buildings, +180 units) | +36..56 MB at load, +55..90 MB peak; turn +1 s (7.7 to 8.6-9.5 s, about +15%), blamed on info-table size | BENCH_R11, TIMING_R11 |
| cost of round 12 | Giant new +27 MB over r11 | BENCH_R12 |
| turn time now | 9.74 s mean (r13 rc1 build), 13.44 s on rebuilt15b | BENCH_R13 |
| files | Assets 9,192 files / 2,159 MB (r12 census: 8,924 / 2,114); Modules\Horizons 503 files / 14 MB | this census, CENSUS_R12 sec. 9 |
| tech screen | 181 columns = 82,746 px at 1600 wide (75,921 at 1366, 92,200 at 1920); B6 PASS. Column width = 72 + 128 + xRes/6, i.e. +467 px per column at 1600. About 185-195 columns OK without change; the lever is wCell | WEAVE_SETUP_R11, CvTechChooser.py |
| tech cells | 10 per column (odd rows 1-19). Columns 35-179 have 323 empty cells in all (Atomic 54, Information 53, Galactic 50, Transhuman 34, Renaissance 31, Industrial 30, Classical 26, Medieval 25, Nanotech 20). r11 found only 139 "clean" cells once arrow rules (MAX_ARROW 8) were applied. New columns only at era ends, at least 3 techs each | density_r14.tsv, WEAVE_SETUP_R11 |
| text keys | 63,513 live + 414 r13 staged. No known engine limit: UNVERIFIED; settle by reading the DLL's text loader | this census |
| catalogue | page 8.19 MB (r10), 10.55 MB installed (r12), 10.74 MB pending r13. publish_version cap 16 MiB, so about 5.3 MB headroom, about 1.2 MB per round so far. publish_files allows 256 files per call, 32 MiB a file, so the page could be split if needed. Not measured: UNVERIFIED how much a round-14 section adds | catalogue notes, tool caps |

Conclusion, for techs / buildings / wonders that round 14 can add:

| level | techs | ordinary buildings | WW (+ NW) | why |
|---|---|---|---|---|
| low | 60 | 250 | 40 (+15) | fits in about half of the clean free cells; no new columns; about +0.4 s per turn, +25 MB |
| middle | 120 | 450 | 80 (+30) | about 0.6x round 11; uses the clean cells plus 3-6 new era-end columns (screen to about 187); about +0.7 s per turn, +40-60 MB |
| high | 200 | 700 | 130 (+45) | round-11 size; needs about 8-12 new columns (screen about 190-193, the top of the "no change" range); about +1 s per turn, +60-90 MB peak |

- Memory is not the binding limit: even the high level leaves 500+ MB.
- What binds, in order:
  1. turn time (about +1 s per round-11-sized round);
  2. clean tech cells and arrow lengths;
  3. the real-wonder supply after 1990;
  4. the catalogue page cap (about 4 more rounds at the present rate).
- The buildings figures assume the r11 mix. Putting buildings into the thin era-end columns adds no tech cells at all;
  that is the cheapest density win.
