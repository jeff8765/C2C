# Batch JV - "the Ballot" (round 14 thread: lot, ballot, electors, secret vote, fair count) - notes

Author `r14-th1`, 2026-12-05. Generator `_work\gen_jv.py` (ONE table; writer `_work\emit_jv.py`, a copy of JD's),
own checker `_work\verify_jv.py`, sources `_work\src\*.txt` (Wikipedia extracts, first line = URL); primary texts
fetched into the session scratchpad (Gutenberg: KJV ebook 10, Aristotle Politics tr. Ellis 6762, Mill Representative
Government 5669; Avalon Project: Golden Bull tr. Henderson; un.org UDHR).
Output: `Modules\Horizons\Horizons_JV_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_JV_CIV4GameText.xml`,
`techs_JV.tsv`, `_work\art_JV.tsv` (6 tech icons, 13 building icons, 3 splashes).

Checks (2026-12-05): `validate_r14.py` -> `ERRORS: 0  WARNINGS: 0`; `cost_r14.py check` -> 13 ok, 0 PRICE / WEAK;
`names_r14.py --batch JV` -> 0 clashes; `verify_jv.py` -> ERRORS 0.

## 1. The list

Technologies (plan rows, unchanged): Sortition (46) > Ballot Tablets (47) > Electoral Colleges (62) > Secret Ballot (99)
> Proportional Representation (122) > Election Observation (126). Effects column empty.

| Type | name | kind | tech | iCost | effect | chain / gate |
|---|---|---|---|---|---|---|
| BUILDING_HZ_ALLOTMENT_COURT | Allotment Court | REG | Sortition | 280 | +1 gold, +1 culture, crime -3 | -> Electoral Office at Secret Ballot |
| BUILDING_HZ_OSTRAKA_PIT | Ostraka Pit | REG | Sortition | 280 | +1 culture, crime -3 | - |
| BUILDING_HZ_KLEROTERION_OF_THE_ATHENIAN_AGORA | Kleroterion of the Athenian Agora | WW | Sortition | 1680 | +2 gold, +3 culture, +1 happy, Allotment Court +1 gold / Ostraka Pit +1 culture each, GP Statesman 2, crime -5, tourism 1 | pop 5, Allotment Court in city; value 17.6 vs 13.4 (1.31 x) |
| BUILDING_HZ_VOTING_ENCLOSURE | Voting Enclosure | REG | Ballot Tablets | 280 | +2 culture, +1 happy | -> Polling Station at Secret Ballot |
| BUILDING_HZ_BALLOT_URN_MAKER | Ballot Urn Maker | REG | Ballot Tablets | 280 | +2 prod, +1 gold | - |
| BUILDING_HZ_ELECTORS_CHAMBER | Electors' Chamber | REG | Electoral Colleges | 380 | +1 gold, +2 culture, GP Statesman 1, crime -3 | -> Electoral Office at Secret Ballot |
| BUILDING_HZ_CONCLAVE_HALL | Conclave Hall | REG | Electoral Colleges | 380 | +2 culture, +1 happy, GP Prophet 1 | - |
| BUILDING_HZ_DOGES_PALACE | Doge's Palace | WW | Electoral Colleges | 2280 | +3 gold, +4 culture, +1 happy, anarchy -25 percent, Electors' Chamber +1 gold +1 culture / Conclave Hall +1 culture each, GP Statesman 2, tourism 2 | pop 6, Electors' Chamber in city; value 23.0 vs 15.3 (1.50 x) |
| BUILDING_HZ_POLLING_STATION | Polling Station | REG | Secret Ballot | 870 | +2 culture, +2 happy, crime -5 | chain end |
| BUILDING_HZ_ELECTORAL_OFFICE | Electoral Office | REG | Secret Ballot | 870 | +2 gold, +2 culture, -10 percent maintenance, GP Statesman 1, crime -5 | chain end (two predecessors) |
| BUILDING_HZ_CAPSTONE_BALLOT | Hall of the Great Council | NW capstone | Secret Ballot | 1740 | Polling Station / Counting Hall +1 gold +1 culture, Electoral Office +2 gold; +2 gold, +4 culture, +2 happy, GP Statesman 2, tourism 2 | 2 Polling Station + 2 Electoral Office, bForceNoPrereqScaling |
| BUILDING_HZ_COUNTING_HALL | Counting Hall | REG | Proportional Representation | 1685 | +2 gold, +3 culture, +2 happy, crime -3 | - |
| BUILDING_HZ_ELECTION_OBSERVERS_MISSION | Election Observers' Mission | REG | Election Observation | 1685 | +3 culture, +1 happy, 1 free Envoy, crime -10 | - |

No re-home: Kleroterion c. 350 BC on a Classical tech, Doge's Palace 1340 on a Medieval tech.

## 2. Decisions

1. Chains, no-food rule, GBEC precedent, capstone bar: as JD notes section 2. Capstone: tool bar 14.7 (own 1740);
   inclusive bar (1740 + 2 x 870 + 2 x 870 = 5220) = 1.5 x 5.63 x 5.22 = 44.1; value 45.3 = 1.03 x.
   Electoral Office is at least as good as both its predecessors in every line.
2. Doge's Palace iAnarchyModifier -25: player-wide, but on a World Wonder (one per world) with the live precedent the
   brief names; the value tool does not count it, so the palace's real strength is a little above 1.50 x.
3. Plan effects changed: Ostraka Pit "fewer revolts, small unhappiness" -> crime -3, no unhappiness (no honest local
   revolt tag); Conclave Hall "shorter anarchy" -> none (an anarchy modifier on an ordinary building stacks per city
   and is player-wide), keeps culture + Great Prophet; Polling Station "+happiness under elected governments" ->
   plain +2 happiness (no civic-conditional happiness tag used); Electoral Office "+stability, -maintenance" ->
   -10 percent city maintenance + crime -5; Counting Hall "+happiness with many cultures" -> plain +2 happiness;
   Observers' Mission "+diplomatic standing, +stability in conquered cities" -> one free Envoy, crime -10, +1 happy.
4. Plan facts NOT confirmed, therefore not used: "Belgium 1899" (en Proportional representation names D'Hondt 1878 and
   Ticino 1890, not Belgium's first list election); "Nicaragua 1990" (not on the fetched pages). Pliny's line on the
   ballot law (quoted on en Ballot laws of the Roman Republic) could not be checked in a full translation and was not
   used; Cicero's De Legibus III was not fetchable.
5. Tech quotes: Proverbs 16:33 (KJV), Aristotle Politics IV.9 (Ellis), Golden Bull ch. 2 (Henderson), UDHR 21 (3),
   Mill Considerations ch. VII, UDHR 21 (1) - each verified verbatim; ellipses mark cuts. Two UDHR quotes in one
   thread: a reviewer may swap one.

## 3. Sources (fetched 2026-12-05; `_work\src\*.txt`)

- Sortition / Allotment Court / Kleroterion: en Sortition (lot as the mark of democracy, Aristotle / Herodotus,
  self-selection, dokimasia, one-year terms); en Kleroterion (uses, slab and tube, tokens by tribe, two-colour dice,
  before 403 BC queue, from 370 BC machines, Aristotle's text found 1879, Agora finds of the 1930s dated 2nd c. BC,
  Dow 1939).
- Ostraka Pit: en Ostracism (ostraka as scrap paper vs papyrus, sixth month, 6,000 quorum, ten years, return without
  stigma, first 487 BC, last Hyperbolus c. 417 BC, about 12,000 ostraka from agora and Kerameikos, Megacles 4,647,
  phases 480s / 461-443 / 417-415).
- Ballot Tablets / Voting Enclosure / Urn Maker: en Ballot laws of the Roman Republic (four laws 139 / 137 / 131 /
  107 BC, tribunes, Coelius Caldus and treason, A / D jury tablets, Cicero's "unknown and sordid agitator", Marian law
  narrowed the pontes, aimed at limiting corruption); en Saepta Julia (Campus Martius, Caesar, Agrippa 26 BC, Ovile,
  Forma Urbis, wall by the Pantheon); en Ballot box (oral vote then wax tablet, sitella / urna / cista, Greek tokens,
  blackball, Pontefract 1872 box with liquorice stamp).
- Electoral Colleges / Electors' Chamber / Conclave Hall / Doge's Palace: en Doge of Venice (1268 rules to 1797, ten
  rounds, 41 electors, 25 votes, surveillance of the doge); en Conclave (Viterbo 1268-1271, bread and water, roof,
  Ubi periculum 1274 at Lyon, two servants, rations at day four and nine, Celestine V 1294); en Golden Bull of 1356
  (Charles IV, seven electors, majority four of seven, Frankfurt) + Avalon text ch. 2; en Doge's Palace (810, 1340,
  lagoon front, 1532 counting, museum 1923).
- Capstone: en Doge's Palace (Great Council chamber 53 x 25 m, painters, fire 1577, Triumph of Venice 1582, frieze of
  76 doges by Tintoretto and mostly his son).
- Secret Ballot / Polling Station / Electoral Office: en Secret ballot (Tasmania 7 Feb 1856, Victoria 19 March 1856,
  Nicholson, South Australia, party-printed ballots, Ballot Act 1872, Pontefract 15 Aug 1872, treating, Belgium 1877,
  Massachusetts 1888); en Polling place.
- Proportional Representation / Counting Hall: en Proportional representation (Hill 1819, Andrae Denmark 1855, Hare
  1857, Mill 1867, Tasmania 1896, D'Hondt 1878, Ticino 1890, Ireland 1921, 85 countries, Irish 3-5 seat districts);
  en Single transferable vote (transfers of surplus and eliminated votes).
- Election Observation / Observers' Mission: en Election monitoring (definition, 1857 Moldavia and Wallachia, under
  10 percent in the 1960s, organisations, domestic groups, low-quality monitors); en United Nations Transition
  Assistance Group (April 1989 - March 1990, Resolution 435, November 1989 elections free and fair, independence).

## 4. Doubts / for the coordinator

- Decision 4 (plan facts). Capstone bar as in JD. Doge's Palace anarchy modifier (decision 2).
