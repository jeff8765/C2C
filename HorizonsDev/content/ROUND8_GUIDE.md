# Horizons, round 8 "Crescendo" - guide for content authors

You are adding content to **Caveman2Cosmos (C2C)**, a very large Civilization IV: Beyond the Sword mod, as part of
an add-on module called **Horizons**. Rounds 1-7 (776 buildings and wonders, 141 technologies woven into the tree,
70 civics, 44 units, 364 event triggers, 46 natural wonders, 20 civilizations, about 2,000 painted pictures) are
installed and load cleanly in the real game. The player's brief for round 8, in full:

> "Let's go for round 8, even more expansive than the last! If you can find a way to do it, the round should even
> include some new endgame content, though it should affect all areas and be as extensive as possible. It should
> follow the C2C ethos, 'more is more.'"

Read first, in this order: `content\r8\AGENT_RULES_R8.md` (hard rules, paths); this file - sections 1-3 and the
section of your batch; the facts file named in your section (`content\r8\ENGINE_FACTS_R8_*.md`, each ends with
author templates that are BINDING for XML shape); the older guides this file points to. `HZ` = `<mod>\HorizonsDev`.

---------------------------------------------------------------------------------------------------------------------

## 1. The idea

A crescendo: every part of the game gets louder, and it ends in a finale - several finales.

* **Movement I - twenty new threads.** Round 7 wove 19 threads of technology into the tree. Round 8 weaves 20 more,
  for the parts of human life round 7 left out. Each begins early in history and runs into the late game, where it
  feeds one of the destinies.
* **Movement II - the Five Destinies.** Today the game ends inside the Solar System with ONE designed finale, the
  Dyson Swarm. Round 8 adds four more ways to end a civilization's story - the Voyage (worldships leave for other
  stars), the Garden (Mars and other worlds made to live, Earth restored), the Concord (an assembly of the whole
  Solar System), the Chronicle (the memory of humankind kept for deep time) - each a new victory with visible
  stations on the way, plus the **Great Filters**: late crises a civilization must survive.
* **Movement III - the areas the pack never touched.** Units in every era (the pack has 44 against the mod's
  2,000), promotions (none so far), religions, corporations, specialists, a new city property, native cultures,
  animals, improvements, espionage missions, projects, a new category of civics.

The whole round is one design: what a civilization built in the Bronze Age (a thread's early buildings, its
capstone) still counts when it chooses its destiny.

### 1.1 Batches

| code | what | brief | section |
|---|---|---|---|
| CA CB CS CT CI CL CF CM CW CV CD CH CR CU CP CZ CG CC CO CN | the 20 threads (technologies' texts, buildings, wonders, capstone) | `r8\AUTHOR_BRIEF_R8.md` | 4 |
| DS DV DG DC DK | the destinies: the Swarm, the Voyage, the Garden, the Concord, the Chronicle | `r8\AUTHOR_BRIEF_R8.md` | 5 |
| DF | the Great Filters (crises) | `r8\AUTHOR_BRIEF_R8.md` | 5.7 |
| DA | destiny core: victories, Python (`HzCrescendo.py`), catch-up event, re-homes file | `r8\PYTHON_SPEC_R8.md` | 5, 13 |
| VP VA VB | civics: new category "Purpose" (VP), 34 civics in the 17 live categories (VA, VB) | `r8\AUTHOR_BRIEF_R8.md` | 10 |
| ZD ZE ZF ZG | stories: three per thread | `r8\AUTHOR_BRIEF_R8.md` | 11 |
| MA MB MC MD MS MU | units by age, the Fleet of Sol (MS), culture units for the pack's civilizations (MU) | `r8\AUTHOR_BRIEF_R8.md` | 6 |
| NS NT NV | promotions: space lines (NS), traditions (NT), role lines (NV) | `r8\AUTHOR_BRIEF_R8.md` | 7 |
| FA FB FC | six religions (FA, FB), eight corporations (FC) | `r8\AUTHOR_BRIEF_R8.md` | 8 |
| YP YS YE | the Preparedness property (YP), three specialists (YS), espionage missions (YE) | `r8\AUTHOR_BRIEF_R8.md` | 9 |
| WA WC WI WT | animals (WA), native cultures (WC), improvements and routes (WI), living worlds (WT) | `r8\AUTHOR_BRIEF_R8.md` | 12 |
| JA | projects of all ages | `r8\AUTHOR_BRIEF_R8.md` | 12.5 |
| XA | "Almanac": buildings and wonders for themes no thread owns | `r8\AUTHOR_BRIEF_R8.md` | 12.6 |
| KY | generated guide pages for round 8 | (tools) | - |

The technologies themselves are emitted by the weave tool into round 7's tech file (batch TX stays the tech unit);
you never write technology XML.

### 1.2 Tone and text rules

As in every round: true, concrete, plain. `ROUND7_GUIDE.md` "Tone" applies word for word (real history with its
real places - more than one where that is the truth; future content is hard science fiction told soberly, real
proposals under their real names, no faster-than-light travel, no aliens, nothing from novels, films or games; no
living private persons; no brands as item names; ASCII only; no `%`, `<`, `>`, `&`, no long dashes). Add for
round 8: religions that are practised today are described with respect and from their own sources; texts about
weapons, crime, disease and surveillance read like museum labels (what it was, what it changed), never like
instructions.

### 1.3 Naming (binding - tools, art and tests derive file names from these)

`<NAME>` is upper-case ASCII with underscores, unique across the whole pack and different from every existing
Type. Display names must not collide with ANY existing display name of ANY kind: search
`content\r8\names_existing_r8.tsv` (20,649 names: every Type and display name in the game today, rounds 1-7
included, dead content too) before you name anything, and search the other round-8 batches' staged files for
kinds that are being written at the same time (`python content\r8\research\coordinator\names_r8.py <name>` does
both once it exists; until then grep `HZ\staging\[A-Z][A-Z]\`).

| thing | Type | text keys | art id (lower case) |
|---|---|---|---|
| technology | `TECH_HZ_<NAME>` (fixed by the plan) | `TXT_KEY_TECH_HZ_<NAME>`, `_PEDIA`, `_QUOTE`, `_STRATEGY` | `hz_tech_<name>` icon |
| building | `BUILDING_HZ_<NAME>` | `TXT_KEY_BUILDING_HZ_<NAME>`, `_PEDIA`, `_STRATEGY` | `hz_<name>` icon; wonders also a splash |
| unit | `UNIT_HZ_<NAME>` | as rounds 2-4 | `hz_<name>` icon |
| promotion / line | `PROMOTION_HZ_<NAME>` / `PROMOTIONLINE_HZ_<NAME>` | `TXT_KEY_PROMOTION_HZ_<NAME>` (+ `_PEDIA` one paragraph) | `hz_promo_<name>` icon |
| unit combat | `UNITCOMBAT_HZ_<NAME>` | `TXT_KEY_UNITCOMBAT_HZ_<NAME>` | `hz_ucombat_<name>` icon |
| civic | `CIVIC_HZ_<NAME>` | as round 7 | `hz_civic_<name>` icon |
| religion / corporation | `RELIGION_HZ_<NAME>` / `CORPORATION_HZ_<NAME>` | as the template | `hz_rel_<name>`, `hz_corp_<name>` (icon + glyph) |
| specialist | `SPECIALIST_HZ_<NAME>` | as the template | `hz_spec_<name>` icon |
| project | `PROJECT_HZ_<NAME>` | as batch PJ | `hz_proj_<name>` icon + splash |
| improvement / build / route / feature | `IMPROVEMENT_HZ_`, `BUILD_HZ_`, `ROUTE_HZ_`, `FEATURE_HZ_<NAME>` | as batches OT, TR, AN | `hz_impr_<name>` icon (+ model request) |
| event trigger / choice | `EVENTTRIGGER_HZ_<B>_<...>` / `EVENT_HZ_<B>_<...>_1..3` | as rounds 4-7 | `hz_<b>_<name>` event picture |

**Types fixed in advance** (use them exactly; they let batches refer to each other before the other batch exists):

* Thread capstones: `BUILDING_HZ_CAPSTONE_<THREAD>` with THREAD = ARENA, BRUSH, STAGE, TALE, INN, LENS, FLASK,
  MINE, WHEEL, WING, SEAL, SHADOW, WALL, BELL, ALTAR, BEAST, GROVE, CLOUD, HOME, MIND (display name is yours).
* Tradition promotions (batch NT): `PROMOTION_HZ_TRADITION_<THREAD>`, same twenty names.
* Specialists (batch YS): `SPECIALIST_HZ_ENVOY`, `SPECIALIST_HZ_ATHLETE`, `SPECIALIST_HZ_WARDEN` (display name
  "Civil Warden": a live hunter unit is called "Warden").
* Property (batch YP): `PROPERTY_HZ_PREPAREDNESS`.
* Victories (batch DA): `VICTORY_HZ_VOYAGE`, `VICTORY_HZ_GARDEN`, `VICTORY_HZ_CONCORD`, `VICTORY_HZ_CHRONICLE`.
* Stations of the destinies: section 5.2. Vote source `DIPLOVOTE_HZ_SOL_ASSEMBLY`, its building
  `BUILDING_HZ_SOL_ASSEMBLY`. Civic category `CIVICOPTION_HZ_PURPOSE`.

### 1.4 Files, generators, validation (all batches)

As `ROUND7_GUIDE.md` "Files per thread batch": `HZ\staging\<B>\Modules\Horizons\Horizons_<B>_CIV4<Kind>Infos.xml`
(the file-name suffix after `_CIV4` decides the kind: use exactly the root named in your facts file's template),
`HZ\staging\<B>\XML\GameText\Modules\Horizons\Horizons_<B>_CIV4GameText.xml`, `_work\gen_<b>.py` (ONE table holds
every name, number and text; the XML is written from it - never hand-edit the XML), `_work\verify_<b>.py` (the
rules of your batch), `art_<B>.tsv`, `notes_<B>.md` (decisions, doubts, the SOURCES of your facts and quotations),
and where your section says so `rehome_<B>.tsv`, `gp_names_<B>.tsv`, `hints_<B>.json`, `techs_<B>.tsv`.
Run `python HZ\tools\hz_validate.py HZ\staging\<B>` (read-only) until 0 errors; the tools engineer is teaching the
validator the round-8 kinds while you write - if an error is plainly the tool not knowing a new kind or a Type of
another round-8 batch (a fixed Type of 1.3, a technology of the plan), list it in your notes and go on. Costs: the
mod's cost table (`HZ\survey\house_cost_rule.txt`: ordinary x1, National Wonder x2, World Wonder x6, project x8) at
the technology's `cost_col` (from `content\r8\TECH_PLAN_R8.tsv` for new technologies, `content\r7\cost_columns.tsv`
or `content\r8\cost_levels_r8.tsv` for live ones) - never at the live grid column. Units: the column's median unit
cost in `cost_levels_r8.tsv`, adjusted by strength against live units of the same role.

---------------------------------------------------------------------------------------------------------------------

## 2. The technology plan

`content\r8\TECH_PLAN_R8.tsv` is **authoritative** for every new technology: Type, display name, era, grid cell,
cost, `cost_col`, prerequisites and the technologies that require it (rows with `round` 8; the 141 round-7 rows are
there unchanged). Until the architect has delivered it, `content\r8\TECH_DRAFT_R8.tsv` (the coordinator's picks)
and the scouts' pages `content\r8\scout\<domain>.md` tell you what each technology is and why it sits where it
does; names and Types in the draft are final unless the coordinator says otherwise, cells and costs are not.

| code | thread | scope | destiny it feeds | technologies (era) |
|---|---|---|---|---|
| CA | the Arena | sport, games of skill and chance | Chronicle | Ball Games (Anc), Playing Cards (Med), Horse Racing (Ren), Sports Federations (Ind), Electronic Games (Ato), Game-Playing Machines (Inf), Robot Leagues (Nan) |
| CB | the Brush | the visual arts | Chronicle | Figurines (Pre), Fresco Painting (Anc), Landscape Painting (Med), Public Museums (Ren), Lithography (Ren), Comics (Ind), Generative Art (Inf) |
| CS | the Stage | theatre and spectacle | Chronicle | Ritual Masks (Pre), Puppetry (Cla), Mystery Plays (Med), Stagecraft (Ren), Variety Theatre (Ind), Immersive Cinema (Ato) |
| CT | the Tale | literature and the written story | Chronicle | Epic Poetry (Anc), Historiography (Cla), Translation Movement (Med), The Novel (Ren), Folklore Studies (Ren), Science Fiction (Ind), Deep-Time Archives (Nan) |
| CI | the Inn | hospitality and travel for pleasure | Chronicle | Public Baths (Anc), Merchant Inns (Med), Grand Tour (Ren), Seaside Resorts (Ind), Package Tours (Ind), Theme Parks (Ato), World Heritage (Ato) |
| CL | the Lens | optics and the sciences of seeing | Voyage | Catoptrics (Cla), Achromatic Lenses (Ren), Spectroscopy (Ind), Electron Microscopy (Ato), Photolithography (Ato), Adaptive Optics (Inf), Exo-Earth Imaging (Nan) |
| CF | the Flask | chemistry | Swarm | Perfumery (Anc), Mineral Acids (Med), Pneumatic Chemistry (Ren), Heavy Chemicals (Ind), Periodic Law (Ind), Petrochemicals (Ato), Molecular Machines (Nan) |
| CM | the Mine | mining and geology | Swarm | Fire-Setting (Anc), Mine Drainage (Med), Silver Amalgamation (Ren), Oil Drilling (Ind), Open-Pit Mining (Ind), Ocean-Floor Mining (Inf), Mercury Disassembly (Tra) |
| CW | the Wheel | land transport | Garden | Sledges (Pre), Turnpike Roads (Ren), Electric Tramways (Ind; Type `TECH_HZ_STREETCARS`), Traffic Control (Ato), High-Speed Rail (Ato), Electric Vehicles (Inf), Pressurized Rovers (Nan) |
| CV | the Wing | flight | Voyage | Kites (Med), Aerodynamics (Ind), Airlines (Ato), Air Traffic Control (Ato), Reusable Launchers (Inf), In-Space Assembly (Nan), Cycler Orbits (Tra) |
| CD | the Seal | administration and statecraft | Concord | Census (Anc), Provincial Administration (Cla), Chancery (Med), Resident Embassies (Ren), International Organizations (Ind), E-Government (Inf), Commons Governance (Nan), Interplanetary Federalism (Ste) |
| CH | the Shadow | intelligence, policing, security | Filters | Spycraft (Cla), Cryptanalysis (Med), Modern Policing (Ind), Secret Services (Ind), Signals Intelligence (Ato), Space Domain Awareness (Inf), Post-Quantum Cryptography (Nan) |
| CR | the Wall | fortification and defence works | Filters | Fortification (Anc), Castle Building (Med), Bastion Fortification (Ren), Integrated Air Defense (Ato), Missile Defense (Inf), Asteroid Deflection (Inf), Directed-Energy Deflection (Tra) |
| CU | the Bell | public safety and disaster | Filters | Famine Relief (Cla), Quarantine (Med), Building Codes (Ind), Sea Rescue (Ato), Civil Defense (Ato), Space Weather Forecasting (Inf), Existential Risk Studies (Inf), Civilizational Refuges (Nan) |
| CP | the Altar | religion and philosophy as ideas | Concord | Asceticism (Anc), Scholasticism (Med), Toleration (Ren), Comparative Religion (Ind), Cosmism (Ind), Bioethics (Ato), Astroethics (Ste) |
| CZ | the Beast | people and animals | Garden | Honey Hunting (Pre), Draught Animals (Anc), Menageries (Anc), Zoological Gardens (Ren), Ethology (Ato), Rewilding (Inf), Assisted Migration (Tra) |
| CG | the Grove | horticulture and designed landscapes | Garden | Paradise Gardens (Cla), Glasshouses (Ren), Landscape Gardens (Ren), Silviculture (Ren), Public Parks (Ind), Gene Banks (Ato), Ecopoiesis (Tra) |
| CC | the Cloud | weather and climate | Garden | Wind Rose (Cla), Rain Gauges (Med), Climatology (Ind), Upper-Air Soundings (Ato), Atmospheric Chemistry (Ato), Solar Geoengineering (Nan), Planetary Climate Engineering (Tra) |
| CO | the Home | domestic life and city services | Garden | Window Glass (Cla), Water Closets (Ren), Home Appliances (Ind), Air Conditioning (Ind), Suburbia (Ato), Home Automation (Inf), Grown Architecture (Nan) |
| CN | the Mind | the study of mind, thinking machines | Chronicle | Memory Arts (Cla), Psychiatry (Ren), Neurology (Ind), Psychoanalysis (Ind), Cognitive Science (Ato), Artificial Intelligence (Ato), Language Models (Inf), Memory Prostheses (Nan), Machine Ethics (Nan) |
| DS | the Swarm's road | stellar industry | Swarm | Gossamer Structures (Tra), Interplanetary Power Beaming (Ste), Swarm Orchestration (Ste), Stellar Husbandry (Ste) |
| DV | the Voyage's road | leaving for other stars | Voyage | Interstellar Precursors (Tra), Worldship Societies (Ste), Interstellar Deceleration (Ste), Interstellar Laser Links (Ste), Embryo Colonization (Ste) |
| DG | the Garden's road | living worlds | Garden | Artificial Magnetospheres (Tra), Volatile Import (Ste), Earth Restoration (Ste), Guided Succession (Ste) |
| DC | the Concord's road | governing Sol together | Concord | Weighted Representation (Ste), Verification Regimes (Ste), Stellar Commons (Ste), Perpetual Peace (Ste) |
| DK | the Chronicle's road | memory for deep time | Chronicle | Deep-Time Semiotics (Tra), Living Heritage (Ste), Millennial Institutions (Ste), Ancestral Reconstruction (Ste) |
| DF | the Great Filters | surviving | Filters | Value Alignment (Tra), Habitat Biosecurity (Tra), Orbital Debris Remediation (Tra), Replicator Safeguards (Ste), Existential Security (Ste) |
| FA FB | six founding technologies of the new religions | leaves, like all 29 live religion technologies | - | see section 8 |

(If this table and the plan ever disagree, the plan wins - tell the coordinator.)

---------------------------------------------------------------------------------------------------------------------

## 3. Hooks that tie the round together (every author reads this)

1. **Capstones count at the end.** Every thread has one capstone National Wonder (4.3). The Chronicle counts how
   many capstones (round 7's 19 and round 8's 20) a civilization owns; each destiny's first station needs two named
   capstones (5.2). So a capstone must be buildable in any era after its technology and must never obsolete.
2. **Traditions.** Each capstone gives units trained in its city the promotion `PROMOTION_HZ_TRADITION_<THREAD>`
   (batch NT writes the promotions and decides which unit kinds qualify; the capstone only carries the tag - 4.3).
3. **Three new specialists.** Envoy (diplomacy: espionage and culture; threads Seal, Altar, Tale; destiny Concord),
   Athlete (happiness and culture; Arena, Stage, Inn), Warden (Preparedness and health; Bell, Wall, Shadow). Authors
   of those batches give one or two slots (`SpecialistCounts`) on two or three fitting buildings. Nobody else uses
   them.
4. **Preparedness**, a new city property (batch YP): how ready a city is for disaster. Raised by buildings of the
   threads Bell, Wall, Shadow, Cloud and Home that would really do so (a fire station, a levee, a storm-warning
   office, a shelter), lowered by size. Its levels give small bonuses, and the Great Filters and the round's
   disaster stories ask for it. Those five thread authors put a source on at least four buildings each, using the
   block in section 9.1 - behind ONE switch in the generator (`USE_PREPAREDNESS = True`), because the property is
   new to the engine and will be probed in the game before the install; if the probe fails the switch goes off.
5. **Old games.** The player's own game is a 161-city empire in the Transhuman era on a Solar System map with Mars
   (446 plots), Venus and the Moon; it gets everything in this round at once. Nothing may fire a burst of popups
   (stories are paced, 11), nothing may take away what a player has, and anything that changes the map or asks a
   price is offered as a choice.

---------------------------------------------------------------------------------------------------------------------

## 4. Threads (batches C?)

Everything in `ROUND7_GUIDE.md` from "Files per thread batch" to "Art requests" and "Hand back" holds for a
round-8 thread - your technologies' row in `techs_<B>.tsv` and their four texts, buildings, wonders, re-homes,
units, small things, art requests - with these changes:

### 4.1 Quotas

For a thread with T technologies: ordinary buildings round(1.3 T) with at least one for EVERY technology; World
Wonders round(0.6 T); National Wonders: the capstone, plus one more if the thread has a famous institution that is
not a World Wonder; units 0 to 2 (4.4). Your task may adjust them.

### 4.2 Themes you own

`content\r8\pack_topics_r8.md` Part 2 lists 70 themes that neither the mod nor the pack covers, each with unused
example names and the live items that touch it. These are yours to use (read the "live hits" before you design):

| thread | themes |
|---|---|
| CA Arena | G02 play of the first peoples, G19 tournaments and heraldry, G20 martial arts, G70 board and card games |
| CB Brush | G04 ivory and figurines, G18 calligraphy, comics, illustration |
| CS Stage | G17 puppets and the circus |
| CT Tale | G22 translators and dictionaries, G49 lending libraries, G50 literary life, G52 newspapers, G56 archaeology |
| CI Inn | G13 eating out, G53 world's fairs, G58 hill stations |
| CL Lens | G51 photography |
| CF Flask | G29 teeth and pills, G42 heavy chemistry, G57 atoms for peace |
| CM Mine | G10 goldsmiths and gem cutters, G14 coinage, G41 gas, oil wells, pipelines, G59 divers and the deep sea |
| CW Wheel | G34 coaching and turnpikes, G35 trams, buses, funiculars |
| CV Wing | G36 civil aviation |
| CD Seal | G06 records before paper, G08 state ceremony, G09 weights and measures, G33 posts before the telegraph, G54 elections and assemblies |
| CH Shadow | G40 codebreakers and spymasters, G61 cyber defence |
| CR Wall | G39 quartermasters and remounts |
| CU Bell | G15 bells and foundries, G30 fire brigades, G31 lifeboats, G32 insurance, G45 flood and disaster defence, G48 relief and charity |
| CP Altar | G23 faculties and professional schools |
| CZ Beast | G05 herders, G21 falconry, kennels, studs |
| CG Grove | (gardens and parks are themselves open ground) |
| CC Cloud | (weather offices and observatories are open ground) |
| CO Home | G11 joiners, G12 wash houses and barbers, G26 birth and childhood, G43 heating and cooling, G44 street lighting, G46 company towns, G55 architects and town planning |
| CN Mind | G27 disability, sign and touch, G28 medicine of the mind |

Batch XA owns G03, G07, G16, G24, G25, G47, G60; batch WI owns G01 and G67; unit batches own G37, G38, G64; the
civics batches own G62, G63; batch JA owns G68, G69. Do not take a theme another batch owns.

### 4.3 The capstone

`BUILDING_HZ_CAPSTONE_<THREAD>` - a National Wonder that crowns the thread: the guild hall, academy, federation or
institute of the craft (real institutions preferred). Rules as round 7's capstone (ROUND7_GUIDE "Buildings and
wonders" rule 7: a technology in the middle or later part of the thread; needs copies of two or three of the
thread's own ordinary buildings in the empire through `PrereqAmountBuildings`, at least one of which never
obsoletes; strengthens those buildings everywhere), and in addition:
* no `ObsoleteTech`, no replacement, `bNeverCapture` as live National Wonders have it;
* it carries the tradition promotion for units trained in its city - exactly this block (ENGINE_FACTS_R8_UNITS 5.3):
  `<FreePromoTypes><FreePromoType><PromotionType>PROMOTION_HZ_TRADITION_<THREAD></PromotionType></FreePromoType></FreePromoTypes>`
  behind a generator switch `USE_TRADITION = True` (the promotion comes from batch NT). No condition is needed:
  the engine gives a building's free promotion only to units the promotion is valid for
  (`HZ\staging\NT\capstone_tag_NT.md`). **Schema order matters:** put the block immediately before
  `<MapCategoryTypes>` in the building entry (`C2C_CIV4BuildingsSchema.xml` line 1024). Which units qualify is in
  `HZ\staging\NT\traditions_NT.tsv`.

### 4.4 Units, specialists, Preparedness

* Units: where a technology plainly brings one the mod lacks (a fire engine, a lifeboat, a mail coach, an air
  ambulance, a balloon corps). Recipe: section 6 and its facts file. Name what it upgrades from and to.
* Specialist slots and Preparedness sources: section 3, items 3 and 4.
* A thread's late buildings may serve space cities (map categories as `ROUND3_GUIDE.md` and the round-1 space
  batches do it). Threads whose last technologies are Nanotech or later should have at least two.

### 4.5 Re-homes

As round 7 ("Re-homes"), with `python HZ\tools\rehome_check.py <existing Type> <your technology>` for each
proposal. **That tool does not know round-8 technologies yet** (it answers "cannot be answered (unknown
technology)"): check the dependants by hand (live XML; columns and `cost_col` from `TECH_PLAN_R8.tsv`), write
`VERDICT (manual): ...` in `why`, and go on - a round-8 version (`HZ\content\r8\tools_wip\rehome_check_r8.py`,
coming) will re-check every row of every `rehome_<B>.tsv` before anything is applied. The scouts' pages already name existing buildings whose subject is one of your technologies (their
current technology is given there) - start from those. C2C has NO espionage, fortification, census or policing
technology today, so spy, wall and police buildings sit on unrelated technologies: the Shadow, Wall, Seal and Bell
authors should look especially hard. Never re-home religious buildings, palace buildings, anything on `TECH_DUMMY`,
anything the mod's Python names, or a building of rounds 1-7 of this pack that another round-8 batch also wants
(ask the coordinator).

### 4.6 Who owns what (contested subjects)

Board games, chess, Go, the Olympic revival, stadiums, racecourses -> CA; museums, galleries, academies of art,
print shops for pictures -> CB; theatres, circuses, film studios and cinemas -> CS (music halls as places of variety
-> CS; anything whose point is music stays round 7's); libraries, newspapers, publishers, book fairs, archives of
literature, archaeology -> CT; inns, baths as places of leisure, hotels, resorts, restaurants, fairs and
exhibitions, parks for amusement -> CI; observatories' instruments, cameras, microscopes, chip fabs -> CL (the
observatories themselves exist in number: check); chemical works, pharmacies as chemistry, refineries -> CF; mines,
mints as users of metal, oil fields, gem cutters -> CM; roads, coaches, trams, motorways, railways after 1950 -> CW;
airfields, airlines, launch sites' civil side -> CV; censuses, archives of state, posts, embassies, parliaments'
offices, international bodies -> CD; spies, police, codebreakers, security -> CH; walls, castles, fortresses, air
and missile defence, planetary defence -> CR; fire, flood, rescue, relief, insurance, warning, shelters -> CU;
schools of theology and philosophy, places of toleration, ethics bodies -> CP (no temples of living religions);
zoos, kennels, falconry, veterinary schools, reserves for animals -> CZ; gardens, glasshouses, forests, parks,
seed and gene banks -> CG (round 7's Svalbard vault exists); weather and climate offices, storm warning as science
-> CC (warning as public safety -> CU); houses, plumbing, appliances, housing estates, town planning -> CO;
asylums, clinics of the mind, laboratories of psychology, AI institutes -> CN. If your idea sits in another
thread's list, pick a different one. Round 7's lists (ROUND7_GUIDE "Who owns what") still protect its threads'
subjects: do not rebuild what round 7 built - search the names file.

---------------------------------------------------------------------------------------------------------------------

## 5. The Five Destinies (batches D?)

Facts: `content\r8\ENGINE_FACTS_R8_ENDGAME.md` (victories, votes, projects, the live endgame, templates 8a-8d) and
`ENGINE_FACTS_R8_WORLD.md` (the map, terraforming). Read the verdicts of both.

### 5.1 How a destiny works

* A destiny is a **victory** (`VICTORY_HZ_*`, batch DA) whose conditions are building thresholds: the team must
  own each of the destiny's **stations**. The game's own victory screen then shows every station with the
  player's count and the best rival's - the progress display comes for free. No `VictoryPrereq` on any building
  (the content must work in games where the victory is switched off); `iVictoryDelayTurns` 0; never project
  thresholds.
* A station is a building of one of two kinds. **Built stations** are National Wonders (several civilizations can
  each have one) with real effects, so that the AI builds them too. **Granted stations** ("markers") stand for
  something that is not a building - worldships departed, plots turned green, an election won. They have
  `iCost -1` (cannot be built), no technology, `bNeverCapture`, `bNukeImmune`, are put into the capital by the
  round's Python (`HzCrescendo.py`, batch DA) when the condition holds, and stay. A marker's display name says what
  was achieved and its help text says exactly what the condition is.
* The last station is the **finale**: a World Wonder with a splash picture, cost about 150,000 (the Dyson Swarm
  Coordinator costs 160,000), `iHurryCostModifier 10000`, which requires the other stations in the empire
  (`PrereqAmountBuildings`, count 1 each, `bForceNoPrereqScaling`). Completing it wins the victory at the end of
  that turn; where the victory is switched off it is simply the greatest wonder of the game, so give it effects
  worth its price (empire-wide happiness, culture, a golden age, free great people - what fits).
* The Dyson Swarm (existing victory, its Coordinator) is NOT changed. Batch DS adds to its road, nothing to its
  conditions.
* **Mastery games - the player's own game is one** (ENDGAME section 10): while the Mastery victory is switched on,
  no other victory ends the game; a team that meets a destiny's conditions is recorded for good
  (`CyTeam.getVictoryCountdown(v) >= 0`) but sees nothing and gains no Mastery points. So every finale carries its
  own ending: the **Epilogue**, a chronicle event (`EVENTTRIGGER_HZ_<B>_EPILOGUE`, pure XML: `iWeight -1`, not
  recurring, `bPickCity` + `BuildingsRequired` = the finale, NOT paced by any wrapper) that fires on the turn the
  finale is completed, tells the destiny's ending in a page of prose, and grants a lasting reward: an event-only
  building (`iCost -1`, granted by the event) with strong empire-wide effects - never `iTechPercent`, never
  `setWinner`. Batch DA patches the victory screen so that the destinies and their stations are listed in Mastery
  games too. `VictoryPrereq` is never used on any round-8 building (it would lock a building once its victory is
  met).

### 5.2 Stations (Types and display names are fixed; the author writes texts, effects, art briefs)

| destiny | # | Type | display name | kind | condition (Python for markers) / prerequisites (built) |
|---|---|---|---|---|---|
| Voyage | 1 | `BUILDING_HZ_VOYAGE_CARTOGRAPHY` | Institute of Stellar Cartography | built NW | technology Exo-Earth Imaging; capstones LENS and WING in the empire |
| | 2 | `BUILDING_HZ_VOYAGE_PRECURSORS` | Precursor Probe Program | built NW | technology Interstellar Precursors; station 1 |
| | 3 | `BUILDING_HZ_VOYAGE_FLEET_AWAY` | The Fleet Is Away | marker | the team owns at least 4 Departure Halls (round 6's six + batch DV's six seedship halls) |
| | 4 | `BUILDING_HZ_VOYAGE_LANDFALL` | Word of Landfall | marker | 40 turns (at Normal speed, scaled) after station 3 was granted |
| | 5 | `BUILDING_HZ_VOYAGE_FINALE` | Beacon of the Daughter Worlds | finale WW | stations 1-4 |
| Garden | 1 | `BUILDING_HZ_GARDEN_INSTITUTE` | Institute of Planetary Ecology | built NW | technology Ecopoiesis; capstones GROVE and CLOUD |
| | 2 | `BUILDING_HZ_GARDEN_RESTORATION` | The Great Restoration | built NW | counts of live Earth-restoration buildings (author picks three kinds, one never obsolete); station 1 |
| | 3 | `BUILDING_HZ_GARDEN_GREEN_MARS` | The Greening of Mars | marker | plots of `TERRAIN_GREEN_MARS` inside the team's borders >= the larger of 12 and a quarter of all Martian land plots of the map |
| | 4 | `BUILDING_HZ_GARDEN_LIVING_WORLDS` | Three Living Worlds | marker | the team owns at least 3 of the 16 live "Terraformed <body>" World Wonders |
| | 5 | `BUILDING_HZ_GARDEN_FINALE` | The Garden of Worlds | finale WW | stations 1-4 |
| Concord | 1 | `BUILDING_HZ_CONCORD_ENVOYS` | School of Interplanetary Envoys | built NW | technology Commons Governance; capstones SEAL and ALTAR |
| | 2 | `BUILDING_HZ_CONCORD_SPEAKER` | First Speaker of Sol | marker | a player of the team is the elected head of the Sol Assembly |
| | 3 | `BUILDING_HZ_CONCORD_CHARTER` | The Charter of Sol | marker | at least 4 of the 6 Charter resolutions of the Assembly are in force while the team holds the First Speaker |
| | 4 | `BUILDING_HZ_CONCORD_OPEN_SKIES` | Open Skies | marker | the team is at war with nobody and has open borders with at least half of the living civilizations it knows |
| | 5 | `BUILDING_HZ_CONCORD_FINALE` | The Concord of Sol | finale WW | stations 1-4 |
| Chronicle | 1 | `BUILDING_HZ_CHRONICLE_HALL` | Hall of the Ages | built NW | technology Deep-Time Archives; capstones TALE and BRUSH |
| | 2 | `BUILDING_HZ_CHRONICLE_CRAFTS` | The Crafts Remembered | marker | the team owns at least 20 of the 39 thread capstones of rounds 7 and 8 |
| | 3 | `BUILDING_HZ_CHRONICLE_WONDERS` | The Wonders Kept | marker | the team owns at least 30 World Wonders, among them two or more from each of nine different eras |
| | 4 | `BUILDING_HZ_CHRONICLE_FINALE` | The Long Chronicle | finale WW | stations 1-3; the victory also asks for three cities of legendary culture (a native condition of the victory) |

Helpers that are not stations: `BUILDING_HZ_SOL_ASSEMBLY` (World Wonder, batch DC: creates the vote source, any
civilization may build it first), `BUILDING_HZ_SWARM_FOUNDRY` "Foundry of the Swarm" (National Wonder, batch DS;
capstones FLASK and MINE), `BUILDING_HZ_FILTERS_VIGIL` "The Long Vigil" (National Wonder, batch DF; capstones WALL
and BELL).

### 5.3 What each destiny batch holds

* its late technologies (plan rows of its thread code): `techs_<B>.tsv` + four texts each, as a thread;
* its stations (5.2) and helpers;
* 6 to 8 ordinary buildings and 3 or 4 World Wonders on its technologies - the working parts of the road (yards,
  observatories, plants, academies, archives), most of them for space cities; costs by `cost_col`, space buildings
  `iHurryCostModifier 10000`;
* a **megaproject chain** of 3 projects (`PROJECT_HZ_<B>_...`, team projects, each requiring the one before through
  `PrereqProjects`, each with one empire-wide effect from the short list in ENGINE_FACTS_R8_ENDGAME 4b; template
  8d) - the great undertakings on the road. Projects cannot require buildings or be required by them: tie them to
  the road by technology only;
* 6 **chronicle events**: one-time milestones in the manner of round 1's "Sol Chronicle" (batch EV: `iWeight -1`,
  fire when a building exists, one free choice, a `bGlobal`-style world message so rivals hear of it) - one for each
  station and two for the road's great moments;
* where it fits, units (6): DV writes six **seedships** (smaller, later, cheaper sisters of round 6's worldships,
  one per further target star, world-limited, with the same one-way Depart action and a Departure Hall each -
  copy batch AX's pattern exactly, `HZ\staging\AX`); DS two or three industrial craft;
* DC also writes the **Sol Assembly**: vote source `DIPLOVOTE_HZ_SOL_ASSEMBLY` (template 8c), a secretary vote
  ("First Speaker of Sol"), and six Charter resolutions built from the engine's fixed effects (open borders, free
  trade, one extra trade route, no nuclear weapons, a defensive pact, one forced civic of round 8's plan); NO
  `bVictory` vote (a victory vote of any source wins every diplomatic victory and is forbidden under one of the
  mod's game options - ENDGAME 3b);
* guide text: two concept pages (what the destiny is; how to walk its road) as round 1's "Sol" pages (batch PD).

### 5.4 The Voyage (DV)

Live today (round 6, ENDGAME 5c): six World Wonders of the outbound road, the Worldship Yard, six world-limited
worldships that depart for good and leave a Departure Hall each, eight letters from the fleet. The Voyage makes
that a destiny: survey the target stars, send the precursors, send the fleet (four ships of twelve - the six
worldships and your six seedships), wait for word of landfall, build the beacon that keeps the daughter worlds in
the story of humankind. Travel takes generations at a few percent of light speed; say so.

### 5.5 The Garden (DG) and living worlds (WT)

Live today (WORLD 2): worker builds that turn Martian and lunar plots into `TERRAIN_GREEN_MARS` /
`TERRAIN_GREEN_MOON`; sixteen "Terraformed <body>" World Wonders with long local prerequisites; round 7's Carbon
Capture, De-Extinction, Closed Ecosystems, Planetary Sunshades. Nothing in the game needs or rewards green terrain
yet. DG writes the road (stations, the institutes, restoration buildings on Earth); batch WT writes what grows on
the new land: improvements and buildings that REQUIRE green terrain (forests, farms, lakes under open sky),
features for Venus and the ice moons (never change land to water or water to land - the engine destroys a city on
such a plot), so that turning Mars green pays long before the finale.

### 5.6 The Concord (DC) and the Chronicle (DK)

* Concord: the Sol Assembly meets like the mod's United Nations but belongs to the Stellar age; being elected its
  First Speaker needs votes (population) and goodwill (the AI votes for those it likes). The road rewards peace:
  envoys (the new specialist), embassies in space cities, treaties as projects.
* Chronicle: the legacy of everything a civilization made. Its markers count capstones and World Wonders of many
  eras, so its own buildings are the places where memory is kept: archives, museums of whole ages, restoration
  workshops, the reading rooms of deep time. The mod has the 10,000 Year Clock and the Encyclopedia Galactica as
  World Wonders: build beside them, do not repeat them.

### 5.7 The Great Filters (DF)

Twelve crises between the Atomic era and the end, each a small story in three beats: a **warning** (popup, no
effect), some turns later the **trial** (what happens depends on what the civilization has: Preparedness in its
cities, named buildings of the Wall / Bell / Shadow threads, a technology), then a **lesson** (a granted building,
`iCost -1`, with a small lasting bonus if the trial was passed; a bearable loss if it was not - unhappiness for a
while, a damaged building, lost food or gold; never a city, never population in more than one city, nothing a
161-city empire feels as a wall of popups). The list (the author may replace two): nuclear brinkmanship; a
pandemic; an ozone or climate tipping point; a geomagnetic superstorm; a Kessler cascade in low orbit; an engineered
pathogen scare; a rogue trading algorithm; an asteroid on a collision course; a self-replicator accident in the
belt; a machine mind that will not be switched off; a habitat blowout; the long quiet (why does nobody answer?).
The first warning a civilization ever gets offers a choice for the whole game: face the Filters or decline them
(markers `BUILDING_HZ_FILTERS_ACCEPTED` / `BUILDING_HZ_FILTERS_DECLINED` in the capital record the answer; the AI
accepts). Pacing and the trial's test are Python (13); DF writes the events, texts, lesson buildings, "The Long
Vigil", and a few ordinary buildings on its technologies.

---------------------------------------------------------------------------------------------------------------------

## 6. Units (batches M?)

Facts and templates: `content\r8\ENGINE_FACTS_R8_UNITS.md` (verdict; 2.3 the upgrade lines; 2.4 the ranked gaps;
3 the proven method and traps; 10 what makes the AI train a unit; 11.1 templates). Recipe as batch UA of round 2
(`HZ\staging\UA`, `content\ROUND2_GUIDE.md`): clone a live unit of the same role and era, change what makes yours
different, reuse its art define's model with `fScale` of your own and your own button. Every unit states in the
notes what it upgrades from and to; upgrade edges INTO your unit from a live unit are merge entries (lists unite;
restate `FormationType` and the other tags the facts file lists). Every unit carries `MapCategoryTypes` (a unit
without them can be trained anywhere - an Earth tank on Mars). No unit whose only AI is MERCHANT / ENGINEER /
GENERAL / PROPHET / SPY unless it is meant for humans only (say so).

| batch | scope | how many | must include (gap numbers of 2.4) |
|---|---|---|---|
| MA | Prehistoric to Classical | 14 | the long gaps of 2.3 in those eras: Classical camel and elephant steps (21), a Classical transport and war galley (17), early siege (18), workers and gatherers, a recon step |
| MB | Medieval and Renaissance | 14 | Medieval / Renaissance worker (10), Renaissance caravan and merchant ship (12), siege guns (18), sea explorers (16; also the merge edge Outrigger -> Longship), boats of daily life (theme G37), sappers and pontoniers (G38) |
| MC | Industrial and Atomic | 14 | Industrial armoured car (20), hunters after the Renaissance (15), an Atomic scout (14), early-industrial artillery (18), a flame step (19), healers and police where a 12-column gap remains |
| MD | Information to Stellar, on Earth | 16 | Information tank (20), Information / Nanotech spy (6; also the merge edge Spy -> Intelligencer), criminals (7) and police (9), Information healer and worker (8, 10), a Transhuman air step (5), and the Stellar home guard: one more step for the foot, armour, robot, air and sea lines, which all end at columns 129-134 today (3) |
| MS | the Fleet of Sol: space units, Transhuman and Stellar | 22 | an escort, a monitor (bombardment), a carrier and its interceptor, a recon probe, marines that cross space, a repair tender, a hospital ship, a police cutter for space cities, civilian craft (theme G64: prospector, ice hauler, surveyor, courier, rescue tender), each role in two steps with an upgrade edge, plus six world-limited flagships named for pioneers of spaceflight who are no longer alive |
| MU | culture units for the pack's civilizations | 18 | one unit for each pack civilization that has a matching live culture (UNITS 7.2 lists them), gated exactly like live culture units by that culture's bonus |

Space hulls today have no sub-combats and so qualify for one promotion only: MS gives its units the
`UNITCOMBAT_HZ_*` sub-combats that batch NS defines (NS publishes the list in `staging\NS\subcombats_NS.tsv`
first; until then use the names in section 7).

---------------------------------------------------------------------------------------------------------------------

## 7. Promotions (batches N?)

Facts: UNITS section 5 (who may take a promotion, free sources, AI choice, saves, UI), section 6 (unit combats),
templates 11.2. A promotion must have at least one effect the AI's value function knows (5.4), or it is never
chosen; give exotic ones `AIWeightbyUnitCombatTypes`.

* **NS - space.** Sub-combats for space hulls (`UNITCOMBAT_HZ_SPACE_HULL`, `_SPACE_ESCORT`, `_SPACE_CAPITAL`,
  `_SPACE_CARRIER`, `_SPACE_CIVIL`, `_SPACE_INFANTRY`), merge entries that add them to the live space units (the
  mod's and the pack's; lists unite), and six lines of five ranks for them (gunnery, evasion, point defence,
  boarding, long patrol, damage control) - about 30 promotions.
* **NT - traditions.** The twenty `PROMOTION_HZ_TRADITION_<THREAD>` promotions (one modest, characteristic effect
  each, for the unit kinds that would really carry it: Arena - foot and mounted; Wing - air; Wall - defenders;
  Shadow - spies and recon; Bell - healers and police; Beast - mounted and hunters; Wheel - wheeled and supply;
  Mine - siege and sappers ...), plus one veteran line of three ranks for each destiny's road (earned by units of
  the Fleet of Sol and of the home guard) - about 35 promotions. First deliverable, within the first half hour:
  `staging\NT\traditions_NT.tsv` (promotion, unit combats, effect in words) so the thread authors know theirs.
* **NV - roles.** Lines of four ranks for the roles the mod's 334 lines serve worst (find them with the scripts in
  `content\r8\research\r8-res-units`): healers, police and wardens, hunters, traders and caravans, explorers by land
  and sea, workers, entertainers and the pack's troupes, missionaries - about 36 promotions.

---------------------------------------------------------------------------------------------------------------------

## 8. Faith and firms (batches F?)

Facts and templates: `content\r8\ENGINE_FACTS_R8_FAITH.md` (verdict; 1.3 everything that belongs to one religion;
2 engine limits; 3 glyph cells; 4 corporations; 6.1 / 6.2 templates; 6.3 checks).

### 8.1 Six religions (FA: the first three, FB: the last three)

| religion | era | TGA index |
|---|---|---|
| Aboriginal Dreaming (the Dreaming) | Prehistoric | 29 |
| Bon | Ancient | 30 |
| Mithraism | Classical | 31 |
| Manichaeism | Classical | 32 |
| Spiritism | Industrial | 33 |
| Gaianism | Information | 34 |

Each religion is a full C2C religion, as Shinto is (1.3): its own **founding technology** (a leaf with the live
religion technologies' tags - only the first civilization to discover it founds the religion; this is the one
place where a new technology is NOT woven into the tree, because a founding technology that other technologies
required would lock every later civilization out; you propose name, era and the one or two main-tree technologies
it hangs under in `techs_<B>.tsv` with an extra column `leaf_under`, the architect places it), the ReligionInfo
(`iTGAIndex` as above - present, unique, contiguous, or the engine erases the religion), a missionary, temple,
monastery, cathedral and the holy-city shrine as the live religions of its era have them (the shrine needs the
Great Prophet merge entry of 6.1), two further buildings that only this religion has, texts from the faith's own
sources, a glyph request (two pictures: the sign, and the sign with a star for the holy city). Living faiths
(the Dreaming, Bon, Spiritism) are described as their own communities describe them; consult and cite. Gaianism
is the reverence for the living Earth that grew out of Lovelock's hypothesis - real movements, described soberly.

### 8.2 Eight corporations (FC)

The 23 live corporations all belong to the Industrial and Atomic eras. Yours fill the rest: two of the Medieval /
Renaissance world (a merchant league, a chartered trading company - real ones that no longer exist, under their
historical names), one of the Information era, two of the Nanotech / Transhuman Solar System, three of the Stellar
age (space industry: volatiles, power, shipbuilding). Two corporations that share ANY required resource cannot sit
in one city, so build yours on resources no live corporation uses - the pack's own goods above all (round 1's
fourteen Sol trade goods, round 3's power goods, round 7's seventeen map resources; `content\BONUS_NOTES.md`,
`content\r7\ENGINE_FACTS_R7_BONUS.md`). Founding by a Great Person merge entry (4.2, the proven pattern), a
headquarters, an office building, an executive unit, low upkeep for the space firms (upkeep grows with city size
and space cities are huge), a glyph request (TGA 23-30).

---------------------------------------------------------------------------------------------------------------------

## 9. Society (batches Y?)

Facts and templates: `content\r8\ENGINE_FACTS_R8_SOCIETY.md` (verdict; properties; specialists; espionage;
section 9 templates, 9.2 = a complete new property).

### 9.1 YP - Preparedness

`PROPERTY_HZ_PREPAREDNESS`, a city-only property exactly as 9.2 sketches it (`bSourceDrain 1`, an object type on
every manipulator of the property itself, no plot propagation, a glyph request for font row 12). It rises from
buildings and Warden specialists, falls with city size (a constant drain per citizen) so that a growing city must
keep investing, and has seven levels as auto-built buildings in the manner of the education levels: two below zero
(a city caught unready: small unhappiness), five above (small health, less flammability where that property is
live, production kept in bad times). YP publishes, within the first half hour, `staging\YP\preparedness_block.md`:
the exact XML block a building uses to be a source (`<PropertyManipulators>` ... constant source of N per turn),
with the three sizes authors may use (small 2, medium 5, large 10) and what each should be reserved for.

### 9.2 YS - three specialists; YE - espionage

* YS: Envoy, Athlete, Warden (yields, great-people points towards the live great people that fit - Statesman,
  Artist or Entertainer type, Doctor or General type as the facts allow -, texts, icons). The Warden also adds
  Preparedness. Slots come only from other batches' buildings (section 3).
* YE: eight espionage missions recombining the engine's fixed effect fields into things the mod lacks, each on a
  technology of the Shadow thread or a live one, with costs in the live range.

---------------------------------------------------------------------------------------------------------------------

## 10. Civics (batches V?)

Everything in `ROUND7_GUIDE.md` "Civics" and `content\r7\ENGINE_FACTS_R7_CIVIC.md` holds, with the memory of round
7's game tests: a new civic takes the live anarchy value of its category; `iAIWeight` is per city (keep per-city
weights at 10 or below); judge the AI against a baseline. The list is fixed in `content\r8\CIVICS_PLAN_R8.tsv`
(batch, category, Type, display name, era, technology, idea) - names and Types binding.

* **VP - a new category, "Purpose"** (`CIVICOPTION_HZ_PURPOSE`): what a civilization is FOR. Fourteen civics from
  the first cities to the destinies; the default is effect-free and technology-free as round 7's new categories
  were. The last five are the destinies' civics, each helping one road.
* **VA, VB - 34 civics in the 17 live categories**, two per category, weighted to where the pack has none: the
  Transhuman and Stellar eras (space law, rights of minds - themes G62, G63), and unions and cooperatives (G47).

---------------------------------------------------------------------------------------------------------------------

## 11. Stories (batches Z?)

As `ROUND7_GUIDE.md` "Stories", for the 20 new threads: three stories per thread, 60 triggers. ZD = CA CB CS CT
CI, ZE = CL CF CM CW CV, ZF = CD CH CR CU CP, ZG = CZ CG CC CO CN. Same shape (`EVENTTRIGGER_HZ_<B>_E<nn>_<NAME>`,
three choices, once per civilization, one technology of the thread, obsolete two eras later, `bPickCity`, one free
choice, modest local effects, never `iTechPercent`), same pacing through a wrapper - for round 8 it is
`hzCrescendoStoryTurn` (batch DA provides it; the slot rule is round 7's, computed over the round-8 stories of an
era). Stories of the threads Bell, Wall, Shadow, Cloud and Home may let Preparedness decide (two of the three
choices differ in price depending on a building the city has; a Python test of the property itself only through
the wrapper `hzCrescendoPrepared` - ask the coordinator before you use it).

---------------------------------------------------------------------------------------------------------------------

## 12. World (batches W?, JA, XA)

Facts: `content\r8\ENGINE_FACTS_R8_WORLD.md` (the maps; changing plots; improvements and routes with their gaps;
animals; cultures; natural wonders; performance; the author checklists).

1. **WA - sixteen animals** the mod lacks (the facts file names candidates): each a wild unit with its spawn rules,
   the subdued form and the building families a C2C animal brings, on the model of the closest live animal whose
   model it reuses (a re-skin request for the painter: same model, new coat). Earth only.
2. **WC - twenty-four native cultures** from the facts file's list of missing peoples, Majapahit and Shawnee among
   them (two pack civilizations without one): each the culture's world-unique wonder, its culture resource, one
   culture unit, exactly as a live culture of the same region and era is built.
3. **WI - sixteen improvements and three routes** where the mod has gaps: the sea from the Classical to the
   Industrial era and late (fish weirs, salt pans, seaweed and shellfish farms, tidal works - themes G01, G67),
   tundra and ice, late Earth, Mars / Venus / Mercury / the moons after the Transhuman era, space routes after the
   Transhuman era. Each with its build, in chains that upgrade where that is natural, valued so that the AI's
   workers choose it (the rule is in the facts file), with a model request.
4. **WT - living worlds**: see 5.5.
5. **JA - fourteen projects of all ages**: great collaborative undertakings as round 2's batch PJ made them
   (`HZ\staging\PJ`), at least five of them before the Renaissance (the mod has no early project at all: a calendar
   reform, a great survey of the realm, a canon of texts ...), and the science collaborations and treaties of
   themes G68, G69. Projects only have the engine's short list of effects (ENDGAME 4b).
6. **XA - the Almanac**: 30 ordinary buildings and 10 World Wonders on LIVE technologies for the themes no thread
   owns (4.2), spread over all eras.

---------------------------------------------------------------------------------------------------------------------

## 13. Python and the engine (for information; batch DA and the engine agent do the work)

`HzCrescendo.py` grants the markers, runs the Filters, paces the stories, offers old games the new early
technologies once ("the Old Books" of round 7, second volume), and keeps every answer computable from the game's
own state (buildings owned, events fired). The game's engine gets a small fix so that victories added after a
save was made are switched on in that save - without it the player's long game would have none of the destinies
(and does not have the Dyson Swarm victory today).

---------------------------------------------------------------------------------------------------------------------

## 14. Art requests (`art_<B>.tsv`)

As `ROUND7_GUIDE.md` "Art requests" (header `id  kind  subject  brief`; every technology an `icon`; every
building and unit an `icon`; every World and National Wonder additionally a `splash`; every event trigger an
`event` picture; a brief of two or three sentences a painter who has never seen the thing can work from). New
kinds in round 8: `promo` (a promotion or unit-combat button: one bold emblem that reads at 32 pixels), `glyph`
(religion, corporation, property: a sign that reads at 16 pixels; say the one shape and the one colour),
`reskin` (subject = the live art define whose model is reused; brief = what the new coat or livery looks like),
`model` (a new static model: subject, size in plots, the three things that make it recognisable). Markers of the
destinies get an `icon` like any building.

## 15. Hand back

Your final message (at most 15 lines): the files; the validator's and your checker's last lines; counts of what
you made by kind; what you are unsure of; what the coordinator must decide. Put the table of what you made (name,
class, technology, one-line effect), the quotations with their sources and the re-home proposals with the tool's
verdicts into `notes_<B>.md`, not into the message.
