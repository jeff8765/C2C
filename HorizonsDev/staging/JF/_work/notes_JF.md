# Batch JF - the Fleece (round 14 "Cavalcade", Part I thread) - author r14-th2, 2026-12-05

Generator `_work\gen_jf.py` (ONE table) + writer `_work\emit_r14t.py` (same file as JT / JL). Outputs:
`Modules\Horizons\Horizons_JF_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_JF_CIV4GameText.xml`,
`techs_JF.tsv`, `_work\art_JF.tsv`. State: validator `ERRORS: 0  WARNINGS: 0`; `cost_r14.py check` 0 PRICE / WEAK;
`names_r14.py --batch JF` 0 clashes; own check 0 problems.

## 1. The list (every building on its plan technology)

| Type | name | kind | tech (col) | iCost | gates | effect |
|---|---|---|---|---|---|---|
| BUILDING_HZ_DROVE_ROAD_STATION | Drove Road Station | REG | Transhumance (47) | 280 | Sheep / Wool | +1 food, +1 gold |
| BUILDING_HZ_SHEEPCOTE | Sheepcote | REG | Transhumance | 280 | - | +1 food, +1 health, disease -2 |
| BUILDING_HZ_SHEARING_SHED | Shearing Shed | REG | Transhumance | 280 | Sheep / Wool | +1 prod, +1 gold |
| BUILDING_HZ_COMBING_SHOP | Combing Shop | REG | Worsted Weaving (62) | 380 | Sheep / Wool | +2 prod, +1 gold, air poll 1; replaced by Worsted Mill |
| BUILDING_HZ_CLOTH_HALL | Cloth Hall | REG | Worsted Weaving | 380 | - | +2 gold, +1 culture, tourism 1 |
| BUILDING_HZ_CAPSTONE_FLEECE | Wool Exchange | NW capstone | Worsted Weaving | 760 | PrereqAmountBuildings 2 Shearing Shed + 2 Cloth Hall, bForceNoPrereqScaling | every Cloth Hall +1 gold; +10 percent gold, +1 trade route (7.9 vs 7.6 = 1.04 x) |
| BUILDING_HZ_STAPLE_HALL | Staple Hall | REG | Wool Staple (62) | 380 | - | +10 percent gold, +1 trade route; replaced by Wool Warehouse |
| BUILDING_HZ_WOOLMENS_HALL | Woolmen's Hall | REG | Wool Staple | 380 | - | +1 gold, +2 culture, Merchant 2 |
| BUILDING_HZ_HONRADO_CONCEJO_DE_LA_MESTA | Honrado Concejo de la Mesta | WW | Wool Staple | 2280 | pop 6, Drove Road Station | +2 food, +4 gold, +10 percent gold, +1 trade route, Merchant 2, every Drove Road Station +1 gold (16.6 vs 15.3 = 1.08 x) |
| BUILDING_HZ_STUD_FLOCK_FARM | Stud Flock Farm | REG | Merino Breeding (79) | 580 | Sheep / Wool | +2 food, +2 gold |
| BUILDING_HZ_WOOL_WAREHOUSE | Wool Warehouse | REG | Merino Breeding | 580 | - | +2 gold, +15 percent gold, +1 trade route; replaces Staple Hall |
| BUILDING_HZ_PIECE_HALL_OF_HALIFAX | Piece Hall of Halifax | WW | Merino Breeding | 3480 | pop 8, Cloth Hall | +5 gold, +2 culture, +10 percent gold, +1 happy, +1 trade route, Merchant 2, tourism 3 (17.7 vs 14.2 = 1.25 x) |
| BUILDING_HZ_WORSTED_MILL | Worsted Mill | REG | Machine Combing (99) | 870 | Sheep / Wool | +3 prod, +10 percent prod, +3 gold, air poll 2, water poll 2; replaces Combing Shop |

Chains: Combing Shop -> Worsted Mill; Staple Hall -> Wool Warehouse (ReplacementBuildings on the older building).
**Change from the plan (coordinator to confirm):** the plan's chain "Drove Road Station -> Shearing Shed" is dropped:
both sit on Transhumance (column 47), so the station would be replaced the moment it could be built. Both stand
unreplaced; the Mesta strengthens every Drove Road Station, and the capstone counts Shearing Sheds.
Capstone prerequisites are never replaced (Shearing Shed, Cloth Hall), both reachable by Worsted Weaving. Decision 12:
Mesta (1273) Medieval tech; Piece Hall (1779) on a Renaissance tech - dated after, not before, its tech era; no re-home.
The capstone's subject (Bradford, 1864-67) is later than its Medieval tech, as the plan sets it. Plan effect "+commerce
from pastures / with sheep" -> a Sheep or Wool prerequisite with flat yields (no per-bonus tag used). Sydney and
Melbourne exchanges (plan phrase) are not mentioned: not fetched.

## 2. Technologies (`techs_JF.tsv`)

| tech | advisor | flavours | quote |
|---|---|---|---|
| TECH_HZ_TRANSHUMANCE | GROWTH | GROWTH 4, GOLD 3, PRODUCTION 2 | Varro, On Agriculture II.1.16 (Loeb 1934, LacusCurtius) |
| TECH_HZ_WORSTED_WEAVING | ECONOMY | PRODUCTION 4, GOLD 3, CULTURE 1 | Chaucer, General Prologue, the Friar (Purves modernised text) |
| TECH_HZ_WOOL_STAPLE | ECONOMY | GOLD 5, GROWTH 1 | Chaucer, General Prologue, the Merchant (same text) |
| TECH_HZ_MERINO_BREEDING | GROWTH | GROWTH 4, GOLD 4, SCIENCE 2 | Virgil, Georgics III, trans. James Rhoades |
| TECH_HZ_MACHINE_COMBING | ECONOMY | PRODUCTION 5, GOLD 3 | Ruskin, "Traffic" (Bradford), The Crown of Wild Olive |

## 3. Sources (fetched 2026-12-05 by this author; quotations checked verbatim)

- Varro: https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Varro/de_Re_Rustica/2*.html (Loeb 1934)
- Chaucer: https://www.gutenberg.org/cache/epub/2383/pg2383.txt (ed. D. Laing Purves)
- Virgil: https://www.gutenberg.org/cache/epub/232/pg232.txt (Rhoades; also the "soft pencotes ... straw and fern ...
  scab and loathly foot-rot" and the black-tongued ram passages)
- Ruskin: https://www.gutenberg.org/cache/epub/26716/pg26716.txt (Lecture II, Traffic, delivered in the Town Hall,
  Bradford)
- https://en.wikipedia.org/wiki/Transhumance : definition, trans + humus, tratturi up to 100 m wide, over 100 km,
  mounted police from the 17th c., UNESCO intangible heritage (list of countries)
- https://en.wikipedia.org/wiki/Mesta : Honrado Concejo, Alfonso X charter 1273 replacing four older documents, Cabana
  Real, canadas protected in perpetuity and still public domain, Old Castile / Leon -> Extremadura / Andalusia, over 2.5
  million sheep 1436-1549, merino exports from the late 15th c., dissolved 1836, entregadores and the watering and
  resting stations, four cañada systems, tolls swamping the courts
- https://en.wikipedia.org/wiki/Worsted and https://en.wikipedia.org/wiki/Worstead : Worstead / North Walsham / Aylsham
  12th c., Flemish weavers, long-staple pasture wool (Teeswater, Leicester, Romney Marsh), washed, gilled, combed with
  heated long-tooth combs, oiled, spun; stronger, finer, smoother, harder
- https://en.wikipedia.org/wiki/Merchants_of_the_Staple and https://en.wikipedia.org/wiki/Staple_port : 1314 rule,
  Mayor of the Staple, charter 1319, Antwerp / Saint-Omer / Bruges, Westminster 1353, Staple Inn 1378, Calais 1363,
  26 traders, monopoly for taxes, defence of Calais, lost 1558; stabile emporium; Weever quoting Guicciardini
- https://en.wikipedia.org/wiki/Woolsack : Edward III, Lord Chancellor on a wool bale
- https://en.wikipedia.org/wiki/Merino : Iberian origin, monopoly, capital punishment, courts of France / Saxony /
  Prussia / Sweden, Saxony from 1765, Escurials to the Dutch 1790, Cape Colony, 1797 sheep to Macarthur, Marsden, Cox
- https://en.wikipedia.org/wiki/M%C3%A9rinos_de_Rambouillet : Segovia 1786, only flock at the Bergerie Nationale
- https://en.wikipedia.org/wiki/Combing : top, noil, Noble (1853), Heilman (1846), Lister, Holden, French comb dominant
- https://en.wikipedia.org/wiki/Samuel_Cunliffe_Lister,_1st_Baron_Masham : nip comb, hot dirty tiring job, Manningham
  Mills, multi-millionaire, thousands of jobs
- https://en.wikipedia.org/wiki/Isaac_Holden : square motion, patented by Lister 1848, Holden drafted it, lifelong
  dispute, Saint-Denis 1848, Croix and Reims
- https://en.wikipedia.org/wiki/Piece_Hall : handbill 1774, purpose quotation, opened 1 Jan 1779, 315 rooms, central
  open courtyard, architect unknown, Saturdays ten to twelve (Lewis 1831), Halifax Corporation 1868, reopened 2017,
  Grade I
- https://en.wikipedia.org/wiki/Wool_Exchange,_Bradford : 1864-67, Lockwood and Mawson, Palmerston, Ruskin, Venetian
  Gothic, statues of Edward III and Saint Blaise, hammer-beam roof, granite columns, verbal contracts, members' tickets,
  conditioning house on Canal Road, staple length and dry weight, water a favourite swindle
- https://en.wikipedia.org/wiki/Cloth_hall and https://en.wikipedia.org/wiki/Cloth_Hall,_Ypres : names, medieval to
  18th c., wares, trade routes / lodging / customs posts; Ypres finished 1304, 125 m, belfry 70 m, rebuilt 1933-67
- https://en.wikipedia.org/wiki/Arte_della_Lana : greater guild, 30,000 workers, a third of the city, 100,000 lengths,
  syndics, guildhall 1308 with tower-house; https://en.wikipedia.org/wiki/Wool_church : Long Melford, merchants' gifts
- https://en.wikipedia.org/wiki/Shearing_shed : shearers, classing, packs, storage, siting, Tom Roberts 1890
- https://en.wikipedia.org/wiki/Wool_classing : uniform lines, wool table, skirting, crimp and fibre diameter
- https://en.wikipedia.org/wiki/Pen_(enclosure) (Sheepfold redirect): enclosures by region and materials

Dropped as unconfirmed: comb-pot, combers' pay, Saint Blaise as the combers' patron, Heilmann's home, Sydney and
Melbourne wool exchanges, "sealed cloths" (plan phrase).

## 4. Art (`_work\art_JF.tsv`): 5 tech icons, 13 building icons, 3 splashes (2 WW + capstone).
