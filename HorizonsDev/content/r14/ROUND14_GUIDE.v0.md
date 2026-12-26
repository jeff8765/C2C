# Round 14 "Cavalcade" - the design (version 0, 2026-12-05, coordinator)

A procession through every era: the kind of round C2C itself is made of. More technologies, civics, buildings
and wonders, nothing else. Papers: `content\r14\` (rules `AGENT_RULES_R14.md`, decisions `DECISIONS_R14.md`,
research `research\CENSUS_R14.md`, `SAVE_FRONTIER_R14.md`, `INTERSTELLAR_OPTIONS.md`).

## 1. What the census said (and what follows)

- The game is saturated with first ideas (about 40 percent of candidate themes already exist). New threads come
  only from the 51 checked themes in `research\theme_candidates_r14.tsv`; every item name is grepped before use.
- Thin places: Atomic and Information have the fewest buildings per technology and the fewest wonders; the pack's
  own era-end columns have technologies with 1-3 buildings; civic droughts sit at columns 100-137.
- Turn time is the binding budget (round 11's size cost about +1 s per turn), then clean tech cells, then the
  supply of real wonders after 1990. Memory is not the limit.

## 2. The four parts

| part | what | size |
|---|---|---|
| I. Threads | 26 new subject threads, each a line of technologies WOVEN into the main tree from its first era to the far future, with its buildings, 2 World Wonders and a capstone National Wonder | about 120 techs, 260 ordinary buildings, 52 WW, 26 NW |
| II. Infill | buildings for existing pack technologies that have too few (the thin columns of census A), weighted to Atomic and Information; no new techs | about 130 buildings |
| III. Wonders | real monuments, institutions, works and feats from `research\wonder_candidates_r14.tsv` (275 free), placed by date; after 1990 real proposals and studies named as such | about 48 WW |
| IV. Civics | new rungs where categories have droughts (columns 100-137 first, then Nanotech), more rungs on the three pack ladders; no new category; none in the 21-rung categories | about 54 civics |

No units, promotions, events, projects, resources, improvements, Python, engine or map change. No new system.
Interstellar content is a separate question (DECISIONS_R14 4, 5) and, if the player wants it, a separate act.

## 3. The 26 threads (coordinator's pick from the census; the plan agent may swap one for cause)

| starts in | threads |
|---|---|
| Classical | the Deed (land records, notaries, cadastre) - the Measure (weights, measures, standards) - the Ballot (voting and elections) - the Tile (roofs and roofing) |
| Medieval | the Carillon (bells and bell-founding) - the Instrument (scientific instrument makers) - the Pass (mountain roads and passes) - the Fleece (wool and the wool trade) |
| Renaissance | the Type (typography and type founding) - the Proof (pure mathematics) - the Tide (hydrography and tide prediction) - the Palette (pigments and colour science) |
| Industrial | the Desk (offices and clerical work) - the Field Note (anthropology and ethnography) - the Lamp-bearer (nursing) - the Signal Box (railway signalling and traffic control) |
| Atomic / Information | the Blue Helmet (peacekeeping) - the Mend (heritage conservation) - the Index (information science) - the Ambulance (emergency medicine and blood) - the Vault (nuclear waste and decommissioning) |
| future eras | the Long Flight (space medicine) - the Air Harvest (food from air and gas) - the Second Life of Things (repair and urban mining) - the Clockwork Ark (long-duration engineering) - the Reef (ocean restoration) |

A thread that starts early runs on through later eras (5-6 techs); a late thread has 3-4. Every era from
Classical to the Stellar end gets new technologies; Atomic and Information get the most.

## 4. Rules that shape the content

1. **Cut-off with a margin.** The player's frontier is column 32 and moves fast. Nothing of round 14 unlocks
   before **column 40**; the save is re-read before the install and the earliest items are re-homed if needed.
2. **Weave** (the player's standing preference): every new technology has sensible existing prerequisites AND at
   least one existing or new technology that requires it. No leaves, no side branches. New columns only at era
   ends, the tree stays under about 190 columns. Never a home on a religion-founding (`bGlobal`) technology.
3. **House numbers.** Costs, yields and wonder strength follow the pack's tables as rounds 11 and 12 used them
   (`content\r11\PRIMER_R11.md`, `tools\wonder_rebalance.py`, `tools\capstone_plan.py`: a World Wonder at the core
   era median, a capstone at 1.5 x its unlock investment). Ordinary buildings obsolete into or upgrade along
   their thread; replaced buildings yield nothing, so chains are listed in `PrereqOrBuildings`.
4. **Civics.** Pack civics outside the ladders are sidegrades; ladder rungs are never worse than the rung
   before (tested for 16 and 160 cities). Never a merge entry for a live civic, never a live civic moved.
5. **Truth.** Real things under their real names with dates and a noted source; future items are real proposals
   or sober extrapolation; no brands, no living persons, no fiction, no aliens, nothing faster than light.
6. **Pictures.** Every item gets its painted button; every World Wonder its splash. Painters work from the
   authors' art tables, as in rounds 11-13.

## 5. Order of work

1. Plan (now): tech plan with cells and weave edges, batch codes, thread sheets; wonder / civic / infill picks.
2. Authors write into `content\r14\staging\<code>` (round 14's own tree - NOT `HZ\staging`, which round 13's
   assembly owns) from the plan; reviewers; painters.
3. When round 13 is installed and closed: tools join (weave generation r14, validator, assembly, sandbox proof),
   then the bench on a test stage, then the install, catalogue, smoke steps, report.
