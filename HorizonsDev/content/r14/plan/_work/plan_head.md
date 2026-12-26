# Round 14 "Cavalcade" - Part I content plan: 26 threads, 112 technologies (agent r14-plan, 2026-12-05)

Tables (the plan; this paper only explains them):
`plan\techs_r14.tsv` (112 technologies: Type, cell, prerequisites, weave edge) - `plan\threads_r14.tsv` (26 threads) -
`plan\thread_buildings_r14.tsv` (260 ordinary buildings, 52 World Wonders, 26 capstones, each with its technology and
cost column) - `plan\wonders_taken_by_threads.tsv` (the 52 thread wonders) - `BATCHES_R14.tsv` (the registry).
Rebuild: `plan\_work\r14_rows.py` + `threads_a/b/c.py` -> `wv\r12x\weave\techweave.py build | layout | check` ->
`python make_tables.py plan`.

## Summary

**Counts.** 26 threads (none of the guide's 26 was swapped), 112 technologies, 260 ordinary buildings, 52 World
Wonders, 26 capstone National Wonders. Earliest technology: live column 46 (the cut-off is 40).

{{STATS}}
**New columns: 7, all at era ends** (the tree grows from 181 to 188 columns; every arrow of round 14 spans 1 or 2
columns):

| new column | after live column | era | techs | cost / cost_col |
|---|---|---|---|---|
| 47 | 46 (Classical end) | Classical | 5 | 1022 / 40 |
| 62 | 60 (Medieval end) | Medieval | 6 | 2191 / 49 |
| 80 | 77 (Renaissance end) | Renaissance | 8 | 4874 / 60 |
| 99 | 95 (Industrial end) | Industrial | 9 | 9057 / 70 |
| 124, 125, 126 | 119 (Atomic end) | Atomic | 9 + 9 + 4 | 19118 / 19160 / 19203, cost_col 85 |

**What moved.** No live technology changes its row, its era or its place relative to its neighbours. Live columns
47-60 shift by 1, 61-77 by 2, 78-95 by 3, 96-119 by 4, 120-181 by 7 (`x_new` in the tables is the column AFTER the
weave; `col_live` is today's column, "46+1" = the first new column after live 46). The existing technologies that
get one further AND are in column `required_by` of the table (form c = core, n = pack). 24 existing arrows now run
through a new technology (A -> B becomes A -> new -> B; only core-to-core arrows, never a gateway's): Alpine Hospices (Invention -> Mountaineering), Tide Tables (Navigation ->
Heliocentrism), Ethnography (Criminology -> Psychology), Colorimetry (Impressionism -> Expressionism), Participant
Observation (Dada -> Surrealism), Mass Spectrometry (Physical Chemistry -> Biological Warfare), Echo Sounding (Sonar ->
Radar), Reliability Engineering (Semiconductors -> Personal Computers), Aviation Medicine (Supersonic Flight -> Modern
Warfare), Chromatography (Molecular Biology -> Genetics), Space Medicine (Satellites -> Astronautics), Automatic Train
Control (Microprocessor -> Robotics), Scanning Probe Microscopy (Gene Manipulation -> Nanotechnology), Proof Assistants
(Chaos Theory -> Superstring Theory), Linked Data (Genetic Biochemistry -> Bioinformatics), Digital Heritage (Virtual
Reality -> 3D Printing), Colour Management (Wearable Computers -> Organic Photonics), Reef Restoration (Megacities ->
Marine Architecture), Predictive Maintenance (Asteroid Mining -> Jovian Exploration), Quantum Standards (Micromechanics
-> Graphene Alloys), Care Robotics (Gene Jurisprudence -> Rapid Recuperation), Virtual Coupling (Supersonic Rails ->
Skyroads), Structural Colour (Amplified Wavelengths -> Quantum Computing), Self-Healing Materials (Superstrong Alloys ->
Ion Beams).

**The finding that shaped the plan: the Information and Nanotech eras take no new column and have no clean cell.**
Their closing gateways (Nanotech Lifestyle, Transhuman Lifestyle) are fed by three and six arrows from two columns
back; any column inserted at those era ends puts occupied cells of columns 137 / 151 under those arrows (checked with
the weave tool: 7 crossings, also for a pair of columns). Inside both eras every free cell lies under an arrow. So a
new technology there can only take over an existing core arrow: 8 such cells fit a thread in Information, 4 in
Nanotech. Consequences, all open to the coordinator's ruling (section "Decisions wanted"):

- Nanotech gets 4 technologies, not the 8 the brief asks per era; Information gets exactly 8 and no more.
- The weight went to the Atomic end instead: three columns (22 technologies) for what is dated 1950-1990.
- 112 technologies, not 120. Dropped for want of a cell: Gauge Blocks, Base Tunnels, Moving-Block Signalling, Solar
  Roofing, Remanufacturing, Design for Disassembly, Conservation Science (Remanufacturing lives on as a building).
- Six technologies sit an era later than their real date, in clean Transhuman cells: Geological Disposal, Gas
  Fermentation, Material Passports, Landfill Mining, Assisted Evolution, Ocean Alkalinity Enhancement. Four sit at the
  Atomic end although older: Decimal Classification (1876), Proportional Representation (1855-99), Blood Banking
  (1914-37), Land Consolidation. Their wonders and buildings are priced by that later column.
- Thread lengths: 7 (Deed) to 3 (Signal Box, Blue Helmet, Mend, Index, Second Life of Things). The Tile and the
  Carillon have 4 and end in the Renaissance; they have no far-future leg.

**Checks.** Weave checker (my copy of `content\r12\weave` in `plan\_work\wv\r12x`, the round-14 rows fed in as further
rows of the newest generation, new era-end columns allowed): **0 violations** - every technology reachable, no cycle, no
leaf, one technology per cell, no arrow through an occupied cell (0 crossings), 0 new tangles, no existing technology
above 4 AND icons, no AND already implied, every era's gateway still a necessary ancestor, nothing optional made
mandatory, rounds 7-11 rows unchanged. `make_tables.py`: 0 problems (cut-off, cells, Types, every building and wonder on
a technology of its own thread, chains inside the thread). `tools\names_r14.py --exact` over the 112 technologies and
338 buildings (Type and display name): 450 free, 0 clashes (live game, round 13's staging, round-14 staging and claims
when this plan was written, 2026-12-05 late evening). No prerequisite or dependent is a `bGlobal` or disabled technology (scan of the 1,484 TechInfos, read
only). No thread wonder is a row of `plan\wonders_r14.tsv`. NOT checked: dates and facts of the wonders against a
fetched page (every date here is UNVERIFIED until its author fetches one - DECISIONS_R14 10); effects are phrases, not
numbers.

## Decisions wanted (my recommendation first)

1. **Nanotech 4 / Information 8.** Accept (recommended: the two eras are the fullest of the tree - 124 and 135
   technologies after round 12 - and Parts II-IV put their weight there). The alternative is a tool ruling for the
   weave of round 14: allow the takeover of arrows that touch a pack technology (today only core-to-core); that
   would open about 10 more cells in columns 120-151 and bring back the seven dropped technologies.
2. **Seven new columns, three of them at the Atomic end** (tree 188, under the limit of 190). Fewer columns = fewer
   technologies; there is no other room before column 120.
3. **Late homes** (the ten technologies named above): accept, or drop the six Transhuman ones' real-world wonders to
   earlier technologies of the same thread (Onkalo and Freshkills Park are the two concerned).
4. **Weave generation.** The plan is proven as extra rows of generation r12 in a private copy. Stage B must cut a real
   generation r14 from `plan\techs_r14.tsv` (R14_TOOLS section B); `r14_rows.py` already has the tool's row form.
5. **Art and spare codes**: GA (art), ZH ZY ZO (spare) are reserved in `BATCHES_R14.tsv`; Parts II-IV keep decision
   10's codes. The capstone Type of a thread follows from its title (`BUILDING_HZ_CAPSTONE_<WORD>`, column `word`).

## The threads

Per thread: the technologies in order (era, column after the weave, row; live column), then for each its arrow, its
further ANDs after pruning, who will require it, and why; the capstone; the two World Wonders; ten ordinary buildings
(name - unlocking technology - what it does - chain). The capstone's technology is the one of the thread's seventh
ordinary building (six are then on offer).
