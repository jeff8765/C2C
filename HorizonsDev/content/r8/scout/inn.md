# Scout page - `inn` (the Inn: hospitality and travel for pleasure)

Scout: `r8-scout-arts`, 2026-11-14. Rows: `scout\candidates_r8-scout-arts.tsv` (domain `inn`, 12 rows).
Finale fed: the Chronicle (and C2C's Tourism property - `prop:Tourism` exists in the names file and
`PROPERTY_TOURISM` is used in `Regular_`, `GreatWonders_` and `GroupWonders_CIV4BuildingInfos.xml`; READ, I did
not study its mechanics). Method and tools: see `arena.md` (top); all rows pass `validate.py`.

## 1. What exists (enabled techs of the domain, era, column x)

| tech | era | x | content worth knowing |
|---|---|---|---|
| Caravan Trade (round 7) | Ancient | 26 | Caravanserai, Sultan Han |
| Leisure | Ancient | 28 | Pavilion |
| Plumbing, Central Heating | Ancient | 30, 31 | Hypocausts |
| Mail, Road Building | Classical | 34, 35 | Royal Road; Mansio (round 7) |
| Canal Systems | Classical | 39 | Bath House, Hammam |
| Sanitation | Classical | 41 | Baths of Caracalla, Public Pool |
| Pilgrimage (round 7, the Chart) | Medieval | 46 | Pilgrim Hospice, El Camino de Santiago |
| Economics | Renaissance | 63 | Hotel building |
| Coffeehouses (round 7, the Hearth) | Renaissance | 57 | Cafe Procope, Chocolate House |
| Railroad | Industrial | 68 | Orient Express, Scenic Railway |
| Wildlife Conservation | Industrial | 69 | Yellowstone, National Park |
| Psychology | Industrial | 75 | Amusement Park (!) |
| Franchises, Highway Systems | Atomic | 82 | Diner, Burger Joint; Route 66 |
| Tourism | Atomic | 86 | 52 items: Travel Agency, Motel, Vacation Resort, Cruise Ship Port, Bed 'n Breakfast, Nubian Monuments Campaign ... |
| Gastronomy, Legalized Gambling, Ecology | Atomic | 87 | Guide Michelin; Las Vegas Strip |
| Space Tourism | Information | 101 | Orbital Hotel, Spaceport America |
| Lunar Tourism | Nanotech | 114 | Lunar Hotel, Cislunar Hotel, Orbital Heritage Trust |

Searched: inn, hotel, touris, travel, resort, spa, bath, therm, hammam, onsen, leisure, lodg, hostel, funduq,
fondaco, vacation, cruise, liner, pilgrim, recreat, amuse, theme park, seaside, beach, grand tour, package,
excursion, guidebook, restaurant, heritage, unesco, eco. Between Pilgrimage (Medieval) and Tourism (Atomic) the
tree has **no travel-for-pleasure tech at all**; hospitality has none at any age.

## 2. Candidates in historical order

1. **Public Baths** (Ancient, A) - Mohenjo-daro, Greek baths, Roman thermae, hammam, onsen. From Plumbing; Classical
   Lifestyle needs it (Sanitation through it). Bath House, Hammam, Baths of Caracalla can move here.
2. **Merchant Inns** (Medieval, C) - funduq, Fondaco dei Tedeschi 1228, Hanseatic kontors. From Guilds; Bills of
   Exchange needs it.
3. **Spa Towns** (Renaissance, B) - Spa, Bath, Baden-Baden; Falloppio on medicinal waters (1564); mineral-water
   analysis as early chemistry (Boyle 1685, Priestley 1772). From Physic Gardens; Chemistry needs it.
4. **Grand Tour** (Renaissance, A) - Lassels 1670; Herculaneum 1738, Pompeii 1748; the Dilettanti; Goethe. From Free
   Artistry; Archeology and Romanticism need it.
5. **Restaurants** (Renaissance, B) - Song Kaifeng; Paris 1765/1782; Delmonico's. From Coffeehouses; Gastronomy and
   Franchises need it.
6. **Seaside Resorts** (Industrial, A) - Scarborough, Brighton 1750, Blackpool 1846/1894. From Railroad; Water
   Sports needs it.
7. **Package Tours** (Industrial, A) - Thomas Cook 1841, Nile 1869, traveller's cheques 1891, Baedeker. From
   Railroad; Tourism needs it.
8. **Grand Hotels** (Industrial, C) - Tremont House 1829, Fifth Avenue Hotel 1859 (first hotel lift), Savoy 1889.
   From Gas Lighting; Elevators needs it.
9. **Theme Parks** (Atomic, A) - Luna Park 1903, Efteling 1952, Disneyland 1955, Walt Disney World 1971. From
   Animation; Tourism needs it. Amusement Park (on Psychology) and Disneyland (on Animation + Civil Engineering)
   can move here.
10. **World Heritage** (Atomic, A) - Abu Simbel moved 1964-68, the Convention 1972, Memory of the World 1992, CyArk
    2003. From Tourism (also Human Rights); Digitization needs it. UNESCO Heritage Site (on Globalization) and the
    Nubian Monuments Campaign project can move here.
11. **Ecotourism** (Atomic, C) - Galapagos rules, Rwanda gorilla tourism 1979, Costa Rica, the word 1983. From
    Ecology; Conservation Biology needs it.
12. **Planetary Parks** (Nanotech, B) - Cockell and Horneck 2006, NASA 2011 Apollo-site guidelines, the 2020 US
    heritage-in-space act. From Lunar Tourism; Planetary Terraforming needs it.

## 3. The thread I would pick (8)

Public Baths -> Spa Towns -> Grand Tour -> Restaurants -> Seaside Resorts -> Package Tours -> Theme Parks ->
World Heritage (-> Planetary Parks as the 9th if the thread must reach Nanotech).

Why: the bath, the cure, the educational journey, eating out, the beach, the ticket, the park, the protected
site: each is a real turning point of leisure travel, they fill the empty stretch between Pilgrimage and Tourism,
and each has an existing dependent. Two of them (Package Tours, Theme Parks) both feed Tourism - the weave may
use one as an arrow and one as an icon (Tourism has 2 AND icons now).

## 4. Into the finale (the Chronicle)

The Inn meets the Chronicle at heritage: the Grand Tour invented "visiting the past", World Heritage made it an
international duty, Planetary Parks extends it beyond Earth (Tranquility Base as the first off-world heritage
site; the existing Orbital Heritage Trust on Lunar Tourism already points that way). A finale input could be
"heritage sites kept" (World Heritage buildings, natural wonders' Wonder-of-Nature buildings of round 6) plus the
Tourism property as a measure of how much of the world people come to see.

## 5. Doubts

- **The one that matters:** two of the strongest Inn techs are not purely "inn": World Heritage is as much the
  Chronicle's (or a heritage domain's, if another scout holds one) and Restaurants could be claimed by round 7's
  Hearth thread. They are tabled here because hospitality and heritage tourism are their engines.
- The Planetary Parks -> Planetary Terraforming link (x~115 -> x137, Stellar) is long and rests on a 2006 policy
  proposal: sober, but thin; the Inn's late end is weak because Space Tourism and Lunar Tourism already exist.
- Spa Towns -> Chemistry: mineral-water analysis was one strand of early chemistry, not its origin; defensible
  as an icon, not as an arrow.
- Package Tours and Seaside Resorts both hang from Railroad; Steam Power (x67) or Screw Propeller (x68, Cook's Nile
  steamers) are alternative sources for one of them.
- Grand Hotels and Merchant Inns are C: their dependents (Elevators, Bills of Exchange) need them only weakly.
