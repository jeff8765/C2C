# Review of batch ZR (reviewer r14-rev-w, 2026-12-05)

## 1. Rebuild and re-check
| check | before | after |
|---|---|---|
| `gen_zr.py` | `ZR: 0 fault(s)` (7 wonders, ratios 1.04-1.16) | `ZR: 0 fault(s)`, same numbers |
| `names_r14.py --batch ZR` | 0 clashes | 0 clashes |
| `validate_r14.py` | `ERRORS: 0  WARNINGS: 0` | `ERRORS: 0  WARNINGS: 0` |
| `cost_r14.py check` | 7 ok, 0 PRICE / WEAK | same |

## 2. Against the plan (W3)
All 7 main rows present; reserve Palais Garnier rightly unused (no W3 row in `wonders_taken_by_threads.tsv`).
Homes are the plan's, live, enabled, not bGlobal, columns 79-94, one per tech.

## 3. Facts (re-fetched by me, en.wikipedia.org article pages, 2026-12-05)
Confirmed: Hawa Mahal (edge of the City Palace to the zenana, 1799, Sawai Pratap Singh grandson of Jai Singh,
Khetri Mahal, Lal Chand Ustad, five storeys, ~15 m, red and pink sandstone, 953 jharokhas, lattice for royal women,
breeze cooling, the street face is the back, 2006 renovation after 50 years); Library of Congress (24 April 1800,
Adams, 5,000 dollars, Capitol November 1800, August 1814 burning, Jefferson's offer within a month, January 1815,
6,487 books of subjects beyond a legislative library, 24 December 1851 fire two-thirds, 1870 two copies, 1890-1897
Jefferson Building, de facto national library, 173 million items, 470+ languages); Great Wave (Hokusai 1760-1849,
late 1831, first of the Thirty-six Views, oshiokuri-bune with live fish for Edo Bay, claws of foam, Prussian blue
resistant to fading, imported from Holland from 1820, revolutionised prints, European perspective, ~100 surviving,
19th-century collections, Monet / van Gogh / Debussy, "possibly the most reproduced image"); Eastern State
(25 Oct 1829, Haviland, seven corridors of heated skylit cells, 500 in isolation, hub and spoke, Walnut Street Jail,
reform not punishment, warden's daily visit by law, largest and most expensive US public structure, model for 300+
prisons, Dickens and Tocqueville, solitary abandoned by 1913, used until 1971, NHL); Origin of Species ("big book",
Beagle 1830s, Wallace's parcel 18 June 1858 from the Maluku Islands, Linnean Society 1 July 1858 little reaction,
"abstract", John Murray, 24 Nov 1859, fifteen shillings, 1,250 copies taken up on 22 Nov, common descent through a
branching pattern, sixth edition 1872, foundation of evolutionary biology); Lick (carpenter and piano maker,
700,000 dollars, Mount Hamilton east of San Jose, county road for horse and mule wagons, 1876-1887, buried 1887
under the telescope site, 36-inch Clark lens, first light 3 Jan 1888, largest refractor until 1897, University of
California May 1888, first permanently occupied mountain-top observatory, Barnard's photographs, Amalthea 1892).

Changed (Darjeeling pedia, through `gen_zr.py`):
- "Over about 88 kilometres it climbs from about 100 metres ..." -> "Extended in 1962 to New Jalpaiguri, it now
  climbs over about 88 kilometres from about 100 metres ...": the 88 km and the 100 m are the line from New
  Jalpaiguri (extended in 1962), not the 1881 line from Siliguri the sentence before describes.
- "Tea bound for Kolkata was gathered at stations along the line" -> "Jorebungalow station was a storage point
  for tea bound for Kolkata": the page names one station only.
Rest of Darjeeling confirmed (Prestage, Eastern Bengal Railway, Siliguri, accepted 1879, built 1879-1881, 610 mm,
zig-zags and loops, Ghum 2,260 m highest station in India, B-class 1889-1925 British-built, tourist trains,
UNESCO 5 Dec 1999).

## 4. Text rules
ASCII, no percent sign, no colon in names, pedias 139-151 words, strategies without digits. Eastern State in
museum tone (reform, isolation, overcrowding) - no glamour. A book (Origin) and a print (Great Wave) as World
Wonder buildings: decision 13 allows a book or a deed; a print is the same reading. The Library of Congress is a
public library (decision 13: yes).

## 5. Engine sense and balance
- Shape as ZP / ZQ; tags pass the validator. Measured values 1.04-1.16 x median 5.63. No food, no population.
- **Library of Congress, free Library in every city** (`FreeBuilding` BUILDING_LIBRARY; the live definition is
  XR's forced one in `zDepend_Horizons_XR_CIV4BuildingInfos.xml`, no ObsoleteTech, no replacement). Valued the
  way `tools\wonder_rebalance.py` itself does (`value(k, e, bval)`: the free building's value, capped at 3 u, x 10
  cities x 0.6) it adds 93 to 23 = 5.46 x median - far over. By hand it is worth little: the Library is a
  TECH_LITERATURE building that nearly every city holds by column 79, and the LIVE National Wonder **National
  Library Service** (TECH_LIBERALISM, column 70, iCost 1030) already gives exactly this free Library in every
  city - the closest precedent, which the notes missed (theirs: Smithsonian 67 Museum, Bell Rock Lighthouse 71
  Lighthouse - an old building given late, Ellis Island 79, Sydney Opera House / Bolshoi 84, Eiffel Tower 88).
  So the grant pays only in new cities of a player who skipped the National Library Service. Whole judged at about
  1.1-1.3 x median: inside the rule, no cut. Kept as the plan's signature effect. (The Library's
  own value at Industrial, u 6: 15.5 per city.)
- Eastern State: crime -60 with no gate and no penalty, against Alcatraz on the same tech (-75, but -4 happiness,
  -20 gold, Jail + police + population 7 gates). Inside the wonder band (1.15); accepted. The plan's "unhappiness
  from the prison" rightly not taken (it would only push the other effects up).
- Darjeeling: hills in the vicinity (`PrereqOrTerrain` TERRAIN_HILL), Lick: hills or peaks - gates as core wonders;
  tourism 20 a turn is inside the live 10-35 range.
- Subject neighbours on the same tech, noted only: Origin of Species beside the live Down House (Darwin's home,
  TECH_HZ_NATURAL_SELECTION); Lick beside the live Yerkes Observatory (TECH_HZ_ASTROPHOTOGRAPHY - the pedia's "until
  1897" is the year Yerkes overtook it, unnamed).

## 6. Art requests
14 rows; shapes differ (pink honeycomb facade, domed reading room, curling wave print, radial prison from above,
loop of narrow track, open green book, white summit dome). No emblems, flags or likenesses (no portrait of Darwin
asked). No change.

## Open (coordinator)
- Library of Congress duplicates the live National Library Service's free Library: kept as harmless and
  in-character; if the coordinator prefers a non-redundant effect, replace `free` with local research (the
  measured value already passes the median without it).


## Fix: Library of Congress (r14-th7, 2026-12-06; FIXLIST_R14, decision 18)

Through `_work\gen_zr.py` only. Removed `free='BUILDING_LIBRARY'` (the free Library in every city; the live National
Library Service already gives it). In its place: local research +8 -> +11. Everything else is unchanged: +10 percent
research, +4 culture, Great Scientist 2, education 15, gate, home, Type, name, pedia, art. The strategy text and the
table's effect line no longer mention the free Library. Model value 23.1 -> 26.1 = 1.23 x the era median
(5.63 x 3780 / 1000 = 21.3), inside the 1.1-1.3 range the reviewer judged. The generator reports 0 faults; `names_r14.py
--batch ZR`: 0 clashes; `validate_r14.py`: ERRORS: 0 WARNINGS: 0; `cost_r14.py check`: 0 PRICE / WEAK. The XML has no
FreeBuilding, and `art_ZR.tsv` is byte-identical to the file before the fix.