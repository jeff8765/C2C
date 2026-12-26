ACCEPTED (after fixes applied by the reviewer, 2026-11-15)

# Review of batch CH - "the Shadow" (intelligence, policing, security)

Reviewer `r8-rev-threads-3`, 2026-11-15, under `DECISIONS_R8.md` (the reviewer fixes through the generator, one pass).
Snapshot of the batch before my edits: `review\_work\r8-rev-threads-3\before\CH\`. Helper: `review\_work\r8-rev-threads-3\live.py`
(read-only dumps of live building entries).

Checks at the end (after my edits, against the final plan of 08:50):
* `python staging\CH\_work\gen_ch.py` -> 15 buildings (NW 2, REG 9, WW 4), 73 texts, 28 art rows, 5 re-homes
* `python staging\CH\_work\verify_ch.py` -> `... 6 Preparedness sources, 2 Warden buildings, 5 re-homes, 0 problems`
* `python content\r8\tools_wip\validate_r8.py staging\CH` -> `ERRORS: 0   WARNINGS: 1` (the refused Debris
  Sentinel re-home, finding 9)
* `python tools\hz_validate.py staging\CH` -> 23 errors, all round-8 Types the old tool does not know (7 plan
  technologies, `PROPERTY_HZ_PREPAREDNESS`, `SPECIALIST_HZ_WARDEN`); 28 warnings = technology text keys (no tech XML staged)
* `names_r8.py --batch CH` -> 0 clashes

## Findings

1. **BLOCKER (fixed)** - plan change: Modern Policing moved to the Renaissance (column 60; arrow from Representative
   Democracy; required by Criminology). Its two buildings had become unbuildable at the technology: the Police Radio
   Room needs Radios (trade technology Radio, column 70) and a police building (Sheriff's Office 62, Police Station
   68); the Thames Marine Police Office needed a Police Station / Precinct / Radio Room. The checker also failed
   (the pedia named Radio, Industrial Lifestyle and Forensics).
   Applied: Police Radio Room keeps Modern Policing and gets `TechTypes` TECH_RADIO (the live SIGINT Receivers'
   form), priced at Radio's column 70 (870, unchanged; `hz_validate.py` prices at the latest of PrereqTech and
   TechTypes, and `verify_ch.py` now does the same); Thames Marine Police Office: police-building gate removed
   (coast + population 8 remain), cost now the table at column 60 (3480); Modern Policing pedia ending rewritten
   without arrow claims (records and detective offices led on to Criminology; the forces were created by parliaments
   and councils - Representative Democracy), strategy text names both buildings and Criminology.
2. **BLOCKER (fixed)** - `BUILDING_HZ_THAMES_MARINE_POLICE_OFFICE` gave +1 gold to every `BUILDING_HARBOR`. The
   Harbor obsoletes at Compass (column 49) and is converted to a Port (`CvCity.cpp` 22285-22315: an obsolete
   building leaves the city, `ObsoletesToBuilding` takes its place), so the bonus never paid while its text promised
   it. Applied: `GlobalBuildingExtraCommerces` +1 gold on Commercial Port, International Port and Ocean
   Administration (the live port chain from column 49 on; a replaced port is disabled, so a city earns it once);
   texts say "every port".
3. **FIX (applied)** - capstone `BUILDING_HZ_CAPSTONE_SHADOW`: `GlobalBuildingExtraCommerces` +2 espionage on the
   Informers' Office and +1 research +2 espionage on the Cipher Secretariat (5 commerce per city with both) - the
   size round 7's review cut in all capstones (REVIEW_R7 finding 1, live NWs pay at most about +3 per city). Applied:
   +1 espionage / +1 research +1 espionage (3 per city).
4. **FIX (applied)** - facts a reader would notice: the capstone pedia said MI5 and MI6 were "known since the Second
   World War" by those names (MI5 is the name from 1916) -> "better known as MI5 and MI6"; Special Branch "in 1886
   became simply the Special Branch" (the date is disputed, 1886 / 1887 / 1888 in the sources the author found) ->
   "within a few years"; Secret Services pedia "formed after attempts on the life of Alexander II" (the Okhrana was
   formed after his assassination in March 1881) -> "after the assassination of Alexander II".
4a. **FIX (applied)** - duplicate quotation across batches: the Space Domain Awareness quotation (Kessler and
   Cour-Palais 1978, "Satellite collisions would produce orbiting fragments...") is also batch DF's quotation for
   Orbital Debris Remediation, whose subject it is. CH's is replaced by the Outer Space Treaty, Article VIII
   (registry, jurisdiction and control - "to whom it belongs" is the pedia's own definition of the field), read on
   Wikisource: "A State Party to the Treaty on whose registry an object launched into outer space is carried shall
   retain jurisdiction and control over such object..." - Outer Space Treaty, 1967 (179 characters). A scan of every
   staged `_QUOTE` now finds no duplicate touching CH, CP, CU or CR.
5. **NOTE** - author's question: the AI values Great Detective points like any great-people points
   (`CvCityAI.cpp` 5652-5659: `iGreatPeopleRateChange` is valued regardless of `GreatPeopleUnitType`, +1 for having
   a type). `UNIT_GREAT_DETECTIVE` is a live building GP type (two live World Wonders, the Investigator specialist).
   `bWater` is the coastal gate (`CvCity.cpp` 18298-18303).
6. **NOTE** - engine shape checked: capstone never obsolete, no replacement, `bNeverCapture`, tradition block
   immediately before `<MapCategoryTypes>` behind `USE_TRADITION`; `PrereqAmountBuildings` 3 + 2 of two never-obsolete
   ordinary buildings on earlier technologies; Preparedness on 6 buildings (Radio Room 5, Security Operations
   Center 5, Quantum-Safe Control Network 5 space, Space Surveillance Radar 2, Habitat Approach Watch 2 space,
   capstone 10), sizes 2/5/10, one `PropertyManipulators` block per building, no `GameObjectType`, behind
   `USE_PREPAREDNESS`; Civil Warden slots 1 each on the Radio Room and the Security Operations Center, the tag of
   `specialists_YS.tsv`. Every named live building checked for obsolescence / replacement: Police Station ->
   Precinct and Sheriff's Office are covered by the Or-list; Radar Station, Computer Security Office, Courthouse,
   Intelligence Agency never obsolete; Local Radio Station (replaced late) has the Radar Station as alternative.
   Radios trade at Radio, Paper at Paper.
7. **NOTE** - play: every building measured against its live neighbours (Spy Hideout 200, Courthouse 225, Spymaster's
   Office 368, Sheriff's Office 630, Police Station 800, Security Bureau 830, Intelligence Agency 990, Radar Station
   1180, Computer Security Office 2005; NWs Homeland Security Agency +15 percent espionage everywhere; Classical WWs
   with global building commerce: Changdeokgung +5/+5 per Confucian temple, Euclid, Liber Abaci). Nothing above the
   envelope after finding 3. The Arthashastra's +1 gold +1 espionage per Courthouse never obsoletes - strong in a
   161-city empire but one civilization per world and inside the live Classical pattern; kept.
8. **NOTE** - quotations: the other six are genuine and correctly attributed (Sun Tzu XIII.4 in Giles 1910; Poe, "A
   Few Words on Secret Writing", 1841; Mayne's 1829 instructions; Washington to Elias Dayton, 26 July 1777; the
   decoded Zimmermann telegram; the abstract of Shor's quant-ph/9508027 - a public scientist quoted from his paper).
9. **NOTE** - re-homes (5, judged by hand; the round-8 re-home tool will re-check all): Spy Hideout Monarchy 31 ->
   Spycraft 38 (later; only dependant the Spy Safe House at 52; traits; no Python) - safe; Intelligence Agency 73 ->
   70 and Debris Sentinel 113 -> 91 earlier - safe; Security Bureau 69 -> 70 (one column later; dependant Homeland
   Security Agency at 73) - safe; Spymaster's Office 48 -> 38 is safe but moves only the icon (it still waits for
   its King's Council, Parliaments 48) - the same reason the author gave for not moving the SIGINT Receivers; the
   coordinator may drop the row. Under the acceptance rule of 09:10 (`DECISIONS_R8.md`) `validate_r8.py` refuses
   the Debris Sentinel row (d -28): the building stays on Smart Dust; no CH text says it moves (the Space Fence only
   strengthens it), so nothing to edit - its one remaining warning.

## Files changed by the reviewer

`staging\CH\_work\gen_ch.py` (table rows above; `bcost()` and an optional `and_tech` / `cost_col` per building that
emits `<TechTypes>` after `<PrereqTech>`), `staging\CH\_work\verify_ch.py` (AND-technology price rule), and the
regenerated outputs. `notes_CH.md` not edited (its building table still shows the old Thames gate and capstone
numbers; this review is the record).
