# Horizons round 6 "Atlas" - batch AA, Spirit of the Age

On entering each era from Ancient to Stellar every civilization, human or AI, picks one of three spirits. Ten triggers,
30 free choices, 30 event-only buildings with one empire-wide effect each, 130 text keys, 40 art requests. Pure XML.

    Modules/Horizons/Horizons_AA_CIV4EventTriggerInfos.xml   10 triggers EVENTTRIGGER_HZ_AGE_<ERA>
    Modules/Horizons/Horizons_AA_CIV4EventInfos.xml          30 events EVENT_HZ_AGE_<ERA>_1..3
    Modules/Horizons/Horizons_AA_CIV4BuildingInfos.xml       30 buildings BUILDING_HZ_SPIRIT_<NAME>
    XML/GameText/Modules/Horizons/Horizons_AA_CIV4GameText.xml
    art_AA.tsv                                               10 event pictures hz_age_<era>, 30 icons hz_spirit_<name>
    _work/gen_aa.py   (one table, ERAS, holds every name, number and text; self-check)
    _work/verify_aa.py (independent checker: reads the XML, the live mod and the DLL source)

Validation: `hz_validate.py staging\AA` ERRORS 0, WARNINGS 30 (all "no <PrereqTech>" on the 30 event-only buildings,
intended, as on the round-4 memorials and round-5 crowns). Whole staging tree: none of its 265 errors names an AA Type
(they are AB / AV / AW references to the not-yet-staged AN / AS features). `verify_aa.py`: all checks passed.
`gen_aa.py`: self-check OK (chronicles 77-88 words, pedias 70-89, choice lines 9-15).

## The spirits

Every effect is empire-wide (player-level, see "Engine" below), one tag per building. A spirit lasts its own era and the
next: it goes obsolete at the gateway tech two eras later; Transhuman and Stellar spirits never do.

| Era (gateway) | Spirit | Effect | Kind | Obsolete at |
|---|---|---|---|---|
| Ancient (Sedentary Lifestyle) | Spirit of the Plough | +1 health in every city (`iGlobalHealth` 1) | growth | Medieval Lifestyle |
| | Spirit of Bronze | +1 trade route in every city (`iGlobalTradeRoutes` 1) | exchange | Medieval Lifestyle |
| | Spirit of the Tablet | -10 percent maintenance in every city (`iGlobalMaintenanceModifier` -10) | administration | Medieval Lifestyle |
| Classical (Classical Lifestyle) | Spirit of Empire | workers +25 percent faster (`iWorkerSpeedModifier` 25) | infrastructure | Renaissance Lifestyle |
| | Spirit of Philosophy | +10 percent Great People rate (`iGlobalGreatPeopleRateModifier` 10) | knowledge | Renaissance Lifestyle |
| | Spirit of the Agora | +1 happiness in every city (`iGlobalHappiness` 1) | civic life | Renaissance Lifestyle |
| Medieval (Medieval Lifestyle) | Spirit of Faith | +10 percent culture (`GlobalCommerceModifiers` 0,0,10) | culture | Industrial Lifestyle |
| | Spirit of Chivalry | +25 percent Great General rate (`iGreatGeneralRateModifier` 25) | arms | Industrial Lifestyle |
| | Spirit of the Guilds | +5 percent production (`GlobalYieldModifiers` 0,5) | craft | Industrial Lifestyle |
| Renaissance (Renaissance Lifestyle) | Spirit of Discovery | +1 trade route in every city (`iGlobalTradeRoutes` 1) | trade | Atomic Lifestyle |
| | Spirit of Humanism | +15 percent Great People rate (`iGlobalGreatPeopleRateModifier` 15) | talent | Atomic Lifestyle |
| | Spirit of Reason | +5 percent research (`GlobalCommerceModifiers` 0,5) | science | Atomic Lifestyle |
| Industrial (Industrial Lifestyle) | Spirit of Steam | +10 percent production (`GlobalYieldModifiers` 0,10) | industry | Information Lifestyle |
| | Spirit of Reform | +2 health in every city (`iGlobalHealth` 2) | public health | Information Lifestyle |
| | Spirit of Capital | +10 percent gold (`GlobalCommerceModifiers` 10) | finance | Information Lifestyle |
| Atomic (Atomic Lifestyle) | Spirit of Mobilization | hurry costs -20 percent (`iGlobalHurryModifier` -20) | war economy | Nanotech Lifestyle |
| | Spirit of the Welfare State | +2 happiness in every city (`iGlobalHappiness` 2) | welfare | Nanotech Lifestyle |
| | Spirit of Big Science | +10 percent research (`GlobalCommerceModifiers` 0,10) | science | Nanotech Lifestyle |
| Information (Information Lifestyle) | Spirit of Networks | +10 percent research (`GlobalCommerceModifiers` 0,10) | science | Transhuman Lifestyle |
| | Spirit of Globalization | +1 trade route in every city (`iGlobalTradeRoutes` 1) | trade | Transhuman Lifestyle |
| | Spirit of Ecology | +2 health in every city (`iGlobalHealth` 2) | environment | Transhuman Lifestyle |
| Nanotech (Nanotech Lifestyle) | Spirit of Abundance | +10 percent food (`GlobalYieldModifiers` 10) | growth | Galactic Lifestyle |
| | Spirit of Longevity | +3 health in every city (`iGlobalHealth` 3) | health | Galactic Lifestyle |
| | Spirit of Automation | +10 percent production (`GlobalYieldModifiers` 0,10) | industry | Galactic Lifestyle |
| Transhuman (Transhuman Lifestyle) | Spirit of the Mind | +10 percent research (`GlobalCommerceModifiers` 0,10) | knowledge | never |
| | Spirit of the Body | +2 happiness in every city (`iGlobalHappiness` 2) | wellbeing | never |
| | Spirit of the Frontier | -15 percent maintenance in every city (`iGlobalMaintenanceModifier` -15) | expansion | never |
| Stellar (Galactic Lifestyle) | Spirit of the Swarm | +10 percent production (`GlobalYieldModifiers` 0,10) | energy | never |
| | Spirit of the Garden | +10 percent food (`GlobalYieldModifiers` 10) | growth | never |
| | Spirit of the Long View | +20 percent Great People rate (`iGlobalGreatPeopleRateModifier` 20) | legacy | never |

Names: draft list kept except "Minds" -> "the Mind" and "Exodus" -> "the Frontier" (Exodus is a live building and a
round-3 unit; the Transhuman triad now reads mind / body / frontier). No name or Type collides with
`names_existing_r6.tsv` (checked by verify_aa.py). The choice line states the effect in words, because the popup hover
of a building grant only says "Receive a Spirit of ..." (`TXT_KEY_EVENT_BONUS_BUILDING`, CvGameTextMgr.cpp 32922-32929).

Form by era, as asked: flat per-city effects (health, happiness, trade routes) and small multipliers early; percentage
modifiers (yields, commerce, Great People) from the Industrial era on, where a late empire has thousands of percent of
modifiers but a flat +1 still also matters for happiness and health. Within an era the three are always three different
kinds (verify_aa.py checks it). Two neighbouring eras repeat a kind (Big Science / Networks research, Ecology /
Longevity health); a player who picks both simply stacks them for one era - an honest choice, not a trap.

## Strength: civics and national wonders of each era (from `Assets\XML\Civilizations\CIV4CivicInfos.xml`)

Civics listed by the era of their TechPrereq; only their main lines (YM = yield modifiers food/production/commerce,
CM = commerce modifiers gold/research/culture/espionage, all percent). NW = same-era National Wonders with player-wide
effects (scratch survey over the loaded building XML). Every civic below also carries several more lines (upkeep,
maintenance, revolution index ...), so a spirit with ONE of those lines at or below the civic's value is weaker than
one good civic.

| Era | Good civics of the era (main lines) | Same-era NW, empire-wide part | Spirits |
|---|---|---|---|
| Ancient | Trade: +1 trade route, YM 4/2/4, CM 2/3/3; Monarchy: +10 GG, YM 2/3/2, CM 3/2/2/5; Written Tradition: YM 2/2/1, CM 0/5/3, education | Strategic Grain Reserve +1 health; House of Tablets -10 maintenance; Treasury +2 gold | +1 health; +1 trade route; -10 maintenance |
| Classical | Republic: +3 happy, +1 route, +10 workers, +20 GG, YM 5/4/3, CM 4/3/3/2; Proletariat: +20 workers, +1 health, +1 happy; Pacifism: +10 GP | National Courier System +5 GP, +10 GG; Legacy of the Roman Engineers +30 workers | +25 workers; +10 GP; +1 happy |
| Medieval | Theocracy: +2 happy, +1 route, YM 3/3/3, CM 4/3/5/4; Guilds: YM 3/3/3, trade 5/5/5, CM 3/3/2/2; Vassalage: +10 GG, YM 5/5/3 | Triumph Column / Temple of Seth +10 GG; guild NWs +5 gold per building type | +10 culture; +25 GG; +5 production |
| Renaissance | Democracy: +20 GP, +1 route, YM 5/5/5, CM 5/5/5/3; Federalism: +10 GP, YM 5/5/5, CM 5/5/5/3; Free Market: +1 route, +1 health | Republic of Letters +15 GP; Universal Health Care +2 health | +1 route; +15 GP; +5 research |
| Industrial | Corporate Owned: YM 5/5/5, CM 6/2; Compulsory Education: YM 5/4/2, CM 5/4/3/3; Collectivist: +1 health, +1 happy | Interoceanic Canal Authority +1 route; Movie Studio +1 happy; Garbage Collection Agency +1 health | +10 production; +2 health; +10 gold |
| Atomic | Recycled: +2 health, +1 happy, YM 2/3/5, CM 5/2; Organic Farming: +3 health, +1 happy, YM 6/2/4; World Language: CM 7/7/7 | Centers for Disease Control +2 health +1 happy; World Bank +5 gold; Pioneers of Computing +4 research | -20 hurry cost; +2 happy; +10 research |
| Information | Technocracy: YM 5/6/2, CM 5/5/-3/5, 4 free specialists; Online: CM 5/7/1; Digital: +1 route, CM 5/0/0/2 | National Academic Database +2 research; Online University +2 research +1 culture | +10 research; +1 route; +2 health |
| Nanotech | Eco-Friendly: +13 health, +2 happy, +25 GP; Automated: +3 health, +1 happy, +25 workers; Universal Translator: CM 10/10/10 | Holographic Gaming League +2 happy; Cislunar Approach Control +1 route, -10 maintenance | +10 food; +3 health; +10 production |
| Transhuman | Gestalt Mind: +25 GP, +20 workers, +1 route, YM 3/5/5, CM 0/10/0/10; Instant: YM 5/5/5, CM 3/12/2/3; Post Scarcity: YM 5/5/5 | Anima Gaming League +4 happy, CM 4/0/2; Basic Income Trust +1 happy; The Coriolis Clinic +2 health | +10 research; +2 happy; -15 maintenance |
| Stellar | Galactic Federation: +8 happy, +2 routes, +25 workers, YM 0/15/5, CM 5/10/10/5; Cornucopia: +3 happy, +3 health, +25 GP, CM 10/10/3; Nutrient Replication: YM 10/0/0 | The Sol Assembly +2 happy, -10 maintenance; Registry of Sol-Born Nations +10 GP, +2 happy; Noosphere +10 GP | +10 production; +10 food; +20 GP |

Where a spirit equals a single same-era NW line (Plough, Tablet, Humanism, Reform, Longevity ...) it is at the NW and
far under a civic. The two strongest relative to their era are Spirit of Empire (+25 workers vs NW +30) and Spirit of
Mobilization (-20 hurry; only two live buildings use the tag, both World Wonders: Fort Knox -25, The Kremlin -33).
verify_aa.py enforces era caps: flat health 1 / 2 / 3, happiness 1 / 2, trade routes 1, percent modifiers at most 25,
commerce and yield modifiers at most 5 (Ancient-Classical) / 10.

## Engine (read in `HZ\engine\c2c\Sources`, this build; verify_aa.py re-finds and prints the lines)

The trigger: `iWeight -1`, `bRecurring 0`, `iPercentGamesActive 100`, `OrPreReqs` = the gateway, `ObsoleteTechs` =
the next era's gateway (none for Stellar), `bPickCity 1`, `BuildingsRequired` BUILDING_PALACE, `iNumBuildings 1`.

1. **When it is tested.** `CvPlayer::doTurn` (CvPlayer.cpp 3661) calls `doEvents` (3846) for every player that is not
   an NPC (`if (!isNPC())`, 3844) - humans and AI players alike, barbarians and animals never - and after
   `doResearch` (3784), so a tech completed this turn is already known. In `doEvents` a trigger whose weight is -1 is
   fired at once with `trigger(eTrigger)` (22643-22646), outside the random roll: the per-era event chance and the
   "elapsed turns > 0" gate (22632-22637) apply only to positive weights.
2. **Whether it is possible.** `getEventTriggerWeight` (23169-23180) returns 0 unless `isEventTriggerPossible`
   (23030-23167) holds: weight 0 refused (23035); `isEventActive` (23050; `iPercentGamesActive` is rolled only at game
   start, and a trigger added to a running game is active); **any ObsoleteTech known -> refused (23055-23064)**;
   **not recurring and already fired -> refused (23066-23069)**; **OrPreReqs: one known tech needed (23071-23087)**.
   So the trigger is possible exactly while the player knows the gateway and not the next era's gateway, and has not
   fired it yet.
3. **The capital.** `trigger(eTrigger)` -> `initTriggeredData(eTrigger, true)` (22847-22850). With `bPickCity` the city
   is drawn by `pickTriggerCity` (20956-20966, 22971-22999) among cities passing `CvCity::isEventTriggerPossible`
   (CvCity.cpp 18322): `BuildingsRequired` needs an ACTIVE listed building (18341-18356); BUILDING_PALACE is the only
   bCapital building, never obsolete or replaced (ENGINE_FACTS_R6 C12), so the only candidate is the capital. If the
   player has no palace, `initTriggeredData` returns NULL (20962-20965) before any trigger data is created (21320):
   nothing leaks and the test simply repeats next turn.
4. **Firing.** The data records the capital (21325), the text gets `%s2_city` = the capital's name (21372-21374), and
   `trigger(data)` (21410-21413 -> 22852-22867) opens the popup for a human or lets the AI choose (`AI_chooseEvent`)
   and `applyEvent`. `applyEvent` marks the trigger fired FIRST (21745), then checks `canDoEvent`; a non-recurring
   trigger is never possible again (step 2). Result: **it fires on the first turn the player holds the gateway tech
   and never afterwards, for human and AI players alike.**
5. **Rule 9 (the leak).** Each choice carries nothing but `bPickCity`, `Building`, `iBuildingChange 1`: no gold, tech,
   culture, population, prerequisite or promotion. `CvCity::canApplyEvent` refuses a building grant only when the city
   already has that building (18541-18554). A spirit can only come from its own non-recurring trigger, and
   bNeverCapture drops it on any change of owner (CvPlayer::acquireCity 2534), so no capital can already hold it: all
   three choices are always applicable and the popup always opens. The grant itself is `CvCity::applyEvent`
   18737-18744 -> `changeHasBuilding` (no cost, tech, map-category or canConstruct check).
6. **Era skipped in one turn.** If the gateway and the next era's gateway are both learned before the player's next
   `doEvents` (two techs in one turn, a free tech, trade, or multiple research: `setResearchProgress` spends overflow
   at once through `doMultipleResearch`, CvTeam.cpp 4743-4760), the first trigger is already obsolete and that era's
   spirit is lost. Deliberate, confirmed with the coordinator after review B (AA-2): the other form, ObsoleteTechs =
   the gateway two eras on, would give a running save two popups at install. Every Strategy line now says so.
7. **Install into a running game / a late start.** Only the current era's trigger is possible (earlier ones are
   obsolete by the next gateway). The player's own game, in the Transhuman era, gets exactly one popup: the Transhuman
   spirit (never obsolete). A game started in a later era fires its start era on turn 0 (-1 triggers do not wait for
   elapsed turns). AI players in other eras each get their own era's popup.
8. **Capital lost or moved.**
   * Before the grant (palace gone at the moment of the gateway): no popup until a palace stands again; then the
     spirit lands in the new capital - provided the next gateway has not arrived meanwhile.
   * After the grant: the spirit stays in the city that was the capital that day. Moving the palace does not move it,
     and it keeps working (no continuous requirement; the effect is player-wide anyway). If that city changes hands -
     conquest, trade, culture flip, even a later recapture - `acquireCity` drops it (2534, the bNeverCapture test comes
     before the recapture test) and it is gone for good: the trigger has fired. Same as the round-5 crowns.
   * A civilization created mid-game (Revolution split, `initInGame` 558-562) starts with no triggers fired, so it
     gets the popup of its current era once it has a palace.
9. **Obsolescence REMOVES the spirit.** `CvTeam::processTech` counts the building obsolete when its ObsoleteTech
   arrives (CvTeam.cpp 6075-6077); `changeObsoleteBuildingCount` (4677) then calls `changeHasBuilding(eIndex, false)`
   on every city of the team that has it (4702-4716; corrected after review B, AA-1). The old spirit vanishes from the
   capital and the city screen; it is not kept as an inactive record, and no text claims otherwise (the Strategy line
   says "it is gone when the ... era begins"). A history of past spirits would have to be a guide page.
   Also: the No Events game option makes `doEvents` return at once (CvPlayer.cpp 22617-22620), so such a game has no
   spirits at all; every Strategy line says so (AA-4).
10. **Every effect tag is player-wide.** Read by `CvBuildingInfo::read` and applied in `CvPlayer::processBuilding`
    (CvPlayer.cpp 7478-7625), consumed per city from the player's total:

| Tag | read (CvBuildingInfo.cpp) | applied (CvPlayer.cpp) | consumed | live users (2 of them) |
|---|---|---|---|---|
| iGlobalHealth | 2165 | 7546-7553 changeBuildingGoodHealth | CvCity.cpp 5910 | Strategic Grain Reserve, Centers for Disease Control (52) |
| iGlobalHappiness | 2168 | 7555 changeBuildingHappiness | CvCity.cpp 5805 | Movie Studio, Alcatraz (53) |
| iGlobalTradeRoutes | 2176 | 7522 changeTradeRoutes | CvCity.cpp 15220 | Interoceanic Canal Authority, Petra (20) |
| iGlobalMaintenanceModifier | 2152 | 7505 changeMaintenanceModifier | CvCity.cpp 7610 | House of Tablets, The Sol Assembly (12) |
| iWorkerSpeedModifier | 2170 | 7556 changeWorkerSpeedModifier | CvUnit.cpp 34848 | Legacy of the Roman Engineers, Civilian Climate Corps (12) |
| iGlobalGreatPeopleRateModifier | 2136 | 7511 changeGreatPeopleRateModifier | CvCity.cpp 7187 | Republic of Letters, The Noosphere (18) |
| iGreatGeneralRateModifier | 2134 | 7512 changeGreatGeneralRateModifier | CvUnit.cpp 16069 | Triumph Column, Propaganda Net (38) |
| iGlobalHurryModifier | 2139 | 7516 changeHurryModifier | CvCity.cpp 6166 | Fort Knox, The Kremlin (2) |
| GlobalCommerceModifiers | 2336 | 7587 changeCommerceRateModifierfromBuildings | CvCity.cpp 11857 | World Bank, Pioneers of Computing (46) |
| GlobalYieldModifiers | 2285 | 7582 changeYieldRateModifier | CvCity.cpp 11103 | Haber-Bosch Works, The National Standard of Measurement (5) |

Uncapturable exactly like the round-5 crowns (`HZ\staging\SB`, gen_sb.py `emit_building(crown=True)`): `iCost -1`, no
PrereqTech, no instance limits, `bNukeImmune 1`, `bNeverCapture 1`, no `iConquestProb`, no MovieDefineTag, `iAsset`.
Map categories: the 15-entry all-maps list of the live "everywhere" buildings (Pepper2000
`BUILDING_EFFECT_GALACTIC_ECONOMY`, `BUILDING_EFFECT_SOLAR_ECONOMY`, P2K_CIV4BuildingInfos.xml 2378-2394; verify_aa.py
compares against that live entry). The event grant ignores categories; the list only keeps the buildings valid if the
capital is ever off Earth.

## What the AI does

`AI_eventValue` (CvPlayerAI.cpp 20615) values a granted building with `iCost -1` at 300 x the speed's hammer-cost
percent (20716-20731) and none of these choices has any other valued effect, so the three choices of an era are worth
exactly the same; `iAIValue` adds `rand(iAIValue)` (20669) and the final x(100 + rand 20)/100 (21151) breaks the tie.
With `iAIValue` 1 everywhere the AI would pick uniformly at random. After review B (AA-3) three choices carry
`iAIValue` 5000 (the rest 1): **Guilds** (Medieval, over Chivalry, which a peaceful AI barely uses) and **Big Science**
and **the Welfare State** (Atomic, over Mobilization, which an AI that rarely hurries barely uses). Simulated with the
DLL's formula at Normal speed (base 300 x 100 = 30,000): one nudged choice is taken about 72 percent of the time (the
others 14-15 percent); two nudged about 46 percent each, the third 6 percent. At slower speeds the base value is larger
and the nudge weaker (Epic-like 300 percent: 48 / 26 / 25). Humans never see `iAIValue`. Other eras stay random; every
effect there works passively for any AI.

## Not sure / for the coordinator

* **Balance is by table, not measured.** The comparison above is civic and NW lines, not play. The strongest are
  Spirit of Empire and Spirit of Mobilization; the weakest for a peaceful player is Chivalry, for a non-cultural one
  Faith. Halve or swap any of them in one line of `gen_aa.py`.
* **The Transhuman and Stellar spirits are permanent** (+10 percent research, +2 happy, -15 percent maintenance;
  +10 production, +10 food, +20 GP). Modest next to the Stellar civics, but they never go away.
* **An era passed within one turn loses its spirit** (engine item 6). Python (`getCurrentEra()`) could avoid it; the
  round rule is pure XML.
* **A lost capital loses its spirit for good** (item 8). That is the crown rule of round 5; a capturable spirit would
  let a conqueror stack player-wide effects.
* **AI picks at random** except in the Medieval and Atomic eras, where it leans to the nudged choices (above).
* The choice lines quote numbers (the hover would not show the effect otherwise); the Strategy lines do not. Each
  Strategy line is the spirit's own advice plus one generated sentence: when it is chosen, when it is gone (or that it
  never fades), that an era crossed in a single turn brings none, and that No Events brings none at all.
* Text facts I hedged or rounded: Royal Road "some 2,500 kilometres"; Herodotus's courier line paraphrased, not
  quoted; Plato's Academy "about three centuries"; ard signs "some from before 3000 BC" (Uruk proto-cuneiform);
  Willow Run "about one B-24 an hour" (1944 peak); India and Pakistan wheat "nearly double within a few years"
  (1965-1970); life expectancy 1900 "about thirty-two", 2020 "above seventy"; Ise rebuilt "with few interruptions"
  (there was a long gap in the 15th-16th centuries); Sun's output "about four hundred trillion trillion watts"
  (3.8 x 10^26 W), human use "about twenty trillion". The Nanotech chronicle's "a paralysed woman moves a robot arm"
  really happened in 2012 (BrainGate); the chronicle places it in that era's story, as the game's tech tree does.
* Overlap: the Globalization pedia mentions shipping containers only in passing (the Ideal X story is SB's); the Reform
  pedia names Snow and Chadwick (round 1 has Bazalgette's Sewers, round 5 SB has Healing - neither tells these two).

## Fact check applied (staging/review_parts/R6_facts_misc.md, section AA)

| Key | What I did |
|---|---|
| SPIRIT_SWARM_PEDIA (FALSE) | Human energy use at the start of the century "about fourteen trillion" watts (was twenty); "Dyson himself meant a swarm ... not a solid shell" (was "engineers later preferred"). |
| SPIRIT_LONG_VIEW_PEDIA | Ise: "with one long break in the age of civil wars" (the 1462-1585 gap). |
| SPIRIT_CHIVALRY_PEDIA | "the epics of Roland and the romances of Arthur". |
| AGE_MEDIEVAL (Eurocentric) | Chronicle made plural: old empires fallen and risen, bells and drums from the towers, scribes in monasteries and temples writing music and scripture, fortresses on the hills. Event picture brief widened the same way (tower, fortress, robed scribe). |
| AGE_RENAISSANCE | "Hindu-Arabic numerals"; "Scholars hunt through old libraries for the lost books of the ancients." |
| SPIRIT_DISCOVERY_PEDIA | "sailors joined the oceans of the world into one network of routes". |
| SPIRIT_CAPITAL_PEDIA (borderline, author's call) | "The industrial age ran on capital. Early mills grew from their owners' profits, but joint-stock companies ..." |

After the changes: gen_aa.py self-check OK (chronicles 77-89 words, pedias 70-89), verify_aa.py all checks passed,
hz_validate.py staging\AA ERRORS 0 / WARNINGS 30.

## Review B applied (staging/review_parts/R6_review_B.md, section AA)

| Item | What I did |
|---|---|
| AA-1 obsolete spirits are deleted | Notes engine item 9 corrected (changeObsoleteBuildingCount -> changeHasBuilding false, CvTeam.cpp 4702-4716). No pedia or Strategy text implies an old spirit stays visible; the Strategy line now says "it is gone when the ... era begins". |
| AA-2 era crossed in one turn | Design kept (one popup per era, one at install). Every Strategy line: "Chosen on entering the X era, ...; an era crossed within a single turn brings no spirit". Notes item 6 also names multiple research (CvTeam.cpp 4743-4760). |
| AA-3 AI nudge | `iAIValue` 5000 on Guilds, Big Science and the Welfare State, 1 elsewhere (`AI_VALUE` in gen_aa.py; verify_aa.py requires a nudge in the Medieval and Atomic eras). Odds in "What the AI does". |
| AA-4 No Events | Every Strategy line ends "... and the No Events game option brings none at all." |

Five Strategy lines of the permanent spirits lost their "for the rest of the game" (the generated sentence now says
"it never fades"). After the changes: gen_aa.py self-check OK, verify_aa.py all checks passed, hz_validate.py
staging\AA ERRORS 0 / WARNINGS 30.
