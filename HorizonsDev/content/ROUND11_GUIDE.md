# Horizons, round 11 "Grandeur" - design and guide for content authors

VERSION 0 (2026-11-28, coordinator). Sections marked PENDING are filled when the scouts, the primer and the save
probe have reported. Standing decisions: `content\r11\DECISIONS_R11.md`. Rules: `content\r11\AGENT_RULES_R11.md`.
How the pipeline works and every trap of rounds 1-10: `content\r11\PRIMER_R11.md`.

The player's brief, in full:

> "Let's build an update greater than any so far! First the language civics should go back to where they were
> before this version on the svn, a new one should be a win! Second, let's do whatever we can to make the mod
> grand! New techs, civics, units, buildings, wonders, all of it!! Nothing before the current save but other than
> that I want you to go wild!!!"

---------------------------------------------------------------------------------------------------------------------

## 1. The idea

Round 7 wove 19 threads into the technology tree, round 8 twenty more and gave the game its finales. Round 11 is
the big one: a third weave larger than either, and - for the first time - whole armies of units, a wonder for every
land and age, and three new fields of civics. The player is in a young game (early history, a giant Solar System
map) and will play all of it, from the first walled towns to orbital cities of 300 citizens. Nothing in the round
may lie behind them: everything starts after the cut-off column (decision 3).

* **Movement I - the third weave.** About 26 new threads, about 185 technologies, each thread running from early
  history to a city in space. Every thread carries buildings, World Wonders, a capstone National Wonder, UNITS
  (new for threads), late space buildings for megacities, and stories.
* **Movement II - the hosts.** Units in every age: the gaps in the live unit lines closed, famous regiments and
  mercenary companies, ships and aircraft, the fleets of Sol; promotions and traditions for them.
* **Movement III - wonders of every land.** World Wonders region by region for the ages and fields where the game
  is thin, and National Wonders for the institutions behind them.
* **Movement IV - new fields of choice.** Three new civic categories (Family, Cities, Doctrine), new civics in the
  live categories, new rungs on the language ladder (decision 1).
* **Movement V - the living world.** Map resources, improvements (round 10's layers), corporations ("great
  companies"), projects, peoples and leaders, specialists.
* **Movement VI - Ages of Glory.** Every thread capstone - all three weaves, 65 or more - proclaims an Age when it
  is built: a golden age for its builder and a proclamation to the world. One small Python module.

### 1.1 Batches (codes are final; quotas in section 4)

| code | what |
|---|---|
| R? and L? (one per thread, section 2) | the threads: technologies' texts, buildings, wonders, capstone, units, space buildings |
| UB UC UD UE | unit lines by age (Ancient-Medieval, Renaissance-Industrial, Atomic-Information, Nanotech-Stellar) |
| UM UR | famous regiments and mercenary companies (UM), ships and aircraft of all ages (UR) |
| NA NB | promotions: the new traditions (NA), new role lines (NB) |
| PA PB PC PF PG PH | World and National Wonders by region: Africa and the Near East (PA), South and Southeast Asia (PB), East and Central Asia (PC), Europe (PF), the Americas and Oceania (PG), the Solar System (PH) |
| IA IB IC | the three new civic categories: Family (IA), Cities (IB), Doctrine (IC) |
| ID IE | new civics in the live categories, the new language rungs |
| JB JC | projects of all ages (JB), great companies = corporations (JC) |
| EA EB EC | stories and quests (three per thread) |
| KA KB | peoples: civilizations and leaders |
| WM WN | map resources (WM), improvements and routes (WN) |
| LG | Python `HzGrandeur.py` (Ages of Glory), screens, catch-up |
| LX | the tech unit of round 11 (written by the weave tool, never by hand) |
| KZ | generated guide pages |

---------------------------------------------------------------------------------------------------------------------

## 2. The threads

All 30 scouted domains are threads (decision 4). `content\r11\TECH_DRAFT_R11.tsv` holds the coordinator's picks
(212 `must`, 64 `spare`; names and Types final); `content\r11\TECH_PLAN_R11.tsv` and
`content\r11\weave\plan_by_thread_r11.tsv` are AUTHORITATIVE for cell, era, cost, `cost_col` and prerequisites as
soon as the architect has delivered them (a few `must` rows may be dropped, a few `spare` rows placed - a thread
author works from the draft until then and moves the content of a dropped technology to its thread neighbour).

| code | thread | THREAD (capstone / tradition name) | scope | scout page |
|---|---|---|---|---|
| RW | the Sword | SWORD | the art of war: organisation, drill, logistics, doctrine | sword.md |
| RP | the Powder | POWDER | explosives, firearms science, rocketry | powder.md |
| RH | the Saddle | SADDLE | horse peoples, herding, cavalry | saddle.md |
| RC | the Crown | CROWN | courts, dynasties, nations and their symbols | crown.md |
| RF | the Forum | FORUM | politics and participation | forum.md |
| RM | the Trek | TREK | colonisation and migration | trek.md |
| RG | the Guild | GUILD | crafts and the organisation of work | guild.md |
| RB | the Bazaar | BAZAAR | shops and consumption | bazaar.md |
| RU | the Courier | COURIER | post and logistics | courier.md |
| RJ | the Jewel | JEWEL | luxury crafts | jewel.md |
| RK | the Kiln | KILN | ceramics and glass | kiln.md |
| RO | the Harbor | HARBOR | ports and coastal works | harbor.md |
| RD | the Cradle | CRADLE | family, childhood, population | cradle.md |
| RA | the Alms | ALMS | charity and welfare | alms.md |
| RT | the Tomb | TOMB | death, burial, remembrance | tomb.md |
| RE | the Feast | FEAST | festivals and exhibitions | feast.md |
| RL | the Tongue | TONGUE | language | tongue.md |
| RY | the Street | STREET | cities and their planning | street.md |
| RN | the Net | NET | fisheries | net.md |
| RZ | the Dome | DOME | astronomy and cosmology | dome.md |
| RX | the Helix | HELIX | heredity and biotechnology | helix.md |
| RR | the Gear | GEAR | mechanisms and robots | gear.md |
| RV | the Screen | SCREEN | recorded and broadcast images | screen.md |
| RQ | the Quest | QUEST | exploration of extremes | quest.md |
| LB | the Beacon | BEACON | artificial light | beacon.md |
| LF | the Frost | FROST | cold | frost.md |
| LQ | the Quantum | QUANTUM | physics | quantum.md |
| LE | the Ledger | LEDGER | economics as a science | ledger.md |
| LM | the Mirror | MIRROR | care of the body | mirror.md |
| LA | the Fathom | FATHOM | living and working under the sea | fathom.md |

---------------------------------------------------------------------------------------------------------------------

## 3. Hooks that tie the round together  (every author reads this)

1. **Capstones proclaim Ages.** Every thread has one capstone National Wonder `BUILDING_HZ_CAPSTONE_<THREAD>`
   (never obsolete, buildable from its technology on). When it is built, `HzGrandeur.py` starts an Age of Glory
   for the builder. The capstone also grants `PROMOTION_HZ_TRADITION_<THREAD>` as in round 8.
2. **Every thread reaches space.** The last technologies of every thread carry at least two buildings for orbital
   or off-world cities (round 3 and round 9 rules).
3. **Units everywhere.** Every thread carries two to four units that its technologies really produced.
4. **The language ladder.** Any new language civic must give more gold and research than every earlier rung
   (decision 1).
5. **The cut-off.** Nothing at or before the cut-off column; the validator refuses it.
6. **A running game.** The player's game is in progress and will be loaded with this round installed: nothing may
   fire a burst of popups, nothing may take away what a player has.

---------------------------------------------------------------------------------------------------------------------

## 4. Thread batches (codes R? and L?)

Everything in `ROUND7_GUIDE.md` from "Files per thread batch" to "Art requests" and "Hand back", as changed by
`ROUND8_GUIDE.md` section 4 (quotas, capstone, units), holds for a round-11 thread - with the changes below.
`PRIMER_R11.md` sections 1, 3 ("What authors write"), 4.0-4.4 and 5 are the short form of all of it.

### 4.1 What a thread batch holds (T = the thread's `must` technologies, usually 7)

| part | how many | rules |
|---|---|---|
| technology texts | 4 per technology + its row in `techs_<B>.tsv` | PRIMER 3 "What authors write"; you never write technology XML |
| ordinary buildings | T + 1, at least one on EVERY technology | PRIMER 4.1; an Earth building that obsoletes retires into a core replacement building (XR rule) |
| space buildings (counted in the line above) | at least 2, on the thread's latest technologies | orbital rules of `ROUND3_GUIDE.md` / `ROUND9_GUIDE.md` 5: map categories exactly CISLUNAR + SOLAR_SYSTEM (or a named world), caps R9-* |
| World Wonders | round(T / 2), at most one per technology | PRIMER 4.3: real, with place and date; at least the core median value of the era; late ones may be space megastructures (real proposals) |
| capstone National Wonder | 1: `BUILDING_HZ_CAPSTONE_<THREAD>` | PRIMER 4.2; on a mid technology of the thread; never obsolete; `FreePromoTypes` `PROMOTION_HZ_TRADITION_<THREAD>` (batch NA writes the promotion - use the Type, the validator knows it) |
| units | 2 or 3 that the thread's technologies really produced | PRIMER 4.4: deep copy of a live unit + edit list, upgrade-hiding rule, art donor; the scout page names candidates; check `content\r11\units\UNITS_PLAN_R11.tsv` (once it exists) so that you do not write a unit a unit batch has planned |
| re-homes | 0 to 6 rows in `rehome_<B>.tsv` | only live content whose technology is at live column 25 or later (decision 3); `python tools\rehome_check.py` SAFE verdicts only |
| art requests | one row per picture in `art_<B>.tsv` | PRIMER 1 (ids); the `brief` cell says what the thing LOOKS like in one line (the painter never reads your pedia text) |

No civics, promotions, events, projects, resources or improvements in a thread batch: other batches own those
kinds (if your thread cries out for one, write the idea into `notes_<B>.md` under "For other batches").

### 4.2 Prices and numbers come from the plan at generation time

`_work\gen_<b>.py` must READ `content\r11\TECH_PLAN_R11.tsv` (columns `type era x_new cost_col`) every time it
runs and price every item from its technology's `cost_col` with the house rule (PRIMER 3 "Costs":
`content\r8\cost_levels_r8.tsv` columns `rule_REG`, `rule_NW`, `rule_WW`; units: the column's median unit cost).
While a technology is not in the plan yet, the generator takes a PROVISIONAL `cost_col` = the middle `cost_col`
of the draft era's live technologies and prints one line `PROVISIONAL: <type>` per such technology - so the batch
is complete before the plan and correct after it without a rewrite. If the plan drops one of your technologies,
its content moves to the nearest technology of your thread and its texts go out.

### 4.3 Checks before you hand back

`python tools\names_r11.py --batch <B>` (0 clashes), `python tools\validate_r11.py staging\<B>` (`ERRORS: 0`;
rule R11-CUT refuses anything on a technology at column 24 or earlier), your own `_work\verify_<b>.py`
(quotas of 4.1, one building per technology, prices equal the rule, every text key present, every historical
claim has a source line in `notes_<B>.md`), and `_work\factcheck_<B>.md`: re-check every date, place and name in
your texts against a second source and list what you corrected. The scout pages mark some facts VERIFY - those
first.

---------------------------------------------------------------------------------------------------------------------

## 5. Wonder batches by region (PA PB PC PF PG PH)

Each: 20 World Wonders + 4 National Wonders, real and still missing from the game (search the registry: the mod
and the pack hold about 1,500 wonders - most famous ones exist, sometimes under another name), spread over the
ages from the Classical era on, weighted to where `CENSUS_R11.md` shows few wonders per technology (Information
columns 111-120; religion-themed wonders after the Renaissance; any era where your region has nothing). Main
technology: a LIVE technology at column 25 or later, or a `must` technology of the draft where it is the true
home (then a live fallback in your generator, used automatically if the plan lacks the technology). PH (the
Solar System): megastructures and installations from real proposals, space caps as round 9 (R9-E1 / E2), for the
Nanotech to Stellar eras. PRIMER 4.2, 4.3; prices as 4.2 above; checks as 4.3 above.

## 6. Units, promotions, civics, and the rest

Each of these has a PLAN written by a planner agent and a short brief of its own:
units `content\r11\units\UNITS_PLAN_R11.tsv` + `UNITS_BRIEF_NOTES_R11.md` (batches UB UC UD UE UM UR);
civics `content\r11\civics\CIVICS_PLAN_R11.tsv` + `CIVICS_NOTES_R11.md` (IA IB IC ID IE);
promotions, projects, corporations, stories, map resources and improvements: section 7 (written with wave 2).
