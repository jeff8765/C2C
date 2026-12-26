# Horizons, round 7 "Tapestry" - guide for content authors

You are adding content to **Caveman2Cosmos (C2C)**, a very large Civilization IV: Beyond the Sword mod, as part of an
add-on module called **Horizons**. Rounds 1-6 (425 buildings and wonders, 46 natural wonders with their own 3D
models, 17 trade goods, about 300 event triggers, 44 units, 20 civilizations, 29 leaders, quests, guide pages, about
1,100 painted pictures) are installed and load cleanly in the real game. The player's brief for round 7, in full:

> "Let's make an expansion that is even larger and more expansive than the previous ones! Buildings, techs, civics,
> wonders, and more!!"  -  and, about the technologies:  "Let's try to weave the new techs into the tech tree rather
> than making them optional. You can also increase the number of columns if desired."

Read first, in this order: `content\r7\AGENT_RULES_R7.md` (hard rules, paths); this file; the engine notes named in
your task (`content\r7\ENGINE_FACTS_R7_*.md`); `content\AUTHOR_GUIDE.md` (file skeletons, naming, text rules, the design
rules for buildings - all still binding except where this file says otherwise); `content\ROUND3_GUIDE.md` (the tag
table and house rules for buildings, the generator pattern); for units `content\ROUND2_GUIDE.md` + `staging\UA`;
for events `content\ROUND4_GUIDE.md` and `content\ROUND5_GUIDE.md`. `HZ` = `<mod>\HorizonsDev`.

## The idea

For the first time the pack adds **technologies** - 141 of them - and they are not a side layer: each one is woven
into C2C's tree, with existing technologies before it and existing technologies that now require it. The tree gets
wider (new columns). The new technologies fall into **19 threads**, each a craft or a line of thought that runs
through the ages; together they are the "Tapestry". Each thread is one batch and one author: the author writes the
thread's technologies (texts, flavour, what they unlock) and everything they unlock - buildings, World Wonders, a
National Wonder that crowns the thread, sometimes a unit. Separate batches add civics (TV, TI), new map resources
(TR), stories (events), the Python and the weave itself (TX), and the guide pages (TY).

The plan of the weave is `content\r7\TECH_PLAN_R7.tsv` - **authoritative** for every new technology's Type, display
name, era, grid position, cost, `cost_col`, prerequisites and the technologies that require it. The pictures of the
woven tree are in `content\r7\weave\render\`. Read your thread's rows before anything else: a technology's
neighbours in the tree are part of its story.

| code | thread | scope | technologies (era) |
|---|---|---|---|
| TL | the Loom | fibres, cloth, dyes | Spinning (Anc), Dyeing (Anc), Spinning Wheel (Med), Jacquard Loom (Ind), Synthetic Dyes (Ind), Synthetic Fibers (Ato), Smart Fabrics (Inf) |
| TH | the Hearth | food and drink | Dairying (Anc), Oil Pressing (Anc), Distillation (Med), Sugar Refining (Med), Coffeehouses (Ren), Cold Chain (Ato), Cellular Agriculture (Inf) |
| TN | the Tally | number and computation | Abacus (Anc), Positional Notation (Med), Logarithms (Ren), Probability (Ren), Mechanical Computation (Ind), Information Theory (Ato), Public-Key Cryptography (Ato) |
| TC | the Chart | maps, travel, position | Wayfinding (Anc), Geography (Cla), Pilgrimage (Med), Map Projection (Ren), Geodesy (Ren), Satellite Navigation (Inf), Pulsar Navigation (Tra) |
| TK | the Hour | clocks and time | Water Clocks (Anc), Pendulum Clock (Ren), Marine Chronometer (Ren), Standard Time (Ind), Atomic Timekeeping (Ato) |
| TQ | the Keel | ships and the sea | Outrigger Canoes (Pre), Monsoon Sailing (Cla), Lateen Sail (Med), Full-Rigged Ships (Ren), Oceanography (Ind), Containerization (Ato) |
| TM | the Remedy | medicine and public health | Surgery (Anc), Infirmaries (Med), Vaccination (Ind), Germ Theory (Ind), Anesthesia (Ind), X-Rays (Ind), Organ Transplantation (Ato), Medical Imaging (Inf), Connectomics (Nan), Nanomedicine (Nan) |
| TS | the Song | music and performance | Polyphony (Med), Opera (Ren), Sound Recording (Ind), Jazz (Ato), Rock and Roll (Ato), Electronic Music (Ato), Streaming Media (Inf) |
| TJ | the Scales | law and rights | Treaties (Anc), Citizenship (Cla), Common Law (Med), Law of Nations (Ren), Humanitarian Law (Ind), Human Rights (Ato), Digital Rights (Inf), Space Law (Inf), Synthetic Personhood (Nan) |
| TP | the Purse | money and trade | Caravan Trade (Anc), Bills of Exchange (Med), Double-Entry Bookkeeping (Ren), Central Banking (Ren), Advertising (Ind), Distributed Ledgers (Inf) |
| TA | the Arch | building and water engineering | Brickmaking (Anc), Lime Mortar (Anc), The Arch (Anc), Qanats (Cla), Canal Locks (Ren), Elevators (Ind), Earthquake Engineering (Ato) |
| TF | the Furrow | farming | Terrace Farming (Anc), Horse Collar (Med), Selective Breeding (Ren), Mineral Fertilizers (Ind), Nitrogen Fixation (Ato), Green Revolution (Ato), Precision Agriculture (Inf) |
| TG | the Forge | fire, metal, materials | Charcoal Burning (Anc), Glazing (Anc), Blast Furnace (Med), Coke Smelting (Ren), Vulcanization (Ind), Aluminum Smelting (Ind), Rare Earth Processing (Inf), Programmable Matter (Tra) |
| TW | the Word | signals, books, press, networks | Signaling (Pre), Tokens and Seals (Anc), The Codex (Cla), Woodblock Printing (Med), Semaphore Lines (Ren), Typewriter (Ind), Packet Switching (Ato), Hypertext (Inf), Interplanetary Internet (Nan) |
| TU | the Lamp | learning and its institutions | Scribal Schools (Anc), Academies (Cla), Monasticism (Med), Reformation (Ren), Scientific Societies (Ren), Encyclopedism (Ren), Research Universities (Ind), Pedagogy (Ind), Big Science (Ato), Open Knowledge (Inf) |
| TB | the Naturalist | natural history, Earth and life sciences | Natural History (Cla), Physic Gardens (Ren), Scientific Expeditions (Ren), Radiometric Dating (Ato), Plate Tectonics (Ato), Conservation Biology (Inf), Carbon Capture (Nan), De-Extinction (Nan) |
| TE | the Engine | power and energy | Atmospheric Engine (Ren), Voltaic Pile (Ind), Electromagnetism (Ind), Alternating Current (Ind), Lithium-Ion Batteries (Inf), Grid Storage (Inf), Orbital Solar Power (Nan) |
| TO | the Orbit | living off the Earth | In-Situ Resources (Nan), Helium-3 Mining (Nan), Space Tethers (Nan), Spin Gravity (Nan), Comet Harvesting (Tra) |
| TD | the Deep | the far Solar System and the road beyond | Ocean World Exploration (Tra), Closed Ecosystems (Tra), Beamed Propulsion (Tra), Self-Replicating Machines (Tra), Launch Loops (Ste), Planetary Sunshades (Ste), Generation Ships (Ste), Gravitational Lensing (Ste), Statites (Ste) |

(Pre = Prehistoric, Anc = Ancient, Cla = Classical, Med = Medieval, Ren = Renaissance, Ind = Industrial, Ato = Atomic,
Inf = Information, Nan = Nanotech, Tra = Transhuman, Ste = Stellar = `C2C_ERA_GALACTIC`. If this table and
TECH_PLAN_R7.tsv ever disagree, the tsv wins - tell the coordinator.)

## Tone

True, concrete, plain - as in every earlier round. A technology's text says what the thing is, where and when it
appeared (more than one place where that is the truth: paper and printing are Chinese before they are European; zero
is Indian; the blast furnace is Chinese), what it changed, and what it led to. Future technologies (Nanotech,
Transhuman, Stellar) are hard science fiction told soberly: real proposals with their real names (Lofstrom's launch
loop, Forward's statite, von Neumann's constructor), no faster-than-light travel, no aliens, nothing from novels,
films or games. No living private persons, no brands as item names. ASCII only in every text (write "Encyclopedie",
"Roentgen", "Heroult"); no `%` (write "percent"); no `<`, `>`, `&`; no long dashes.

## Naming (binding - tools, art and tests derive file names from these)

| thing | Type | text keys | art id (lower case) |
|---|---|---|---|
| technology | `TECH_HZ_<NAME>` (fixed by the plan) | `TXT_KEY_TECH_HZ_<NAME>` (name), `..._PEDIA`, `..._QUOTE`, `..._STRATEGY` | `hz_tech_<name>` (kind `icon`) |
| building | `BUILDING_HZ_<NAME>` | `TXT_KEY_BUILDING_HZ_<NAME>`, `_PEDIA`, `_STRATEGY` | `hz_<name>`; wonders also a `splash` with the same id |
| unit | `UNIT_HZ_<NAME>` | as in rounds 2-4 | `hz_<name>` |
| civic (batch TV only) | `CIVIC_HZ_<NAME>` | `TXT_KEY_CIVIC_HZ_<NAME>`, `_PEDIA`, `_STRATEGY` | `hz_civic_<name>` |
| map resource (batch TR only) | `BONUS_HZ_<NAME>` | as round 1 (batch RS) | `hz_bonus_<name>` |

`<NAME>` is upper-case ASCII with underscores, unique across the whole pack and different from every existing Type.
Display names must not collide with ANY existing display name of ANY kind (building, unit, tech, project, bonus,
civic, promotion ...): check `content\r7\names_existing_r7.tsv` (every Type and display name in the game today,
rounds 1-6 included). A new technology may share its subject with an existing building (the mod already has a
"Waterclock", an "Opera House", a "Skyscraper"): do not make a second building of the same thing - see "Re-homes".

## Files per thread batch (`<B>` = your batch code, `<b>` lower case)

```
HZ\staging\<B>\techs_<B>.tsv                                        what you decide about your technologies (below)
HZ\staging\<B>\Modules\Horizons\Horizons_<B>_CIV4BuildingInfos.xml  (+ ..._CIV4UnitInfos.xml if you make a unit)
HZ\staging\<B>\XML\GameText\Modules\Horizons\Horizons_<B>_CIV4GameText.xml   ALL your texts, technologies included
HZ\staging\<B>\_work\gen_<b>.py      the generator: ONE table holds every name, number and text; the XML is written from it
HZ\staging\<B>\_work\verify_<b>.py   your checker (rules of your batch that the general validator cannot know)
HZ\staging\<B>\art_<B>.tsv           one row per picture (see "Art requests")
HZ\staging\<B>\rehome_<B>.tsv        proposals to move EXISTING content onto your technologies (see "Re-homes")
HZ\staging\<B>\gp_names_<B>.tsv      great people of your thread (see "Small things")
HZ\staging\<B>\hints_<B>.json        two loading-screen hints
HZ\staging\<B>\notes_<B>.md          decisions, doubts, deviations, the SOURCES of your facts and quotations
```

You do NOT write the technology XML: the weave tool generates it from the plan and your `techs_<B>.tsv`.
Validate with `python HZ\tools\hz_validate.py HZ\staging\<B>` (0 errors; read every warning) and your own checker.

## Your technologies

For each technology of your thread you supply one row in `techs_<B>.tsv` (tab-separated, header
`type  advisor  flavors  effects  quote_source`) and four texts.

* `advisor`: one of the advisor types live techs use (`ADVISOR_ECONOMY`, `ADVISOR_SCIENCE`, `ADVISOR_MILITARY`,
  `ADVISOR_CULTURE`, `ADVISOR_RELIGION`, `ADVISOR_GROWTH`) - the one a player would expect.
* `flavors`: what makes the AI want it, as `FLAVOR_SCIENCE:6;FLAVOR_GOLD:3` (two to four flavours, values 1-10, in the
  range live techs of the same era use; types as in the live tech file). Keep `FLAVOR_MILITARY` at 3 or below unless
  the technology really is military (above 3 the AI refuses to trade it away while it plans a war).
* `effects`: usually EMPTY. A technology's value is what it unlocks. At most a third of your technologies may carry
  ONE small direct effect, written `tag:value`, and only where it is the plain meaning of the technology. The
  whitelist (all empire-wide, see `ENGINE_FACTS_R7_TECH.md` section 8): `iTradeRoutes:1`, `iHealth:1`,
  `iHappiness:1`, `iWorkerSpeedModifier:5` or `:10`, `iFeatureProductionModifier:10` to `:25`,
  `iGlobalTradeModifier:5`, `iGlobalForeignTradeModifier:5` or `:10`, `iTradeMissionModifier:10` to `:25`,
  `DomainExtraMoves:DOMAIN_SEA=1` (one move, ship technologies only), `bGoodyTech:1` (Prehistoric, Ancient and
  Classical technologies only: may be found in a goody hut), `iPower:n` (military weight for the AI; only if the
  technology unlocks a military unit; live values 1-24). Nothing else: no free units, free techs, map or trading
  flags, no `PrereqBuildings`, no `FreeSpecialistCounts` (a dead tag). The generator sets `iAsset`, `bTrade`, the
  sound (`AS2D_TECH_GENERIC`), the era, cost, grid cell and prerequisites itself.
* `quote_source`: author, work and year of the quotation (for the fact check; not shown in the game).
* Texts: **name** = exactly the plan's display name. **`_PEDIA`**: 120-200 words of accurate history as plain prose:
  what it is, where and when it arose, what it changed; mention naturally what it grew out of and what it made
  possible (its neighbours in the tree). **`_QUOTE`**: one GENUINE quotation in the live format
  `"Quotation." - Author` (ASCII, at most 220 characters, no brackets). It must be a real, attributable sentence:
  from the inventor, a contemporary, a classic text, a proverb marked as "Proverb" with its people. If you cannot
  source one with confidence, write an honest epigraph from a primary document (a patent, a treaty, a law, a
  catalogue entry) and name it. Never invent; never use a famous misattribution. For future technologies quote the
  scientists who proposed the idea (Tsiolkovsky, Bernal, O'Neill, Dyson, Forward, von Neumann, Sagan ...).
  **`_STRATEGY`**: one or two sentences on what the technology opens up in play, in words.

## Buildings and wonders of your thread

Quotas for a thread with T technologies (round to whole numbers; your task may adjust them):

| class | how many | notes |
|---|---|---|
| ordinary buildings | about 1.3 x T, and at least one for EVERY technology | the working places of the craft |
| World Wonders | about 0.6 x T | real places, institutions, machines or artefacts that the technology made possible; for future technologies named structures a serious engineer could defend |
| National Wonders | 1 or 2 | one of them is the thread's **capstone** (below) |
| units | 0 to 2 | only where a technology obviously brings one; reuse an existing model as batch UA of round 2 did |

Rules (on top of AUTHOR_GUIDE and ROUND3_GUIDE):

1. `PrereqTech` is one of YOUR technologies (occasionally a second requirement as an AND tech, the way live
   buildings do it). Every technology of the thread must unlock something a player wants.
2. **Cost**: the mod's cost table by tech column (`survey\house_cost_rule.txt`: ordinary x1, National Wonder x2,
   World Wonder x6), taken at the technology's `cost_col` from the plan - NOT at its new grid column. The validator
   knows `cost_col` and rejects anything else. Space buildings: `iHurryCostModifier` 10000 as before.
3. Stay inside the envelope of live content of the same era and class (AUTHOR_GUIDE rule 1). An ordinary building of
   yours is about as strong as the live ordinary buildings within a few columns of its technology - look at four.
   The new technologies make the game's research a little longer; their buildings are the payment for that, so they
   should be worth building, not filler: one clear reason each.
4. Use the craft's real inputs and outputs. The mod has hundreds of manufactured goods (Dye, Cloth, Cheese, Olive
   Oil, Bricks, Charcoal, Paper, Books, Glassware, Porcelain, Steel Ingots, Aluminum Ingots, Vulcanized Rubber ...):
   a building may need one (`Bonus`, `PrereqBonuses` - continuous requirements, see AUTHOR_GUIDE / the round-1 notes
   in `content\BONUS_NOTES.md`) or yield a bonus effect with one. Check each bonus's `TechCityTrade`: a bonus does
   nothing before that technology. Do not create new bonuses (batch TR owns new resources).
5. Lines within the thread: a later building may require an earlier one in the city (`PrereqInCityBuildings`) or
   replace it (the old building lists the new one in `ReplacementBuildings`; remember that a replaced building is
   inactive and locks out anything that names it alone - list the chain in `PrereqOrBuildings`). Only within your
   own batch, or naming LIVE buildings; never another round-7 batch's Types. Any `TECH_HZ_*` of the plan may be used
   as `ObsoleteTech` or in `TechCommerceChanges` / `TechYieldChanges`-style tags.
6. Map categories: Earth buildings `MAPCATEGORY_EARTH`; buildings for space cities as the Orbitals guide
   (`content\ROUND3_GUIDE.md`) and the round-1 space batches do it. Threads TO and TD are space threads; the late
   technologies of other threads may have one building for space cities where it fits.
7. **Capstone**: one National Wonder that crowns the thread - the guild hall, academy or institute of the craft
   (your name for it; real institutions preferred: a Worshipful Company's hall, a Royal College, an Academy).
   `PrereqTech` = a technology in the middle or later part of the thread; it requires copies of two or three of the
   thread's own ordinary buildings in the empire (`PrereqAmountBuildings`; remember: counts scale with map size
   unless `bForceNoPrereqScaling`, and a prerequisite that is obsolete is waived - so name at least one building that
   never obsoletes) and it strengthens those buildings everywhere (`GlobalBuildingExtraCommerces` and the like - tags
   that live National Wonders use).
8. World Wonders: the usual gates (population, a building of the thread in the city, coast, river, a resource), one
   clear effect that expresses what the thing was, a splash picture. Check the name list: C2C already has a great
   many wonders. The mod's wonders are also numerous in every era - yours should be the famous thing of YOUR
   technology that the mod lacks.

## Re-homes: existing content that belongs to your technology

C2C already has buildings (and a few units and wonders) whose subject is exactly one of the new technologies, sitting
on broader old technologies: "Waterclock" on Waterwheels, "Opera House" on Realism, "Dye Maker" on Natural Pigments,
"Olive Press" on Fermentation, "Charcoal Burner" on Metal Casting, "Brick Mason" on Masonry, "Jazz Club" on
Electronics, "Skyscraper" on Civil Engineering, "Atomic Clock" on Modern Physics, "Skyhook" on Hypersonic Flight,
"Orbital Ring" on Atomic Scale Engineering, and several of this pack's own wonders (the World Wide Web, the Solar
Gravitational Lens Telescope, the Sailbeam Array, the Worldship Yard ...). Weaving means these move to their true
technology. You PROPOSE; the coordinator decides; a tool applies it.

`rehome_<B>.tsv`, header `type  kind  old_tech  new_tech  why`: one row per existing building / unit Type that
should get `new_tech` (one of YOUR technologies) as its `PrereqTech`. Rules:

* Only where the existing thing IS the subject of your technology - not "related to".
* Run `python HZ\tools\rehome_check.py <type> <new tech>` for each: it shows the old and new column and everything
  that depends on the building earlier than the new technology (a building that needs its output, a unit that
  needs it in the city ...). A move that makes it EARLIER or keeps it within one column is normally safe; a move
  that makes it LATER is allowed only when the tool shows nothing stranded. Put the tool's verdict in `why`.
* Never re-home religious buildings, palace / capital buildings, anything with `TECH_DUMMY`, or a building the
  mod's Python names (the tool warns).
* When you re-home a thing, do NOT also create a new building for the same subject; build next to it instead (if
  the Opera House moves to Opera, your new buildings are the court theatre and the opera wonders).

## Units (optional)

Only where the technology plainly brings a unit that the mod lacks (an outrigger voyaging canoe, a dhow, a
surveying party is NOT a unit). Recipe and tag whitelist: batch UA (`HZ\staging\UA`, `content\ROUND2_GUIDE.md`):
copy a live unit of the same role and era, change what makes yours different, reuse its art define's model with your
own button. Upgrade lines must stay consistent (name what it upgrades from and to in your notes).

## Small things

* `gp_names_<B>.tsv` (header exactly `unit  name  note`): 8 to 12 real people of your thread as names for the mod's
  great people. The live unit Types are `UNIT_SCIENTIST`, `UNIT_MERCHANT`, `UNIT_ARTIST`, `UNIT_DOCTOR`,
  `UNIT_PROPHET`, `UNIT_GREAT_ENGINEER`, `UNIT_GREAT_GENERAL`, `UNIT_GREAT_STATESMAN`, `UNIT_GREAT_ADMIRAL`,
  `UNIT_GREAT_HUNTER`, `UNIT_GREAT_SPY`, `UNIT_GREAT_DETECTIVE` (the validator rejects anything else; see how
  `HZ\staging\QG\_work\gp_names_QG.tsv` does it); nobody living; check that the name is not in the game already
  (names_existing_r7.tsv, kind `greatperson-name`).
* `hints_<B>.json`: two one-sentence hints that tell a player something useful and true about your thread's content.

## Art requests (`art_<B>.tsv`)

Tab-separated, header `id  kind  subject  brief` (as rounds 2-6). One row per picture:
* every technology: `hz_tech_<name>`, kind `icon` - an emblem of the idea that reads at 48 pixels: ONE object, bold
  (a spindle with thread; an alembic; a pendulum; a sea chart with a rhumb line). The brief says what the object is
  and its two or three colours;
* every building and unit: `hz_<name>`, kind `icon`; every World and National Wonder additionally kind `splash`
  with the same id (one painting, two formats);
* `brief` = two or three sentences a painter who has never seen the thing can work from: the shapes, the colours,
  the one feature that makes it recognisable, the setting. Real buildings must be recognisable as themselves.

## Who owns what (contested subjects)

So that no two threads make the same wonder: Greenwich Observatory and clocks -> TK; Paris Observatory, the Cassini
survey, the Struve arc, the Great Trigonometrical Survey, pilgrim roads (Santiago, the Hajj caravans, Shikoku) -> TC;
Lloyd's, the Medici and Fugger houses, the Wisselbank, the Bank of England, the Hansa -> TP; coffeehouses and markets
-> TH; the Royal Society, academies of science, Monte Cassino, Cluny, Nalanda-type schools, Wittenberg, the
Encyclopedie, Humboldt's university, Los Alamos-type laboratories, open encyclopedias -> TU; the Royal Institution,
Newcomen, Niagara -> TE; calculating machines, Bletchley-type code breaking (check what exists), Bell Labs -> TN; the
ARPANET, printing before Gutenberg (the Diamond Sutra, the Tripitaka Koreana), semaphore towers -> TW; Lyon silk,
Gobelins, the first textile mills -> TL; Rothamsted, the International Rice Research Institute, terraces -> TF;
physic gardens, Kew-type gardens (check what exists), the Beagle, Humboldt, seed and gene banks, capture plants -> TB;
the Challenger expedition, harbours, arsenals and shipyards -> TQ; hospitals, Pasteur-type institutes, anatomy and
operating theatres -> TM; opera houses, studios, clubs -> TS; treaty tablets, courts, the Red Cross, the Peace Palace,
rights charters -> TJ; kilns, furnaces, Coalbrookdale and the Iron Bridge, smelters -> TG; cisterns, stepwells,
qanats, bridges, the Canal du Midi, tall buildings -> TA; tethers, spin habitats, lunar and cometary industry -> TO;
ocean moons, biospheres, light sails, replicators, launch loops, sunshades, worldships, the Sun's gravity lens,
statites -> TD. If your idea sits in another thread's list, pick a different one.

## Civics (batches TV and TI only)

70 new civics: 50 in the mod's 15 existing categories and two entirely NEW categories, **Justice**
(`CIVICOPTION_HZ_JUSTICE`, batch TV) and **Foreign Policy** (`CIVICOPTION_HZ_FOREIGN`, batch TI), ten civics each.
The list is fixed in `content\r7\CIVICS_PLAN_R7.tsv` (batch, category, Type, display name, era, technology, idea).
Names and Types are binding; a technology may be changed with a reason in your notes (it must be a live technology
or a `TECH_HZ_*` of the plan). Engine rules, tag whitelist with sane ranges, the XML template and every trap are in
`content\r7\ENGINE_FACTS_R7_CIVIC.md` - read all of it; `python content\r7\civic_census.py out.txt` dumps every live
civic with its numbers.

* TV = Government, Rule, Power, Military, Religion, Society + Justice. TI = Economy, Welfare, Currency, Workforce,
  Education, Language, Immigration, Agriculture, Garbage + Foreign Policy.
* Files: `staging\<B>\Modules\Horizons\Horizons_<B>_CIV4CivicInfos.xml`, `Horizons_<B>_CIV4CivicOptionInfos.xml`
  (one new option each), the GameText file, `_work\gen_<b>.py` (one table), `_work\verify_<b>.py`, `art_<B>.tsv` (one
  `icon` row per civic, id `hz_civic_<name>`), `notes_<B>.md`. `<Button>` =
  `Art/Interface/Buttons/Horizons/hz_civic_<name>.dds` (the tools put the painted icon there).
* A civic is a CHOICE: two to four effect lines and an upkeep, with a real price. Tabulate the live civics of the
  same category whose technologies lie within two eras of yours and place the new civic BETWEEN them as a sidegrade
  with its own profile - neither better than both neighbours at everything nor worse. The effect must be what the
  institution really did (a grain dole feeds and calms the largest cities and costs gold; corvee labour builds
  walls cheaply and makes people unhappy). Use only whitelist tags, in live shapes; every type name in every list
  must be a LIVE type spelled exactly (an unknown building name in `BuildingProductionModifiers` silently hits
  another building). Do not name round-7 buildings of other batches.
* At least one line the AI can see and that is worth more than the upkeep; a civic whose point is a property
  (crime, education, disease, pollution) also gets `iAIWeight` 2-10, because the AI does not see properties.
  `iInflation` stays 0. Nothing from the "Do NOT use" list. Tags that only work with the Revolution option may be
  added where a similar live civic has them (they are inert in the player's own game).
* The NEW categories: the first entry is the default (Blood Feud; Isolation): `TechPrereq` NONE, no `Upkeep`,
  `iAnarchyLength` 0 and NO effect tag at all (an old save receives it without its effects being applied). Exactly
  one tech-less civic per new category; never add a tech-less civic to an old category. Attitude lines
  (`CivicAttitudeChanges`, `iAttitudeShareMod`) act on the AI that RUNS the civic that carries them - design the
  Foreign Policy civics around that (trap 15), with trade, war-weariness, great-general and espionage lines for the
  rest. Each new option also needs `TXT_KEY_CIVICOPTION_HZ_<X>` and the short column title
  `TXT_KEY_CIVICOPTION_ABBR_HZ_<X>`.
* Texts per civic: name; `_PEDIA` 90-150 words of true history (where and when the institution existed, how it
  worked, what it cost); `_STRATEGY` one or two sentences in words (it is shown on the civics screen).
* Never write an entry for a LIVE civic and never move a live civic.

## Stories (event batches ZA, ZB, ZC only)

Three stories for each of the 19 threads (57 triggers): the moment a new technology changed somebody's life, told as
happening now to the player's people - true episodes with their real shape (the Lyon silk weavers smashing and then
mastering the Jacquard loom; the first operation under ether; a harbour pilot who will not trust the new chart; the
town that sets its clocks by the railway; the physician nobody believes about washing hands). ZA = threads TL TH TN
TC TK TQ TM, ZB = TS TJ TP TA TF TG, ZC = TW TU TB TE TO TD.

* Everything in `content\ROUND4_GUIDE.md` (event tools, the rules for stories) and `content\ROUND5_GUIDE.md` (how the
  engine runs events) holds; the engine traps are in the pack's notes on event authoring (generator + checker
  pattern: `staging\QA\_work`, `staging\AV\_work`).
* Shape: `EVENTTRIGGER_HZ_<B>_E<nn>_<NAME>` with three choices `EVENT_HZ_<B>_E<nn>_<NAME>_1..3`, where `<nn>` is the
  two-digit number of the ERA of the technology the story requires (00 Prehistoric, 01 Ancient, 02 Classical,
  03 Medieval, 04 Renaissance, 05 Industrial, 06 Atomic, 07 Information, 08 Nanotech, 09 Transhuman, 10 Stellar) -
  the pacer reads it from the Type. Fires once per civilization (not recurring); requires ONE technology of the
  thread (`TECH_HZ_*`, from `content\r7\TECH_PLAN_R7.tsv`) and is obsolete (`ObsoleteTechs`) with the gateway
  technology two eras later (`TECH_<ERA>_LIFESTYLE`; Stellar = `TECH_GALACTIC_LIFESTYLE`; stories of the last two
  eras never obsolete), so that a late game is not told Bronze Age stories; picks a city (`bPickCity`) by
  population, never by a building of another round-7 batch (thread buildings are being written at the same time -
  you may name LIVE buildings).
* Pacing: `iWeight` -1 and `PythonCanDo` = `hzTapestryStoryTurn` (a wrapper that batch TX's Python provides; see
  round 6's `hzAtlasStoryTurn` in `staging\AV` for the same pattern). The pacer is stateless: the stories of one era
  share a cycle, and a story may fire only on its own turn slot, `game turn % (8 x number of stories of that era)
  == 8 x its rank in that era` (rank = order of the trigger Types of that era in the XML, all three batches
  together, by trigger index). So stories of an era come at least 8 turns apart, a new game hears each story within
  a cycle of the technology arriving, and an old game is not flooded.
* One choice costs nothing at all; effects are modest and local (the picked city); no choice may take research
  from the capstone technology (never `iTechPercent`); gold amounts scale with the era as rounds 4-6 did.
* Art: one `event` picture per trigger (`art_<B>.tsv`, id `hz_<b>_<name>`), with a brief.

## Hand back

Reply with: the files; the validator's and your checker's final lines; a table of what you made (name, class,
technology, one-line effect); your re-home proposals with the tool's verdicts; the quotations with their sources;
and an honest list of what you are unsure of. Keep it compact.
