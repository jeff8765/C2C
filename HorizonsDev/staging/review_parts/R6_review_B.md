# Round 6 "Atlas" - independent review B (AA, AO, AX, AP, AQ)

Reviewer B, 2026-11-13. Scope: batches AA (Spirit of the Age), AO (outbound wonders and reports), AX (worldships),
AP and AQ (peoples) as staged at about 10:05. Nothing outside `staging\review_parts` was edited; the game was not
started. `Sources\` = `HZ\engine\c2c\Sources\` (the installed build). Helper scripts (merged index of every live
BuildingInfo / TechInfo / UnitInfo / TraitInfo ..., trigger-weight estimate, leader value ranges, text-key and Type
collision scan) are in my scratchpad `reviewB\`, not in the tree.

## Verdict

**BLOCKER 0, MAJOR 3, MINOR 20.**

No blockers. The core mechanics hold up when checked against the source: the era triggers fire once per civilization,
for humans and the AI, with no backlog and no leak; every AA tag really is player-wide; the AO and AX prerequisites all
exist, are enabled, are never obsolete before their events, and every gate terrain and feature is present on the
player's own map (`SM - Snofru Large02_V3`: 45 Mercury, 194 Jupiter, 122 Lunar Rille, 828 Trans-Neptunian plots and
216 Oort Cloud plots); the worldship Python uses only bound APIs with the right arity and the proven OU / QP hull;
the 17 leaders stay inside the live range on every AI value. There are no Type or text-key collisions with the live
mod, the installed pack or the other staged batches (944 keys, 0 clashes; 0 Type clashes); all GameText is ASCII,
with no stray `%`, `&` or duplicate keys.

The three MAJOR findings:
1. Free great people that these events and halls hand out are Earth-only units, but they appear in space cities.
2. Haiti and Gran Colombia get two or three culture lines where every live civilization gets one.
3. The worldship's `bFood` turns the yard city's whole food surplus into hammers, so the cost table in the notes is
   wrong (a minor point) - and while a ship is in the queue the city never regrows (the larger point).

The AA question asked in the brief ("is +10 percent research trivial or enormous at 3 million a turn?"): it is neither.
Spirit percentages are added to the city's `100 + sum of modifiers` (`Sources\CvCity.cpp` 11846-11876). In a megacity
that already has several hundred to a few thousand percent of research modifiers, +10 is roughly a 0.3 to 3 percent
real gain. That is in proportion with every other building and civic, and none of the 30 is dominant. The flat spirits
(+2 happiness, +3 health) are small in a 340-citizen city. That is by design and stated honestly.

---

## AA - Spirit of the Age

Verified, with no finding:
* **Firing.** `doEvents` skips NPCs only. A weight -1 trigger calls `trigger()` outside the roll and outside the
  `getElapsedGameTurns() > 0` gate (`Sources\CvPlayer.cpp` 22614-22660). The trigger is possible only while the
  gateway is known, the next gateway is not, and it has not fired yet (23030-23099). It is marked fired only in
  `applyEvent`, so a human whose popup is still open is not re-triggered after the choice. Each player is handled
  separately (no `bTeam`), so both members of a team get their own popup and building - fine, since the effects are
  per player.
* **No palace.** `pickTriggerCity` finds no active Palace, `initTriggeredData` returns NULL before any data is created
  (20956-20966), and the test repeats next turn. `BUILDING_PALACE` is the only `bCapital` building. Its "active" test
  is `!isDisabledBuilding && hasBuilding` (`Sources\CvCity.cpp` 14239-14243), and the Palace has no condition that could
  disable it.
* **Every one of the 30 effect tags is player-wide.** Each was checked in `CvPlayer::processBuilding`
  (`Sources\CvPlayer.cpp` 7505, 7511, 7512, 7516, 7522, 7546-7555, 7556, 7582, 7587).
  `changeCommerceRateModifierfromBuildings` counts each modifier once in the city total (13286-13300 with
  `CvCity.cpp` 11857-11870). The `CvCity.cpp` hits for `getGlobal*` (7339, 7472, 8954, 9123, 10989, 12255) are only
  the "what would this building add" helpers.
* **Capture and duplication.** `acquireCity` drops every `bNeverCapture` building before the conquest roll and before
  the recapture test (`Sources\CvPlayer.cpp` 2532-2539). `iCost -1` keeps the spirits out of the build list
  (`CvPlayer.cpp` 6810). The AI's build valuation also skips them (`CvCityAI.cpp` 11888). A spirit can only come from
  its own non-recurring trigger, so it cannot be duplicated.
* **Install into the player's save.** The player's research front is column 111 (`R5_review.md` finding 1), so one
  Transhuman popup appears and nothing older. The five AI civilizations, at Classical to Medieval, each get the spirit
  of their own era on their next turn. A mid-game civilization (a Revolution split) gets the spirit of its current era
  once it has a palace.
* **Choice texts against the XML.** All 30 one-liners match their tag and number. The three spirits of each era are
  different kinds of choice.

### AA-1. MINOR - all 30 buildings, `ObsoleteTech` - obsolete spirits are deleted, not deactivated (the notes say otherwise)

`notes_AA.md` engine item 9 says that when its ObsoleteTech arrives, "the cities stop processing it". In this DLL the
building is **removed**: `CvTeam::changeObsoleteBuildingCount` calls `changeHasBuilding(eIndex, false)` on every city
of the team (`Sources\CvTeam.cpp` 4689-4716). The effect on play is the same (the effect ends; the triggers are never
re-armed), so nothing breaks. But the Civilopedia and the city screen will not show old spirits as history, as a
reader of the notes would expect.

Fix: correct the notes. If the pack wants a record of past spirits, that would be a guide page - the buildings cannot
be kept.

### AA-2. MINOR - all 10 triggers - an era crossed inside one turn still loses its spirit, and C2C makes that likelier than the notes suggest

The notes (item 6) accept this risk for "two techs in one turn, a free tech, trade". This build also has multiple
research: `setResearchProgress` completes the tech and immediately spends the overflow through `doMultipleResearch`
(`Sources\CvTeam.cpp` 4743-4760). A fast late-game civilization therefore routinely learns several techs between two
`doEvents` calls. It loses a spirit when one batch holds both gateway N and gateway N+1. That is rare, because gateway
N+1 needs several era-N techs first, but it is not exotic for a civilization that catches up through trading.

Fix (choose one, deliberately):
* (a) Keep the current design and say in the Strategy / guide text that a skipped era gives no spirit.
* (b) Set `ObsoleteTechs` = the gateway two eras on. The player's save would then get two popups at install
  (Nanotech and Transhuman) - acceptable, since it is one-off.

### AA-3. MINOR - all 30 events, `iAIValue` 1 - the AI picks uniformly at random, which hurts the AI only in a few eras

Confirmed: a granted `iCost -1` building is valued at 300 x the hammer percent (`Sources\CvPlayerAI.cpp` 20716-20731).
The random part is `rand(iAIValue)` = 0 (20669), and the final x(100 + rand 20) breaks the tie (21151). Weak picks
for an AI: Chivalry for a peaceful AI, and Mobilization for an AI that rarely hurries.

Fix (pure XML, optional): give the universally useful choice of each era a larger `iAIValue` (for example 5000 against
1 at Normal speed, where the base value is 30,000). Do it at least in the Medieval era (Guilds over Chivalry) and the
Atomic era (Big Science / Welfare over Mobilization).

### AA-4. MINOR - feature-wide - "No Events" switches the whole system off silently

`doEvents` returns at once under `GAMEOPTION_NO_EVENTS` (`Sources\CvPlayer.cpp` 22617-22620), so a game with that
option gets no spirits at all. Fix: one sentence on the AG guide page, and in the Strategy line of the first spirit
or the trigger pedia.

---

## AO - Outbound wonders and reports

Verified, with no finding:
* All 25 referenced Types exist and are enabled, and none of the required wonders has an ObsoleteTech. That covers
  Voyager, New Horizons, Kepler, JWST, SETI, Starshot, Interstellar Probe, `BUILDING_FB10_HELIOPAUSE_BEACON`, Bracewell
  Probes and the six new wonders. Also checked: the colony cores, Cislunar Telescope, Deep Space Telescope, Lunar
  Observatory, the two genome buildings, Magsail Tugs, Beam Director Array, the two helium-3 buildings, the terrains,
  `FEATURE_OORT_CLOUD`, every tech, and `UNIT_SCIENTIST` / `UNIT_GREAT_ENGINEER`.
* Every event tech gate comes after its wonder's tech, so "the news needs years" holds in every case.
* `bPickCity` + exactly one `BuildingsRequired` + `iNumBuildings` 1 picks the wonder city. `BuildingExtraCommerces`
  on a city event changes only the picked city (`Sources\CvCity.cpp` 18757-18769; the player-wide branch at
  `CvPlayer.cpp` 22287 runs only for non-city events). `iHappy` is a permanent city effect and `iHappyTurns` is a
  festival (`CvCity.cpp` 18600-18620). Every trigger has a free choice without culture, so it cannot stall at the
  culture ceiling.
* Gates: `PrereqOrTerrain` needs an owned plot in the current radius. The city's own plot counts, and Mercury,
  Jupiter and the Trans-Neptunian space qualify when owned (`Sources\CvCity.cpp` 20196-20238). `PrereqOrFeature` also
  accepts an unowned Oort Cloud plot (20296-20325). All gate terrains and the feature exist on the player's map (see
  the verdict) and on C2C_Sol (`PrivateMaps\C2C_Sol.py` 114, 118, 126, 753, 1042-1049).
* `GlobalBuildingExtraCommerces` is player-wide and paid per copy (`Sources\CvCity.cpp` 5125-5131 ->
  `CvPlayer::changeBuildingCommerceChange`).
* A captured wonder city does not carry the event's per-building commerce over: `acquireCity` copies only the
  happiness and health changes (`Sources\CvPlayer.cpp` 2540-2556). A conqueror can get the event once more, but
  nothing stacks.

### AO-1 / AX-1. MAJOR - 9 event choices plus the halls' own great-people points - Earth-only great people are created in space cities

The free units of these choices are all `MAPCATEGORY_EARTH` only (`Assets\XML\Units\U_Land_CIV4UnitInfos.xml`; the
Horizons zDepend entries add only names):

| choice | unit | city |
|---|---|---|
| `EVENT_HZ_AO_SEEDS_RETURNED_3` | Great Scientist | Lunar Ark city on Luna |
| `EVENT_HZ_AO_ALPHA_CEN_A_3` | Great Scientist | Starshade city, cislunar |
| `EVENT_HZ_AO_HELIOSPHERE_SHAPE_3` | Great Scientist | Heliopause Beacon city, deep space |
| `EVENT_HZ_AO_BARNARD_FLYBY_3` | 2 Great Engineers | Daedalus city, deep space |
| `EVENT_HZ_AX_HELIOPAUSE_2`, `EVENT_HZ_AX_THE_FOCUS_2` | Great Scientist | hall city, always orbital |
| `EVENT_HZ_AX_SUN_A_STAR_2`, `EVENT_HZ_AX_OLD_SONGS_2` | Great Artist | hall city, always orbital |
| `EVENT_HZ_AX_SILENCE_2` | Great Engineer | hall city, always orbital |

What the engine does:
* `CvCity::applyEvent` calls `initUnit` at the city plot with no map-category test (`Sources\CvCity.cpp` 18729-18736).
* `CvUnit::canEnterPlot` refuses every plot whose category the unit lacks (`Sources\CvUnit.cpp` 5754-5756). The same
  test sits in the load and unload path (7079).
* So the great person appears in the space city and can never move out of it. It can only use the actions it can take
  on the spot.

The same happens with the halls' and SGL / Daedalus' own `GreatPeopleUnitType` points. C2C itself already does this
for space wonders with GP points (FB10 Halo), so it is a known pattern, not a crash. But the text promises "a great
scientist to lead them" and the AX letters charge 25,000 to 30,000 gold for it. A Great Engineer that cannot reach the
wonder it should hurry - for example on Earth - is worth much less than the price says.

Fix: test in the game (bench) whether a great person created in an orbital city can bulb, join as a specialist,
start a golden age and hurry production there.
* If it can, add a line to each affected choice: "appears in <city> and stays there".
* If any of these actions is refused, replace those 10 grants with what the person would do: `iCulture`, a
  BuildingExtraCommerce on the wonder, or, for the paid AX choices, a free specialist through a building.

### AO-2. MINOR - `EVENTTRIGGER_HZ_AO_BARNARD_FLYBY`, `_ANOTHER_EARTH`, `_HELIOSPHERE_SHAPE` - the richest reports are the least likely to be seen

All 15 triggers use `iWeight` 60. A positive-weight trigger only enters a lottery that runs on about 10 percent of
turns (`EVENT_PROBABILITY_ROLL_SIDES` 100, Stellar `iEventChancePerTurn` 10; `Sources\CvPlayer.cpp` 22631-22660). In
that lottery its share is 60 out of the summed weight of every possible trigger. Across live and installed triggers
that sum is up to about 61,000 for a late game, before conditions thin it out (my estimate, `trig.py`).
* The three Stellar reports open at x134 to x135. Kardashev Ascension, the victory, is x137.
* At realistic late-game weights the expected wait is hundreds of turns. The 25,000-culture / +400-research reports
  will usually never appear.
* The x88 to x110 Earth reports are fine, because their windows are long.

Fix: raise `iWeight` to 300 or more for the six Stellar-era AO triggers. Or measure first: the bench can sum
`getEventTriggerWeight` over all triggers in the player's save to get the real denominator.

### AO-3. MINOR - `TXT_KEY_BUILDING_HZ_PROJECT_DAEDALUS_STRATEGY` - "strong production" for +60 hammers

A late megacity makes 4,000 to 6,000 production (`REVIEW_LOG_R3.md` line 15). +60 flat is about 1 to 1.5 percent.
More generally, the AO wonders pay flat 30 to 100 research and culture plus a few hundred through per-building bonuses.
Same-era OW wonders pay per citizen: Noordung's Wheel gives `CommercePerPopChanges` 100 research, which is +340 in a
340-citizen city, at a lower cost (27,255). Only the SGL's +25 percent research scales.

Fix: change the text to "a stream of Great Engineers and some production". Optionally give Daedalus +0.5 production
per citizen (`YieldPerPopChanges` 50) and the Lunar Ark / Starshade a per-citizen research share, in line with OW.

### AO-4. MINOR - `TXT_KEY_EVENT_TRIGGER_HZ_AO_ALPHA_CEN_A_1`, `TXT_KEY_EVENTTRIGGER_HZ_AO_ALPHA_CEN_A` - an in-game "Confirmed." on a real candidate whose status may have changed since August 2026

The notes record this as open (fact-check item 7). The world-news line states as a fact that a giant planet around
Alpha Centauri A "has been confirmed". If JWST's 2026 re-observation has reported a null result, the line contradicts
the pack's own hard-science rule, since the event otherwise reads as real history.

Fix: before release, check the 2026 result. Or reword so that it stays true either way: "a planet first glimpsed in
2024, seen again by the starshades and now confirmed".

### AO-5. MINOR - `EVENTTRIGGER_HZ_AO_ARGUED_SIGNATURE` - can never fire in a blackened-skies city (author-flagged)

`BUILDING_JAMES_WEBB_SPACE_TELESCOPE` has `ReplacementBuildings` `BUILDING_POLLUTION_BLACKENED_SKIES`. The city test
needs the active wonder (`Sources\CvCity.cpp` 18341-18356). Accept it, or hang the story on Kepler as the notes offer.

---

## AX - worldships

Verified, with no finding:
* **Hull.** It is tag for tag the hull of the installed and in-game-tested OU liners (Combat, SubCombats, map
  categories, Sun impassable, `bFood`, upkeep 11, `UNITAI_MERCHANT`). `AI_unitValue` returns 0 for UNITAI_MERCHANT
  (`Sources\CvPlayerAI.cpp` 10724-10735), so the AI never trains one. `PrereqOrBuildings` needs the yard ACTIVE in the
  training city (`Sources\CvCity.cpp` 1980-1994).
* **World limit.** It counts units ever created (`ENGINE_FACTS_R6` D15). The yard's national limit counts living copies
  (`Sources\CvPlayer.cpp` 13969-13990), so a lost yard can be rebuilt.
* **Python blocks** (read in full for Alpha Centauri, generated identically for the other five; py_check 291 stub
  checks under the game's python24.dll).
  * No leading comment, and every function is wrapped in try / bare except.
  * Floor division only. Python 2.4-safe.
  * The signatures match the DLL calls (`Sources\CvOutcome.cpp` 585, 905, 1319, 1458).
  * Every CyCity / CyPlayer / CyGlobalContext call is bound with that arity (`CvPythonCityLoader.cpp` 79, 94, 115,
    166, 171, 199, 337, 338; `CvPythonPlayerLoader.cpp` 48; `CvPythonGlobalContextLoader.cpp` 110, 169).
  * `getFood` / `setFood` / `growthThreshold` use the same units (`CvCity.cpp` 6102-6110, 9730-9744).
  * The population floor of 100 is enforced in both `isPossible` and `doOutcome`.
  * `getDisplay` returns unicode in both paths, and `getAIValue` returns int 0.
  * A stack of ships is handled per unit.
* **Letters.** `bPickCity` + six halls + `iNumBuildings` 1: `%s5` is one active hall of the picked city
  (`Sources\CvPlayer.cpp` 21204-21224). Every trigger has a free choice. Every gold cost is `bGameSpeedScale`.
  There is no `iTechPercent`, `iFood` or `BuildingExtra*`.
* **Light-lags.** All match the stated distances (550 AU = 3.2 light-days, 30 AU = 4.2 hours, and so on), and the
  focal-line text is right about which sky it images.

### AX-2. MAJOR - all six ships, `<bFood>1</bFood>` - the cost table is wrong, and a ship in the queue freezes the yard city's regrowth

With a `bFood` unit at the head of the queue, the city adds its whole food surplus to production. Hammers per turn
become `production + max(0, food - consumption)` (`Sources\CvCity.cpp` 3990-3996, 4001-4005), and the stored food
stops growing (`iDifference = min(0, ...)`, 6087-6090).

`notes_AX.md` computes the costs from hammers alone ("about 20 turns of a Transhuman-ceiling city"). It also describes
"the hurt" as the city regrowing at about 0.6 citizens a turn, using the very surplus that `bFood` diverts:
* At the food ceiling, the surplus is near zero and the cost table holds.
* Right after a departure (the notes' own example: 36 gone, about 4,200 surplus at Normal), the next ship gets about
  4,200 extra hammers a turn. The Alpha Centauri ship (16,000) then costs a few turns.
* While any ship is queued, the city does not regrow at all.

So a player who chains ships departs, then builds the next one fast with the freed food, and the city stays small
until the chain ends. That is the opposite of the designed rhythm "depart, regrow over tens of turns, build the next".
The help text tells the truth about food ("the city does not grow"), but the notes' cost and recovery figures and the
"launch from a city near its food ceiling" advice do not describe what happens.

Fix (choose):
* (a) Drop `bFood` from the six ships. The ark-provisioning flavour then lives only in the text. The cost becomes pure
  hammers and regrowth runs while the next ship is built. This is the simplest and makes the notes true.
* (b) Keep `bFood`, rewrite the notes' cost paragraph and the help line ("food above the city's needs is added to the
  ship"), and accept that ships chain quickly.

### AX-3. MINOR - six ships - money buys every ship in the player's game (author-flagged)

`iHurryCostModifier` 10000 is the house style, and the help text says "a hundred times the usual price". The player
has about 1.3 billion gold (`orbitals-round` memory), so the cost gate does not bind for them. The real gates are the
techs and the 120 / 140-citizen floor, which do hold. No fix needed. Mention it in the guide page so the player is not
surprised that the price is no obstacle.

### AX-4. MINOR - letters, `iWeight` 200, no tech gate - likely sparse, never in order (half author-flagged)

The roll is the same as in AO-2. With eight letters at 200 each, the first letter takes on the order of a hundred
turns or more of late-game play. A player who departs one ship near the end may see none. Order is random (notes item
2).

Fix: measure the denominator on the bench. If letters are rarer than one per 20 turns, raise the weight to 500 to
1,000. Each letter can fire only once per player, and only for a player who owns a hall, so a high weight cannot flood
anyone.

### AX-5. MINOR - six ships, `Capture UNIT_CAPTIVE_CIVILIAN` - a captured ship becomes an Earth-only captive in space

`UNIT_CAPTIVE_CIVILIAN` is `MAPCATEGORY_EARTH`. Capturing a ship outside a city leaves an immobile captive in open
space - the same as with the installed OU liners. Fix: none needed. Optionally drop `<Capture>`, so a defeated ship is
simply destroyed. The help line "yields only captives" would then say "is destroyed".

### AX-6. MINOR - Depart Python `news()` - the message to other civilizations is hard-coded English

The text is assembled in Python (`u"The " + adjective + u" Worldship ..."`), not from a TXT_KEY. The pack is
English-only, so this is cosmetic. The DLL's own outcome message is localised. Fix: none required. Optionally build the
sentence from a `TXT_KEY` via `CyTranslator().getText(key, (args))`, as other Python messages do.

### AX-7. MINOR - interplay - round-3 liners refill a departed city

`UNIT_HZ_EMIGRANT_LINER` / `UNIT_HZ_EXODUS_FLEET` add +3 / +10 citizens up to the food ceiling, and a departed city is
below its ceiling. A player can undo a departure with two to four Exodus Fleets shipped up from Earth. The citizens
come from Earth cities, so this is defensible. Mention it in the AG guide page as a strategy rather than an exploit.

---

## AP / AQ - peoples

Checked by me, with no finding:
* Every trait, favourite civic and favourite religion exists and is enabled.
* The trait pattern matches round 2 LD and the live leaders: three base traits plus three "1" twins. Every leader has
  exactly one negative trait (TEMPERAMENTAL, MEGALOMANIAC, EXCESSIVE, IDEALISTIC, FOREIGN), except Trung Trac,
  Toussaint and Bolivar, who carry TRAIT_REVOLUTIONARY in the third slot. That matches live practice: Washington,
  Willem, Cetshwayo, Lenin, Nebuchadrezzar and LD's Ewuare also have no negative and REVOLUTIONARY.
* Every integer AI value of all 17 leaders lies inside the live min-max range; none is out of range (`lead.py`). The
  values at the edge are deliberate characterisations, for example Tecumseh `iMakePeaceRand` 120 and Toussaint
  `iDemandRebukedSneakProb` 100. No leader copies an extreme across the board.
* `InitialCivics` is identical to the common list of all 54 live civilizations.
* City lists have 30 to 37 entries.
* `core_patch_AP.tsv` / `core_patch_AQ.tsv`: all 16 civilizations have a coordinate in their homeland, and the three
  female leaders (Trung Trac, Amanirenas, Tamar) are listed.

### APQ-1. MAJOR - `CIVILIZATION_HZ_HAITI`, `CIVILIZATION_HZ_GRAN_COLOMBIA`, `<FreeBuildings>` - two or three culture lines

Every one of the 47 live player civilizations has exactly one pair `BUILDING_C_N_<CULTURE>` + `BUILDING_C_AC_<CULTURE>`
(`Assets\XML\Civilizations\CIV4CivilizationInfos.xml`). The only exception is the special Neanderthal civilization,
which has two pairs. The new civilizations differ:
* Haiti gets three pairs: North American, European and African.
* Gran Colombia gets two pairs: South American and European.

`BUILDING_C_AC_AFRICAN` alone is referenced by 62 other objects (culture units and buildings). Each extra pair
therefore opens a second or third set of culture-specific units and buildings. That is a real advantage the live
civilizations do not have, and the Civilopedia gives no hint of it.

Each extra pair also compounds through the culture system. Every `C_N` gives `C_AC` to all cities, the starting
settlers get one culture promotion per `C_N` (`Assets\Python\EntryPoints\CvEventManager.py` 650), and every city they
found gets `C_L` of each region (2374). In live play, a foreign region normally comes only from the auto-built
`BUILDING_C_AD_<region>`, which needs three `C_L` cities, i.e. conquest
(`Assets\XML\Buildings\zCultures_CIV4BuildingInfos.xml` 162-186). The helper agent supplied this evidence and I did
not re-trace it line by line.

Fix: one pair each, matching the live precedent for colonial-era American nations (Brazil: South American only;
America: North American only). Haiti: North American (or African, if the authors prefer the people over the place).
Gran Colombia: South American. Or keep it as a deliberate exception and say so in the notes and the pedia.

### APQ-2. MINOR - `CIVILIZATION_HZ_HUNS` - European culture line

The live Mongols take the Asian line. The Huns' empire stood in Pannonia, so European is defensible, but the Asian
steppe line would put Attila's units with the other steppe peoples. Author's call. Note it in `notes_AQ.md`.

The next six findings come from my helper agent's field-by-field pass (scripts in `reviewB\apaq\`). I re-checked
APQ-3 and APQ-7 myself; the others are reported as the helper found them.

### APQ-3. MINOR - `LEADER_HZ_TRUNG_TRAC` (AP) and `LEADER_HZ_BOLIVAR` (AQ) - identical trait sets

Both have Charismatic + Aggressive + Revolutionary, plus the twins. Each batch checked for uniqueness only against
live and LD, not against each other. Fix: change one, e.g. Bolivar Aggressive -> Imperialist.

### APQ-4. MINOR - Revolutionary is a positive trait under "Leader Complex Traits"

The Thunderbrd trait file switches `bNegativeTrait` off for Revolutionary through a ReplacementCondition
(`Modules\Thunderbrd\Traits\C2C_TB_CIV4TraitInfos.xml` around 61287-61433, helper's citation). With that option, Trung
Trac, Toussaint and Bolivar have three positive traits and no negative. This is legal and follows live precedent (six
leaders, see above). Fix: correct the "(pos, pos, neg)" tables in both notes. Optionally give one of the three a real
negative trait.

### APQ-5. MINOR - AI values copied from clones that sit at the live extremes

* `LEADER_HZ_LAUTARO` keeps Cunhambebe's refusal thresholds. MapRefuse and PermanentAllianceRefuse are FRIENDLY;
  StopTradingThem and StrategicBonus are PLEASED. So he never trades maps and never joins a permanent alliance
  (`Sources\CvTeamAI.cpp` 1649, 2944, helper's citation). Protective also fits poorly with the attacking commander of
  Tucapel.
* `LEADER_HZ_TECUMSEH` has `iMakePeaceRand` 120, the live maximum (median 20), so peace comes very late
  (`CvTeamAI.cpp` 3734, 4127).
* `LEADER_HZ_DANDOLO` clones Willem van Oranje's whole AI and his Seafaring + Financial pair, which Hiram also has.

Fix: Lautaro's map and alliance refusals to PLEASED. Tecumseh `iMakePeaceRand` 40-60. Optionally give Dandolo
Imperialist or Aggressive.

### APQ-6. MINOR - pedia text errors (helper's reading; for the fact-checkers to confirm)

* `TXT_KEY_CIVILIZATION_HZ_VIETNAM_PEDIA` implies the name "Dai Viet" from 1010; it dates from 1054, as the AP notes
  themselves say.
* `TXT_KEY_CIVILIZATION_HZ_PHOENICIA_PEDIA`: Herodotus (4.42) doubted only the sun-on-the-right detail, not the voyage
  ("a story he himself doubted").
* `TXT_KEY_LEADER_HZ_ATTILA_PEDIA` credits Priscus with "gracious to suppliants". That is Jordanes, Getica 182, as the
  AQ notes cite.

### APQ-7. MINOR - `TXT_KEY_LEADER_HZ_AL_HASAN` = "al-Hasan ibn Sulaiman" starts in lower case

No live leader name starts in lower case. It sorts last in case-sensitive lists and opens sentences in lower case
("al-Hasan ibn Sulaiman demands ..."). Fix: "Al-Hasan ibn Sulaiman".

### APQ-8. MINOR - art not yet delivered; city-list polish

* None of the 17 portraits, 16 flags or their buttons exists in the mod yet. All 33 ids match the art defines and
  `art_AP.tsv` / `art_AQ.tsv`. Install only after the painters deliver.
* Kongo: about a third of the cities are colonial-era towns (Matadi, Kisantu ...).
* Huns: 8 of the 30 cities are modern find-spots of burials, and 30 is exactly the minimum.
* "Mozambique" and "Greenville" read as a country and a US town.

Withdrawn: the helper also reported as MAJOR that `tools\core_patch.py check AP AQ` stopped on the two
`global CoordinatesDictionary` lines in `CvCultureLinkInterface.py`. At 11:25 the tool (re-saved 10:25) scopes the
search to `InitCoordinatesDictionary`. `python tools\core_patch.py check AP AQ` now exits 0 and lists all 16
coordinates and the 3 female leaders as "in block". So the patch is already applied to the live Python file, before
the batches are installed.

Also checked, with no finding:
* **Element order.** No pair of LeaderHeadInfo child tags appears in an order that contradicts any installed LD
  leader. The differences in tag sets are only the omitted zero-valued tags, as in LD and live.
* **Art and colours.**
  * Every `ArtDefineTag` resolves in the batch's own art-define files, and none is unused.
  * Every `DefaultPlayerColor` exists.
  * The secondary colours (COLOR_PLAYER_WHITE / _DARK_RED / _DARK_YELLOW / _ORANGE, COLOR_GOLDENROD_1) are live.
  * All 64 ColorVal components lie in 0..1.
* **Text.** All 315 + 323 referenced text keys exist. 265 + 275 city keys, all unique, with no duplicate display name
  within a batch. Only Thanjavur (India), Byblos (Egypt) and Tyre (barbarian list) repeat live city names, which the
  engine handles by skipping names already in use.
* **Names.** "Enrico Dandolo" is also a Cultures hero unit and a great-person name, and "Hiram I", "Lautaro" and
  "Tecumseh" are great-person names (the last two added by earlier Horizons rounds). 29 live leaders share their names
  in the same way (Boudica, Charlemagne, Genghis Khan ...), so this follows precedent, and "Afonso I" is avoided as
  asked.

Not checked by me: the historical facts of the 16 civilopedia texts and the city-list spellings beyond ASCII (the
round's fact-checkers own those), and the unit / building art styles beyond their existence.

---

## Not verifiable without the running game (for the bench owner)

1. **AA in the player's save.** Load, end one turn:
   * exactly one AA popup for the player (Transhuman, or Stellar if Galactic Lifestyle is known), naming the capital;
   * every AI has the spirit of its own era in its capital (`city.hasBuilding`);
   * PythonErr.log stays clean.
   * Then move the palace, and capture the old capital with WorldBuilder: the spirit disappears and does not return.
2. **AA obsolescence.** Give an Ancient-era test civilization Medieval Lifestyle. Its Ancient spirit is removed
   (AA-1) and its effect is gone from the empire totals.
3. **Great people in space (AO-1 / AX-1).** Create a Great Scientist / Engineer / Artist in an orbital city with
   `initUnit`. Check that it can bulb, join as a specialist, start a golden age and hurry the city's build.
4. **Event weight denominator (AO-2 / AX-4).** In the player's save, sum `getEventTriggerWeight(i)` over all triggers
   for player 0, to put a number on how often a weight-60 or weight-200 trigger is drawn.
5. **AX build and Depart** (notes X1-X8), plus:
   * the food-to-production effect of `bFood` in a city below its ceiling (AX-2): the hammers per turn shown on the
     city screen with a ship at the head of the queue;
   * the Depart button's absence (rather than a greyed button with a reason) when the city has fewer than N+100
     citizens.
6. **AO gates on the player's map.** Owned Mercury / Jupiter / Trans-Neptunian / Oort plots exist (scanned), but
   whether the player owns a deep-space colony within reach of each could not be seen from the WB file. Use
   `canConstruct` for the six wonders in each of the player's space cities.
7. **AP / AQ in a new game.** Each of the 16 civilizations at game setup: leader screen, flag, colours, city names,
   the Culturally Linked Starts placement after `core_patch` is applied.
