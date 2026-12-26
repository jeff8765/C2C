# Review of batch FR (round 17 "Mosaic", Renaissance) - reviewer r17-rev2, 2026-12-19

## 1. Rebuild and re-check (last lines)

| check | before | after |
|---|---|---|
| `gen_fr.py` | FR: 0 text fault(s) | FR: 0 text fault(s) |
| `validate_r17.py staging\FR` | ERRORS: 0  WARNINGS: 0 | ERRORS: 0  WARNINGS: 0 |
| `cost_r17.py check` | 0 PRICE / WEAK | 0 PRICE / WEAK |
| `value_r17.py` | 27 buildings, 0 flagged, production share 0.45 | 27 buildings, 0 flagged, production share 0.45 |
| `names_r17.py --batch FR` | 0 clashes | 0 clashes |
| `verify_fr.py` | 0 faults | 0 faults |

## 2. Against the plan

23 plan rows, need 27, staged 27 (20 ordinary, 2 NW, 5 WW); every row met; no religion / corporation / civic /
resource gate; coast only for the two ship buildings (Gun Wharf, Naval Architects' Office).

## 3. Worth building

Every ordinary building 15.0-27.8 per 1,000 (band 13.1-30.3), NWs 32-40 (band 32.1-79.1), WWs 11.5-14.7 (band
9.2-14.8). Production on every workplace (9 of 20 = 0.45).
- **Changed - War School (NW):** education 30 was one big number filling the band (8.6 of 27.9 a turn; pack NWs
  carry 6-15). Spread over things an officers' school gives: education 30 -> 12, research 10 -> 12, + culture 2,
  Great General points 3 -> 6. 32.8 -> 39.7 per 1,000, no flag; strategy text follows.
- **Engine fact corrected in the notes:** the author called `iGreatGeneralRateModifier` city-local; it is PLAYER-wide
  (`CvPlayer.cpp:7572` in c2cbuild21, processBuilding). The War School's +25 percent is empire-wide; same-era live
  precedents named in `notes_FR.md` (Independence Hall 25, Srirangapatna Fort 20, Palaces of Abomey 15, Royal
  Artillery College 15 - all Renaissance). Kept at 25.
- Proof House (NW): crime -6 and preparedness 5 carry 20 of its 34.6 a turn; the crime line has a basis (the
  company's power to search for and seize unproved guns) and is a modest number - kept. A player gets +6 production
  +10 percent, +20 percent military production, +3 gold, +3 XP for gun units: worth it in a military city.
- Bock Casemates +50 percent defence is local (iDefense) - fine for a fortress wonder.

## 4. Theme

All items fit their technologies; wonders 7 of 27 (0.26). Author's doubts, settled:
- Royal Gunpowder Mills: the World Wonder is the Waltham Abbey works, making powder from the mid-17th century (in
  the era); "Royal" is the name the site is known by, and the text dates the Crown purchase (1787) honestly. Kept.
- Bock Casemates at Mine Warfare: underground galleries under a fortress, enlarged 1744 - fits mine and countermine
  warfare; the text makes no claim it cannot source. Kept.
- Naval Architects' Office (Chapman, 1768 / 1775) is an ordinary building; the WW date rule does not apply. Kept.
- Faneuil Hall names the slave-trade money plainly, museum tone, from the source. Good.

- **Decision 11, display name:** the World Wonder now shows as "Waltham Abbey Powder Mills" (name free, claim moved
  to it with `names_r17.py`); Type `BUILDING_HZ_ROYAL_GUNPOWDER_MILLS` and art id `hz_royal_gunpowder_mills` stay. The
  pedia now says the mills became the Royal Gunpowder Mills only when the Crown bought them on 18 October 1787
  (source `Waltham_Abbey_Royal_Gunpowder_Mills`). FR checks rerun: validator 0/0, cost 0 PRICE/WEAK, value 0 flagged,
  names 0 clashes, `verify_fr.py` 0 faults.

## 5. Facts

The author fetched every page (`_work\src`). I re-checked nearly every number and date against them (helper
`rev_grep.py`): Rundetaarn (Leiden 1632, 1625, 7 July 1637, 1642, 7.5 turns, 34.8 m, Peter the Great 1716), John VII
(1561, 1616, Christian IV letter, Schaumburg-Lippe, Steuben), Leviathan (1651, Bosse, over 300 figures), Cabildo (4-12,
24, 1 January, corregidores), lead glass (1.5 -> 1.7-1.8, 1674, Henley, two teams), Gun Wharf (1521, 1676, 1706-1714,
150 m, 1710, Square Tower), Cimento (1657, Borelli, Viviani, motto, decade), lenses (1595, 1608), pinery (1685, 1715,
15 tonnes, Heligan), patents (1416, 1421, 1450, 1474), Jonathan's (1680, 1694, 1698, 1761, 150, 1773, Defoe 1719),
Chapman (1721, 1748, Simpson, 1768, 1775), Waltham (18 October 1787, 10,000 pounds, 18 months, February 1789, 300
years, one of three), yakhchal (400 BC, Akbar 14 stages, two days, saltpetre, Fatehpur Sikri), debating (1726, 1747,
1755, 1780 / 35 / 650-1,200, all genders), Bock (963, 1684, 1744 Neipperg, 110 x 7 m, 1,200, Carnot, 1867), law
libraries (late 15th c, Viner 1756), Pump Room (1706, 1793, 28 December 1795), rifling (1480, 1498, 1520, Baker 1800,
11 of 12 in a 6-foot circle), Gunmakers (1637, GP, 1657 Aldgate, 1675), Burgesses (22, six, 30 July 1619, 1642-1776),
Faneuil (1740, 1742, 1761, 14 March 1763, 1806), husting (1719), Ketley (1775, Golden Cross, 60 Snow Hill). All found.
- **Changed - Bottega:** "the patronage of Lorenzo de' Medici and his son Piero" (the source's wording, doubtful:
  Piero di Lorenzo was born 1472, Verrocchio died 1488; the patrons were more likely Piero di Cosimo and his son
  Lorenzo) -> "the patronage of the Medici".

## 6. Text rules

ASCII, no percent sign, no ':' in a Description, word windows (0 text faults, validator 0 warnings). Museum tone on
the powder, rifle and proof texts; living society (Cogers) named only in a pedia, not as an item name.

## 7. Art requests

`art_FR.tsv` 34 rows (27 buttons + 7 splashes). Changed two buttons whose silhouettes repeated a neighbour:
- Burgesses' Hall (brick hall with cupola - the same shape as Faneuil Hall's button on the same technology) -> a long
  low timber meeting house with a ballot box at the door (the 1619 assembly met in a timber church).
- Hustings (speaker on a platform before a crowd - the same as the Debating Society's button) -> an empty open-air
  timber scaffold draped in party ribbons, a poll book at its foot.

## Open

Nothing for the coordinator from FR.
