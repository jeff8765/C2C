# Review of batch RG (the Guild) - r11-rev-t2, 2026-11-28

Plan FINAL. All fixes through `_work\gen_rg.py` (and `notes_RG.md`).

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_rg.py` | runs (FINAL plan source, all 7 placed, no PROVISIONAL) | the same |
| `names_r11.py --batch RG` | 0 clashes | 0 clashes |
| `validate_r11.py staging\RG` | ERRORS 0 WARNINGS 0 | ERRORS 0 WARNINGS 4 (R11-F4: the Fabri name four WN builds - ordered by DECISIONS_R11 15; RG and WN install and remove together, said in the notes) |
| `verify_rg.py` | ERRORS 1 (Telerobotic Rover's target Lunar Worker x132 is before Telerobotics x151) | ERRORS 0 WARNINGS 0 |

T = 7, no technology dropped: Collegia x45, Arsenal Production x57, Putting-Out System x60 (Medieval; texts keep the
real centuries), Factory System x77, Scientific Management x95, Occupational Safety x117, Telerobotics x151.

## 2. Rulings

- **Capstone Central Institute of Labour trimmed exactly**: target 1.5 x 1740 x Industrial median 5.63 / 1000 = 14.7;
  was 50.0, now 14.8 (every Mill Village +1 gold, every Time-Study Office +1 research, Great Engineer points 1,
  education 4; the +15 percent production, +6 research, +3 culture and the larger per-copy lines went).
  `bForceNoPrereqScaling 1` as the installed round-8 BUILDING_HZ_CAPSTONE_BELL; the tradition switch is ON (NA staged:
  FreePromoTypes TRADITION_GUILD emitted).
- **Re-homes** (`rehome_check_r11.py`, final plan): Venetian Arsenal -> Arsenal Production SAFE-EARLIER (51 -> 49.5);
  Cottage Industry -> Putting-Out System SAFE-EARLIER (59 -> 49.5, inside -15); `--table` together: nothing waits
  longer. Both kept; the verdict is now the first sentence of each `why`.
- **Fabri, WN land builds** (DECISIONS_R11 15): the Fabri are open from Collegia x45 until the Industrial Era Worker
  (Nitroglycerin x83). They now carry the four WN land builds that window reaches: Summer Pasture (x34), Village Tank
  (Irrigation x27), Tuntian (x58), Saltpetre Beds (Gunpowder x62); not Cattle Ranch (Ranching x94) or Polder (Coastal
  Engineering x116).
- **Units, 8-column rule**: Fabri 45 -> 83 (38 columns). Telerobotic Rover: Telerobotics landed at x151, after its
  target (Lunar Worker, Androids x132), so the edge would hide it at once; the edge was REMOVED - the rover is now a
  non-upgrading sidegrade that needs no Lunar Droid Factory, like the live Lunar Bulldozer (no upgrade). No live unit
  gains or loses a target; the role scan has nothing new.
- **Empire-wide line**: the International Labour Office's +1 health and +1 happy in every city has live Atomic
  precedents BUILDING_HUMAN_RIGHTS_DECLARATION and BUILDING_CARHENGE (each +1 happy, +1 health in all cities) -
  named in the notes; kept. No wonder has a trade route in every city.
- World Wonders vs era median (ceiling 1.6 x): Piazzale 9.98 / 7.97, Lavenham 8.48 / 6.71, Cromford Mill 6.37 / 4.07
  (1.57 x), International Labour Office 8.28 / 5.24 (1.58 x) - all inside.
- Strategy texts: "; it leads to <technology>" removed.

## 3. Facts (the author's MEMORY list; read today on en.wikipedia unless noted)

Confirmed: arsenal < Arabic dar as-sina'a ("Arsenal"); Barcelona Drassanes begun in the 13th century, enlarged in the
14th ("Drassanes Reials de Barcelona"); proto-industrialisation named by Mendels (1969 thesis, 1972 article); Taylor
chief engineer at Midvale; Gastev arrested 7 September 1938, shot 15 April 1939; New Lanark founded 1786 by Dale with
Arkwright; Derwent Valley Mills World Heritage Site 2001; Factory Act 1833 four inspectors ("Factory Acts": "three of
the four inspectors"); Alice Hamilton, Industrial Poisons in the United States (1925), first woman on the Harvard
faculty 1919; radium tolerance level set in 1941 ("Radium Girls"); Lanuvium burial society's by-laws, inscription of
136 AD, joining cost and monthly fees ("Roman funerary practices"); Canadarm2 commanded by ground controllers;
Lavenham Guildhall 1529, bridewell by 1689, workhouse 1787; Pliny, Letters 10.33-34 - read in the Latin at
thelatinlibrary.com: "collegium fabrorum dumtaxat hominum CL" and Trajan's answer that such bodies "hetaeriae eaeque
brevi fient".

Rewritten (no page confirms them): Piazzale's ports "Carthage and Sabratha" and "around 200 AD" (Wikipedia: rebuilt in
the 2nd century AD, some forty guilds) - text and splash; Cromford's "top floor where the family could weave" ->
North Street, "among the first housing ever built for industrial workers" (Wikipedia "Cromford"); Telerobotics'
"in the 2010s astronauts on the station drove robots on Earth" removed.

Still memory, kept as general statements: the Reformation's end of the religious guilds (Lavenham), handloom
weavers' cottages with long upper windows (Weavers' Cottages), the "tria collegia" and the rag-dealers as fire
services (Fabri), Sheridan's book year (notes only).
