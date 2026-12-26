# Review of batch RF "the Forum" (round 11) - reviewer r11-rev-t1, 2026-11-28

Plan FINAL. RF rows: Mixed Constitution x41 (Classical, cc37), Thing Assemblies x48 (Medieval, cc42), Pamphleteering
and Political Parties x74, Mass Petitions x75 (all Renaissance, cc60 - Mass Petitions moved from Industrial),
Opinion Polling x119 (Atomic, cc85), Citizens' Assemblies x133 (Information, **cc96**), Intergenerational
Representation x165 (Transhuman, cc122). Nothing dropped, no spare placed. Generator re-run; no PROVISIONAL line.

| check | before | after |
|---|---|---|
| `validate_r11.py staging\RF` | ERRORS 7, WARNINGS 0 | **ERRORS 0, WARNINGS 0** |
| `names_r11.py --batch RF` | - | 0 clashes |
| `_work\verify_rf.py` | - | **ERRORS 0, WARNINGS 0** (now also checks the 1.6 x ceiling and the exact capstone rule) |

## Rulings (DECISIONS_R11 10)

- **Pamphleteer DROPPED** (a copy of the Entertainer keeps the action label "Entertain"). The generator keeps it as
  `DROPPED_UNITS`, writes no unit files and removes the stale `Horizons_RF_CIV4UnitInfos.xml` /
  `..._ArtDefines_Unit.xml`; texts and art rows no longer name it. No other batch referenced the Type.
- **The Althing** (HC) -> Thing Assemblies: `rehome_check_r11.py` **SAFE-EARLIER** (48 -> 42, nothing stranded) -
  accepted. Thing Assemblies then holds two Thing wonders (the Althing, Tynwald Hill): one is a re-home, so the "one
  wonder per technology in a batch" rule holds.
- **National Citizens' Assembly** (FW) -> Citizens' Assemblies: the plan gives cost column **96** (>= 94), and the
  check says **SAFE-EARLIER** (109 -> 96, -13, inside -15) - accepted.

## Changes (all through `_work\gen_rf.py`)

1. **Capstone Abolition Committee**: Mass Petitions is Renaissance now, so the target is 1.5 x 1160 x 4.07 / 1000 =
   7.1; value 14.6 -> **7.2** (+1 culture on every Pamphlet Press and Campaign Committee Room, the tradition; own
   culture, Lawyer slot and statesman points went). `bForceNoPrereqScaling` 1 as round 8 (CU).
2. **Wonders into 1-1.6 x the era median** (they were measured at provisional prices): Curia Julia 13.73 -> 10.56 (1.33
   x Classical; Comitium bonus +1 gold +1 culture -> +1 culture); Tynwald Hill 12.01 -> 9.68 (1.44 x Medieval; own +1
   happiness gone, statesman points 2 -> 1); Thomason Tracts 6.70 -> 5.66 (1.39 x Renaissance; Pamphlet Press bonus
   -> +1 research); Palais d'Iena 3.41 -> 3.70 (1.06 x Information; it was BELOW the median: research 8 -> 11,
   culture 10 -> 13).
   **Empire-wide**: Tynwald's +1 happiness on every Thing Mound (`BuildingHappinessChanges`, player-wide) - live
   Medieval precedents York Mystery Plays, Westminster Hall, Magnus Liber Organi (each +1 on a building type); kept.
3. **No "it leads to <technology>"**, and the pedia endings that named a neighbouring technology or claimed the order
   of the arrows are rewritten: "The modern Constitution rests on it", "grew into the Parliaments", "the newspaper
   press of Journalism grew out of it", "the one-party states of Communism and Fascism", "Emancipation and Women's
   Suffrage were won", "the survey methods of Computational Sociology grew from these beginnings" (that technology is
   x131 and not even linked), "Such assemblies lead toward Cybersocial Integration". None calls its own technology by
   an era name.
4. **Facts from the saved reports** (fetch_001 / fetch_007, the Forum's report) and my own reads:
   - Abolition Committee: "George Yard, Lombard Street" - Lombard Street is on no page (the society's page: 2 George
     Yard, James Phillips's shop) -> "George Yard, in London" (text and splash). The seal is confirmed (Wedgwood
     medallion page: made "as a seal for the Society", resolved 5 July 1787).
   - Mass Petitions: "signed in their hundreds of thousands" - the page: "up to 100,000 signatures" at the 1792 peak ->
     "signed by tens of thousands".
   - Thomason Tracts: the purchase year differs between two pages (1762 / 1761) -> "in the 1760s".
   - Intergenerational Representation: Knesset commissioner "from 2001 to 2006" - Shlomo Shoham was chosen in 2001 and
     served 2002-2006 -> "until 2006". Finland's committee 1993 confirmed (fi.wikipedia), Hungary 2008 confirmed.
   - Curia Julia 44 / 29 BC, fire of 283, Diocletian; Tynwald (979 by tradition, 5 July, four platforms, Manx and
     English); Literary Digest and Gallup; Mass-Observation 1937; Chartist petitions; New Zealand 1893; British
     Columbia, Ireland: all as fetch_007 reports.
5. **Quotations** - the Forum report left six unverified; I read every one verbatim today:
   Polybius VI.11 (Paton, LacusCurtius); Njal's Saga (Dasent, sagadb.org); Areopagitica (Dartmouth Milton Reading Room
   and Wikiquote p. 34); Madison, Federalist 10 (Avalon); Lincoln, Ottawa debate (NPS); Thucydides II.40 (Crawley, MIT
   Classics); Burke, Reflections (Wikiquote); the abolition motto (the society's seal). No wording changed.

## Engine sense, art

Space buildings (Future Design Council, Generations Chamber) under the Transhuman caps; the Council's big-city gate is
the one-time `ConstructCondition`. Earth ordinary buildings have no gate; every WW needs its thread building in the
city. Art briefs concrete and distinct; the unit's art row is gone with the unit. No worker unit (no WN builds).

## Open

- Nothing for the coordinator. (The RF building pairings of civic batches ID / IE are the civics reviewer's; every RF
  building Type is unchanged.)
