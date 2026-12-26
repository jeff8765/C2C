ACCEPTED (2026-11-15 00:45)

# Review of batch YS - three specialists (reviewer `r8-rev-society`)

Read: `staging\YS\` (specialist XML, game text, `gen_ys.py`, `verify_ys.py`, `notes_YS.md`, `specialists_YS.tsv`,
`art_YS.tsv`), facts `ENGINE_FACTS_R8_SOCIETY.md` 3 and 9.3, DLL source, the 13 live visible specialists.

Runs (00:40): `verify_ys.py` -> `0 errors, 0 warnings (USE_PREPAREDNESS=True)`; `hz_validate.py` -> `ERRORS: 0
WARNINGS: 10` (the tool does not know the SpecialistInfos kind - file kind + 9 "text key not referenced");
`validate_r8.py` -> `ERRORS: 0 WARNINGS: 4`; `names_r8.py --batch YS` -> 0 clashes. All referenced Types exist (the
three `CATEGORY_SPECIALIST_GROUP_*`, `UNITCOMBAT_DIPLOMAT / _ENTERTAINER / _HEALTH_CARE`, `UNIT_GREAT_STATESMAN`,
`UNIT_ARTIST`, `UNIT_DOCTOR`).

## Findings

1. NOTE - the Warden's Preparedness source with `GameObjectType GAMEOBJECT_CITY` (the coordinator's question): correct,
   and better than the YP block's shape. Runtime is identical: a specialist's manipulators are handed to the solver
   with the city object (`CvGameObjectCity::foreachManipulator`, CvGameObject.cpp 692-700), the source has no relation,
   so `instantiateSource(city, source)` runs, and `CvPropertySource::isActive` (65-76) accepts an unset type or one
   equal to the object's (CITY). But the governor / AI sees a specialist's property source only when its object type is
   CITY or PLOT (`CvCityAI::AI_specialistValue` 744-764, the test at 748-749; also `getPropertyNonBuildingSource`
   14272-14273), so without the tag the Warden's +2 would be invisible to them. Amount 2, no RelationType, behind the
   switch - as agreed with YP. For YP (a NOTE, no action needed in YS): `preparedness_block.md` section 2 and "What
   NOT to do" still say "no GameObjectType on a specialist's source"; it should name the YS form, since it is the
   one the AI can value.
2. NOTE - balance against the live specialists (`CIV4SpecialistInfos.xml`): Envoy 1 gold + 2 culture + 2 espionage = 5
   commerce, GP 3 (= Spy 1 + 4, Artist 1 + 4); Athlete 1 gold + 2 culture + 1 happiness, GP 2 (Celebrity 3 gold + 1.5
   happiness, no GP); Warden 1 production + 1 health + Preparedness, GP 3 (Doctor 1 research + 1 health + disease -2).
   None beats its neighbour, none has more than 1 food / production, so the governor will not mass-hire them over
   the Engineer (2 hammers) in a megacity - and slots come only from a few buildings anyway. Health / happiness as
   whole points (the AI divides by 100, 724-725) - right. Old saves: specialist arrays are remapped; no city has one
   until other batches' buildings give slots.
3. NOTE - city screen: 16 visible specialists; at 1920 px the third new button opens a fourth row (facts 3.2) -
   game test T5, as the notes say. Three more MISSION_JOIN actions shift later action indices; actions are rebuilt
   at load and not saved (GUESS in the notes, consistent with the code I read) - fine.
4. NOTE - facts checked, all right: Amarna letters (found about 1887, Akkadian, Tushratta's messengers and the gold),
   Tranchedini in Florence 1445-1468 and the "first resident ambassador" view, Sforza duke from 1450, the Vienna
   regulation of 19 March 1815, the Vienna Convention of 18 April 1961; Coroebus 776 BC, Milo of Croton (six Olympic,
   seven Pythian), Diocles (AD 122, 24 years, 4,257 starts, 1,462 wins, 35,863,120 sesterces), IOC Paris 1894,
   Connolly 6 April 1896, Spyridon Louis; Statute of Winchester (8 October 1285), the New Amsterdam firewardens of
   1648, Air Raid Wardens' Service April 1937, about 1.4 million wardens, one in six a woman, Civil Defence 1941. No
   quotations. "Civil Warden" (coordinator's decision) avoids the live "Warden" unit.
