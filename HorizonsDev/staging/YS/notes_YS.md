# Batch YS - three specialists (round 8 "Crescendo")

Author `r8-ys`, 2026-11-14. Guide sections 3.3 and 9.2; facts `content\r8\ENGINE_FACTS_R8_SOCIETY.md` section 3 and
9.3; Preparedness block `staging\YP\preparedness_block.md` section 2. `DLL` = `HZ\engine\c2c\Sources`.

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_YS_CIV4SpecialistInfos.xml` | the three `SpecialistInfo` entries (root `Civ4SpecialistInfos`, loaded by `CvXMLLoadUtilitySet.cpp` 797; the module file name cut at its last `_civ4` gives `civ4specialistinfos.xml`, `CvXMLLoadUtilitySetMod.cpp` 296-318) |
| `XML\GameText\Modules\Horizons\Horizons_YS_CIV4GameText.xml` | 9 keys: name, `_PEDIA`, `_HELP` per specialist |
| `_work\gen_ys.py` | the ONE table; writes everything below. Switch `USE_PREPAREDNESS` (default True) |
| `_work\verify_ys.py` | checker of this batch's rules (see "Checks") |
| `art_YS.tsv` | three `icon` rows `hz_spec_envoy / _athlete / _warden` |
| `specialists_YS.tsv` | Types, display names, roles, great person, which threads give slots, the slot block to paste |

## What was made

| Type | display name | yields / commerces | other | great person | free XP |
|---|---|---|---|---|---|
| `SPECIALIST_HZ_ENVOY` | Envoy | +1 gold, +2 culture, +2 espionage | - | Great Statesman, 3 | Diplomats +1 |
| `SPECIALIST_HZ_ATHLETE` | Athlete | +1 gold, +2 culture | +1 happiness (`iHappinessPercent` 100) | Great Artist, 2 | Entertainer +1 |
| `SPECIALIST_HZ_WARDEN` | Civil Warden | +1 production | +1 health (`iHealthPercent` 100); +2 Preparedness a turn each (switch) | Great Doctor, 3 | Health Care Units +1 |

All three: `bVisible` 1, `CATEGORY_ASSIGNABLE_SPECIALISTS` + a group category (Political, Cultural, Medical - pure
tags, no Python or DLL reads the categories: grep of `Assets` .py and `Sources` found none), Texture = Button =
`Art/Interface/Buttons/Horizons/hz_spec_<name>.dds`, a `<Help>` line naming the great person (the hover does not
name it otherwise: `CvGameTextMgr.cpp :: parseSpecialistHelpActual` 12000-12004 prints only the rate; Help is
appended at 12156-12160, not in the Pedia).

## Decisions

1. **"Civil Warden", not "Warden".** The plan reserved the display name "Warden", but live `UNIT_WARDEN` (core,
   Medieval) is called exactly "Warden" - `names_r8.py` reports an EXACT clash (exit 1). Type stays
   `SPECIALIST_HZ_WARDEN`. Told `main` at once. Other batches' prose may still say "Wardens"; the button and Pedia
   say "Civil Warden".
2. **Great people.** Envoy -> `UNIT_GREAT_STATESMAN` (guide). Athlete -> `UNIT_ARTIST`: there is no Great
   Entertainer unit in the game (names table: only `UNIT_ENTERTAINER`, a normal Medieval unit, and
   `UNITCOMBAT_ENTERTAINER`); the live Celebrity gives no GP at all. Warden -> `UNIT_DOCTOR` rather than
   `UNIT_GREAT_GENERAL`: the specialist's other effect is health, and the Bell thread (famine relief, quarantine,
   rescue) is its main home. A General would also have been legal (live buildings name `UNIT_GREAT_GENERAL` as GP
   type, e.g. `NationalWonders_CIV4BuildingInfos.xml` 2997).
3. **Balance against the Engineer** (2 hammers + 3 GP; guide 9.3). The governor values plain yields first
   (`CvCityAI.cpp :: AI_specialistValue` 570-582) and hired 338 engineers in a megacity (memory); so no YS specialist
   has more than 1 food / production, and none beats the live specialist it sits beside: Envoy 5 commerce (= Spy:
   1 research + 4 espionage; = Artist: 1 research + 4 culture), Athlete 3 commerce + 1 happiness with GP 2 instead of
   3 (the Celebrity gets 3 gold + 1.5 happiness with no GP), Warden 1 hammer + 1 health + Preparedness (the Doctor:
   1 research + 1 health + disease -2). Slots are few anyway (1-2 on two or three buildings per thread, guide 3.3).
4. **Health and happiness as whole points.** The AI reads `getHealthPercent() / 100` and `getHappinessPercent() /
   100` with integer division (`AI_specialistValue` 724-725), so 50 would be worth nothing to the governor; 100 = one
   point is used.
5. **Free XP lines** (`UnitCombatExperienceTypes`, applied in `CvCity::processSpecialist` 5293-5299, valued by the AI at
   705-721): Envoy -> `UNITCOMBAT_DIPLOMAT` (as the Great Statesman specialist), Athlete -> `UNITCOMBAT_ENTERTAINER` (as
   the Artist and Celebrity), Warden -> `UNITCOMBAT_HEALTH_CARE` (as the Doctor).
6. **Preparedness source with `GameObjectType` GAMEOBJECT_CITY - a deliberate deviation from the YP block.** The YP
   block (section 2) says "no GameObjectType" on a specialist's source, like the live Doctor. Read in the DLL:
   * `CvCityAI.cpp :: AI_specialistValue` 744-764 values a specialist's property source ONLY if
     `pSource->getObjectType() == GAMEOBJECT_CITY || GAMEOBJECT_PLOT` (749). A source with no object type
     (`NO_GAMEOBJECT`, the default, `CvPropertySource.cpp` 23) is never seen: the governor and the AI would value the
     Warden without its Preparedness (the live Doctor's disease -2 is invisible to the AI for the same reason).
   * Runtime is identical: a specialist's manipulators are handed to the solver with the CITY object
     (`CvGameObject.cpp :: CvGameObjectCity::foreachManipulator` 692-700); with no `RelationType` the solver calls
     `instantiateSource(pObject, pSource)` directly (`CvPropertySolver.cpp` 252-255), and `CvPropertySource::isActive`
     (65-76) accepts the source when its object type is unset OR equals the object's type - the city either way.
   * Help text is identical: `CvPropertySource::buildDisplayString` (117-135) adds a bracket only for a relation or an
     Active expression.
   * Live precedent for the tag on a specialist: Slaves, Investigator, Lawyer, Settled Slave, Great Sleuth
     (`CIV4SpecialistInfos.xml` 65, 320, 364, 736, 855 - those also carry `RELATION_SAME_PLOT`).
   So the Warden's source is the YP block plus `<GameObjectType>GAMEOBJECT_CITY</GameObjectType>`, amount exactly 2,
   no RelationType. Told `r8-yp` and `main`. (Buildings do not need it: `CvCity::getTotalBuildingSourcedProperty`
   22549-22561 has no object-type filter.)
7. **Switch.** `USE_PREPAREDNESS = True` in `gen_ys.py`. Off: the `PropertyManipulators` block is not written and the
   Warden's Pedia drops "raises the city's Preparedness". Both states were generated and checked (0 / 0 each).
   It must go off together with YP (an unknown `PropertyType` fails at the end of loading, YP block section 1).

## Engine notes (read)

* Effects: `CvCity::processSpecialist` 5229-5300 (GP rate to the named unit, yields, commerces with player percent
  changes, health / happiness percent, XP, investigation, unit-combat XP); manipulators once per specialist
  (`CvGameObject.cpp` 692-700). Two Wardens = +4 a turn = about +133 at rest (YP: settles at 33 x net sources).
* Tags read: `CvInfos.cpp :: CvSpecialistInfo::read` 700-780 (+ `CvInfoBase::read` 172-180 for Description,
  Civilopedia, Help, Button). Every tag path written is used by a live specialist except `Help` (read by CvInfoBase,
  printed by parseSpecialistHelpActual 12156) - `verify_ys.py` checks this.
* Pedia: `SevoPediaSpecialist.py` shows the Button (64 px), `getSpecialistHelp(..., True)` and the Civilopedia text.
* Load order side effect: `CvXMLLoadUtilitySet.cpp` 1278-1291 creates one action (MISSION_JOIN) per specialist, so
  the action list grows by three; actions of religions etc. that follow move up by three. GUESS (not traced): action
  indices are rebuilt every load and not saved - the facts file's old-save verdict for specialists (remapped
  arrays) stands.
* City screen: 13 visible specialists today; three more fit without a new button row at 1600-1700 px and below 1400
  px, but at 1920 px (room for 2) the third adds a fourth row (ENGINE_FACTS_R8_SOCIETY 3.2) - game test T5.

## Validation

* `python HZ\tools\hz_validate.py HZ\staging\YS`: **ERRORS 0, WARNINGS 10** - all ten are the tool not knowing the
  SpecialistInfos kind: "file name does not match any known kind; the game will not load it" (wrong: the MLF loader
  matches it, see Files) and nine "text key is not referenced by any staged info file" (it does not parse the
  specialist file). Listed here as the brief asks.
* `python HZ\staging\YS\_work\verify_ys.py`: **0 errors, 0 warnings** (with the switch on and off). It checks: the
  three fixed Types in order; root element; every tag path used by a live specialist (Help excepted, reason
  above) and house order; keys and texts present, ASCII, no `% < > &` or double dash; display names against
  `names_existing_r8.tsv`; Texture = Button = art id and an icon row each; visible + assignable category + known
  categories; 3 yields / 4 commerces, none negative, plain total at most 5, food + production at most 1; GP unit
  allowed by guide 9.2 and live; GP rate 1..3; health / happiness multiples of 100; unit combats live; the Warden's
  source exactly as decision 6 when the switch is on, no manipulators anywhere when off, Pedia mentions Preparedness
  exactly when the switch is on; `specialists_YS.tsv` consistent with the GameText.

## Open / for the coordinator

* Slots: none written here (guide 3.3). Thread authors paste the block from `specialists_YS.tsv`.
* Game tests: T5 of the facts file (button grid at the player's resolution, governor use in a megacity), and that
  the Warden's +2 shows in the city's Preparedness change once YP is installed.

## Sources of the facts in the texts

Envoy
* Amarna letters: mid-14th century BC, cuneiform tablets mostly in Akkadian, found at el-Amarna around 1887; kings of
  Babylon, Assyria (Ashur-uballit I), Mitanni (Tushratta), Hatti (Suppiluliuma I) writing to Amenhotep III and
  Akhenaten; Tushratta's messengers staying in Egypt saw the gold for the statues -
  https://en.wikipedia.org/wiki/Amarna_letters (paraphrased, not quoted).
* Nicodemo Tranchedini, Sforza envoy, Milanese ambassador to Florence 1445-49 and 1453-68 - Bodleian TEXT-inc
  person index, https://textinc-person.bodleian.ox.ac.uk/catalog/5258 (via search snippet); "some historians"
  call him the first resident ambassador - Duranti, "La diplomazia bassomedievale in Italia"
  (https://cris.unibo.it/retrieve/4eace40d-a333-48af-b89d-278f14d9c186/Duranti_La_diplomazia_bassomedievale_in_Italia.pdf:
  "riconoscere in Nicodemo Tranchedini, oratore sforzesco, il primo ambasciatore residente della storia").
  Sforza Duke of Milan from 1450 (entered Milan as duke 26 February 1450), friendship with Cosimo de' Medici -
  https://en.wikipedia.org/wiki/Francesco_I_Sforza.
* "By the late 16th century, permanent missions became customary" - https://en.wikipedia.org/wiki/Diplomacy.
* Regulation of 19 March 1815 at Vienna, the first classification of diplomatic agents in international law -
  Encyclopaedia Britannica 1911, "Diplomacy" (via search); ranks ambassadors, then envoys and ministers -
  https://en.wikipedia.org/wiki/Diplomatic_rank.
* Vienna Convention on Diplomatic Relations adopted 18 April 1961 (in force 24 April 1964) -
  https://en.wikipedia.org/wiki/Vienna_Convention_on_Diplomatic_Relations.

Athlete
* First Olympics traditionally 776 BC, Coroebus of Elis first champion in the stadion, olive wreath -
  https://en.wikipedia.org/wiki/Ancient_Olympic_Games.
* Milo of Croton, 6th century BC, six Olympic wins (one boys', five men's), at Pytho six among the men and one among
  the boys (Pausanias) - https://en.wikipedia.org/wiki/Milo_of_Croton.
* Gaius Appuleius Diocles: Lusitanian, debut in Rome AD 122, 24 years, 4,257 four-horse races, 1,462 wins,
  35,863,120 sesterces; honorific inscription in Rome, CIL VI 10048 -
  https://en.wikipedia.org/wiki/Gaius_Appuleius_Diocles.
* 1896 Athens Games 6-15 April; IOC created at a Paris congress in 1894 by Coubertin; James Connolly won the triple
  jump on 6 April, "the first Olympic medalist in more than 1,500 years"; Spyridon Louis, water carrier, won the
  marathon and became a national hero - https://en.wikipedia.org/wiki/1896_Summer_Olympics.

Civil Warden
* Statute of Winchester: royal assent 8 October 1285 under Edward I; chapter 4 "At what Times the Gates of great Towns
  shall be shut, and when the Night Watch shall begin and end"; chapter 6 "Hue and Cry shall be followed" -
  https://en.wikipedia.org/wiki/Statute_of_Winchester.
* New Amsterdam, ordinance of January 1648 (dated 23 or 28 January in the records) prohibiting wooden chimneys and
  appointing four firewardens (one from the council, three from the commonalty); fine of three guilders for every
  dirty chimney - https://encyclopedia.nahc-mapping.org/node/20500.
* Air Raid Wardens' Service created April 1937; about 1.4 million wardens in the war, most part-time (about three
  nights a week), one in six a woman; blackout, sirens, shelters, gas masks, reporting incidents; title Civil
  Defence Service from 1941 - https://en.wikipedia.org/wiki/Air_Raid_Precautions.
