# Batch CO - the Home (round 8 "Crescendo", thread of domestic life and city services)

Author `r8-co`, 2026-11-15. Generator `_work\gen_co.py` (one table; the XML and every tsv / json are written from it),
checker `_work\verify_co.py`. Last runs:

    python _work\gen_co.py      -> written: 15 buildings (NW 1, REG 10, WW 4), 73 text entries, 27 art rows, 3 re-homes, 12 great-people names, 2 hints
    python _work\verify_co.py   -> verify_co: 15 buildings (NW 1, REG 10, WW 4; 2 for space; 5 Preparedness sources [2, 2, 5, 10, 10]), 7 technologies, 0 problems
    validate_r8.py staging\CO   -> ERRORS: 0   WARNINGS: 0
    names_r8.py --batch CO      -> batch CO: 0 clash(es)

Switches in the generator: `USE_PREPAREDNESS = True` (5 sources of `PROPERTY_HZ_PREPAREDNESS`), `USE_TRADITION = True`
(`PROMOTION_HZ_TRADITION_HOME` on the capstone, emitted immediately before `MapCategoryTypes`).

## What I made

Technologies (plan rows of thread CO, unchanged): texts and `techs_CO.tsv`. Two of seven carry a whitelist effect:
Water Closets `iHealth:1` (sanitation in every city), Air Conditioning `iHappiness:1` (comfort in every city).

| name | class | technology | effect (one line) |
|---|---|---|---|
| Glazier's Shop | REG | Window Glass (Cla, cost col 40, 280) | +1 health, +1 happiness; needs Glassware |
| Valve Closets | REG | Water Closets (Ren, 59, 555) | +2 health, disease -10, water pollution +3 (the Great Stink); needs Water Pipes + Sewer System |
| Public Wash House | REG | Water Closets (555) | +1 health, +1 happiness, disease -5; needs Soap + Water Pipes |
| Saltaire | WW | Water Closets (3330) | +15 percent production, +2 health, crime -10, every Public Wash House +1 happiness (player-wide), tourism 4, Great Merchant 2; pop 8, river, Public Wash House |
| Launderette | REG | Home Appliances (Ind, 70, 870) | +2 gold, +1 happiness, +1 happiness with Washer Dryer, disease -4; power + Water Pipes |
| Frankfurt Kitchen | WW | Home Appliances (5220) | +4 culture (doubles), every Housing (Apartments) and Housing (Projects) +1 happiness (player-wide), tourism 3, Great Engineer 2; pop 8, Launderette |
| Deutscher Werkbund (`BUILDING_HZ_CAPSTONE_HOME`) | NW capstone | Home Appliances (1740) | every Glazier's Shop +1 gold +1 culture, every Valve Closets +1 gold; +3 culture, education 5, Preparedness 10, Great Artist 1, tradition HOME; needs 3 Glazier's Shops + 2 Valve Closets |
| Cooling Centre | REG | Air Conditioning (Ind, 70, 870) | +2 health, +1 happiness, Preparedness 5; power |
| Zoning Board | REG | Suburbia (Ato, 85, 1685) | +4 gold, air pollution -5, Preparedness 2; City Council |
| Adventure Playground | REG | Suburbia (1685) | +2 happiness, education 4, crime -4; Elementary School |
| Levittown | WW | Suburbia (10110) | city growth threshold -20 percent, +8 gold, every Housing (Suburbs) +1 happiness (player-wide), air pollution +5, tourism 2, Great Engineer 2; pop 10, Zoning Board |
| Telecare Centre | REG | Home Automation (Inf, 93, 2405) | +2 health, +2 happiness, Preparedness 2; power + Telephone or Computer Network |
| Mycelium Habitat | REG, space (LUNAR + MARTIAN) | Grown Architecture (Nan, 109, 4655) | +2 health, +2 happiness, maintenance -10 percent, Preparedness 10; hurry 10000 |
| Mycelium Joinery | REG, space (CISLUNAR + SOLAR_SYSTEM) | Grown Architecture (4655) | happiness = 5 percent of population (`iHappinessPercentPerPopulation`), +5 production; hurry 10000 |
| Living Root Bridges | WW | Grown Architecture (27930) | +10 culture (doubles), +2 health in every city of the area, every Living Buildings +2 culture, air pollution -20, tourism 8, Great Engineer 2; pop 12, river, jungle / bamboo / forest in the work radius |

Costs: `hz_refs.json cost_base` at the plan's `cost_col`, x1 / x2 / x6 (checked by verify_co and the validator).
Nothing obsoletes (houses keep their glass and their plumbing). No units (none of the seven technologies plainly
brings one the mod lacks). No specialist slots (the three new specialists are not for this thread).

Quotas (guide 4.1, T = 7): ordinary 9 asked, **10 made** - the tenth is there because guide 4.4 asks a thread ending
in Nanotech for at least two space buildings and I did not want to give up an Earth theme for it; WW 4; NW 1 (the
capstone). Every technology unlocks at least one ordinary building.

### Preparedness (guide 3.4, `staging\YP\preparedness_block.md`)

Five sources, all constant, no object type, inside the one `PropertyManipulators` block: Cooling Centre 5 (main
purpose: shelter in a heat wave), Zoning Board 2 (side effect: flood-plain and hazard zoning), Telecare Centre 2 (side
effect: alarms that summon help), Mycelium Habitat 10 (the late, city-scale system; space categories as YP asked:
regolith-covered walls that can be regrown after damage), capstone 10 (allowed for the Home's capstone by the YP
table; the text ties it to the Werkbund's sound, standardised housing). Two large - the YP maximum.

### Themes (guide 4.2) - what I chose and what I left

Used: G12 wash houses (Public Wash House, Launderette; the barber is live), G26 childhood (Adventure Playground),
G43 heating and cooling (Cooling Centre; the heating side is covered by the live Hypocausts and Heating and Cooling
District), G46 company towns (Saltaire), G55 town planning (Zoning Board, Levittown, and the Werkbund's Weissenhof
Estate in the capstone), G11 joiners only in its future form (Mycelium Joinery).
Left out: G44 street lighting - the live Oil Lamps / Gas Lamps / Electric Lamps / OLED Lamps chain already does it
(happiness, crime -4/-5), so a new street-lighting building would be a near duplicate; G11 historical joiners - the
live Furniture Maker, Luxury Furniture Workshop and Factory (Furniture) cover it; G26 maternity wards and children's
hospitals - hospitals belong to round 7's Remedy.

Ownership (4.6) checked: houses, plumbing, appliances, housing estates, town planning are CO's. The Cooling Centre is
a heat-wave shelter, close to CU's "shelters"; CU's batch was not staged when I wrote this - if r8-cu makes a cooling
or heat-wave building, one of us should yield (I would keep mine as the Air Conditioning technology's only ordinary
building). Playgrounds are not on any list (CI has amusement parks, CG gardens and parks).

## Re-home proposals (`rehome_CO.tsv`)

**Tool gap - for the coordinator:** `tools\rehome_check.py` does not know the round-8 technologies (exit 3,
"TECH_HZ_HOME_APPLIANCES is not a technology of the game or of the round-7 plan"). I ran it with a PROXY of equal
`cost_col` and wrote that into each row:

| type | old tech | new tech | proxy | verdict |
|---|---|---|---|---|
| BUILDING_APPLIANCE_STORE | Consumerism | Home Appliances | TECH_RADIO (70) | SAFE-EARLIER 74 -> 70; still waits for its Shopping District (74) |
| BUILDING_LIVING_BUILDINGS | Evolved Construction | Grown Architecture | TECH_DESIGNER_MICROBIOLOGY (109) | SAFE-EARLIER 114 -> 109; still needs a Megatower |
| BUILDING_SMART_HOME_DISTRICT | Nanotech Lifestyle | Home Automation | TECH_HZ_STREAMING_MEDIA (92.5) | SAFE-EARLIER 99 -> 92.5 |

Considered and NOT proposed: Heating and Cooling District (Industrial Ecology -> Air Conditioning: 24 columns earlier,
its 2,505 cost and +5/+5 yields would arrive in the Industrial era; and district heating is industrial ecology more
than air conditioning); Garden City (Howard's garden city is not suburbia); the Housing (...) buildings (auto-built,
Python-managed housing chain); Factory (Washer Dryer / Vacuum / Dishwashers) (their bonuses are tied to Electronics).
Living Buildings is the thread's only re-home that touches a building another of my wonders names (Living Root
Bridges gives it +2 culture); the bonus works whether or not the re-home is accepted.

## Quotations (all checked in the primary text or a faithful reproduction)

| tech | quotation (as shown) | source |
|---|---|---|
| Window Glass | "...nowadays, however, people regard baths as fit only for moths if they have not been so arranged that they receive the sun all day long through the widest of windows..." - Seneca | Epistulae morales 86.8, trans. Gummere (Loeb 1920), read on Wikisource (rendered page) |
| Water Closets | "That noble river, so long the pride and joy of Englishmen... has really become a Stygian pool, reeking with ineffable and intolerable horrors." - Benjamin Disraeli | Hansard HC Deb 15 July 1858 vol 151 cc1508-40 (api.parliament.uk, read verbatim). Wikipedia's "Great Stink" gives 15 June - wrong; Hansard says 15 July |
| Home Appliances | "Thank you, industrialization. Thank you, steel mill. Thank you, power station. And thank you, chemical processing industry that gave us time to read books." - Hans Rosling | TEDWomen talk "The magic washing machine", December 2010, ted.com transcript (read verbatim) |
| Air Conditioning | "Air conditioning was a most important invention for us, perhaps one of the signal inventions of history. It changed the nature of civilization by making development possible in the tropics." - Lee Kuan Yew | interview with Nathan Gardels, New Perspectives Quarterly, 2009, as quoted by S. Roggeveen, The Interpreter (Lowy Institute), 24 March 2015. **Doubt:** I read the quotation in that secondary source only (the web-search budget ran out before I could open the NPQ page); it is widely reproduced with the same wording. If the reviewer wants a primary-only quotation, the fallback is Carrier's patent 808,897 (1906): "The object of the invention is to provide an efficient practical apparatus of simple construction which will thoroughly separate all solid impurities, floating particles, and noxious material from the air" (Google Patents, read) |
| Suburbia | "Thus the ultimate effect of the suburban escape in our time is, ironically, a low-grade uniform environment from which escape is impossible." - Lewis Mumford | The City in History (1961), p. 486, as given by Wikiquote |
| Home Automation | "The most profound technologies are those that disappear. They weave themselves into the fabric of everyday life until they are indistinguishable from it." - Mark Weiser | "The Computer for the 21st Century", Scientific American 265:3, September 1991, p. 94 (opening; text at calmtech.com; date from scientificamerican.com) |
| Grown Architecture | "What of architectural beauty I now see, I know has gradually grown from within outward, out of the necessities and character of the indweller, who is the only builder..." - Henry David Thoreau | Walden (1854), "Economy", Project Gutenberg ebook 205 (read verbatim) |

## Sources of the facts (by item)

- Window Glass, Glazier's Shop: Corning Museum of Glass FAQ 144297 (cast slabs mainly in bath-houses; muff process
  from the late 3rd c.; panes from Pompeii and Herculaneum cited from Beretta and Di Pasquale, Vitrum 2004); Seneca
  Ep. 90.25 ("windows which admit the clear light through transparent tiles", Wikisource); Wikipedia "Window" (glass
  common in ordinary English homes early 17th c.), "Crown glass (window)" (Normandy and Venice; to England 17th c.),
  "Worshipful Company of Glaziers..." (guild by the 14th c., charter 1638, motto "Lucem tuam da nobis O Deus"),
  "Window tax" (1696-1851, "tax on light and air").
- Water Closets, Valve Closets: Wikipedia "Flush toilet" (Harington 1596, Kelston, Richmond Palace; Cumming 1775
  S-trap with sliding valve; Bramah 1778 flap; production well into the 19th c.; Jennings 1851, 827,280 visitors, a
  penny), "Joseph Bramah" (worked for Mr Allen; patent 1177; Cumming's design froze), "Great Stink" (July-August 1858;
  Building Act 1844 obliged new buildings to connect to a sewer; Bill passed 2 August 1858), Hansard 15 July 1858.
  Harington's and Cumming's dates: Wikipedia summaries (1560-1612; 1733-1814).
- Public Wash House: Wikipedia "Kitty Wilkinson" (1832, boiler, house and yard, a penny a week, chloride of lime;
  Frederick Street 1842; superintendent 1846), "Baths and Washhouses Act 1846" (26 August 1846; first such law;
  Frederick Street May 1842 first warm fresh-water wash-house; Goulston Square 1847).
- Saltaire: Wikipedia "Titus Salt" (1803-1876; alpaca; largest employer in Bradford; mill from 1851; opened 20
  September 1853, his 50th birthday; beershops forbidden; motives per David James), "Saltaire" (1871 census: 800
  dwellings, 4,389 people; amenities; WHS 2001; Lockwood and Mawson).
- Home Appliances: Wikipedia "Vacuum cleaner" (Booth 1901 horse-drawn; Spangler 1907; patent sold 1908),
  "Washing machine" (advertised 1904; 800,000 sold 1928; 60 percent of 25 million wired US homes by 1940),
  "Refrigerator" (Monitor-Top 1927). The "more work" argument is Ruth Schwartz Cowan's (1983); she is living, so the
  text says "historians of technology". I removed robot-vacuum and thermostat years I could not confirm.
- Launderette: Wikipedia "Self-service laundry" (Fort Worth 18 April 1934; coin machines credited to Harry Greenwald
  of New York, firm 1957; Queensway 9 May 1949; common from the 1960s; decline from 1985; about 3,000 by 2010; 85
  percent of US households own a machine). "Laundromat" is a former Westinghouse trademark - hence "Launderette".
- Frankfurt Kitchen: Wikipedia "Frankfurt kitchen" (1926; Schuette-Lihotzky; Ernst May's New Frankfurt; 1.9 x 3.4 m;
  features; Christine Frederick and Taylorism; about 10,000; criticism; MoMA and V and A); Schuette-Lihotzky
  1897-2000 (Wikipedia infobox).
- Deutscher Werkbund: Wikipedia "Deutscher Werkbund" (1907 Munich; Muthesius; twelve architects and twelve firms;
  1,870 members by 1914; motto "Vom Sofakissen zum Staedtebau"; Bauhaus), "Glass Pavilion" (Taut 1914; glass industry;
  Scheerbart's frieze "Colored glass destroys hatred"), "Weissenhof Estate" (1927; 21 buildings, 60 dwellings, 17
  architects; Mies; affordable modern housing). Dissolution date is inconsistent in Wikipedia (1934 / 1938), so the
  text says only "refounded after the Second World War".
- Air Conditioning: Wikipedia "Air conditioning" (Carrier 1902 Sackett-Wilhelms; Cramer 1906; patent 808,897 of 2
  January 1906; Gates house Minneapolis 1914; window-ledge units 1932; Galson 43,000 by 1947; Austin 1954; Sun Belt 24
  -> 30 percent by 2007), "Willis Carrier" (1876-1950; July 1902). The Rivoli Theatre (1925) of the plan note could not
  be confirmed and is not used.
- Cooling Centre: Wikipedia "1995 Chicago heat wave" (739; elderly poor; windows shut for fear of crime; five cooling
  centres not fully used; warning on the last day), "2003 European heat wave" (more than 70,000; France 14,802;
  national heat wave plan with warnings and cooling rooms in senior centres).
- Suburbia, Zoning Board, Levittown: Wikipedia "Riverside, Illinois" (1869, Olmsted and Vaux, curvilinear streets,
  square at the station), "Metro-land" (1915; estates from 1919), "Federal Housing Administration" (1934; long
  mortgages; redlining), "Levittown, New York" (17,447 by 1951; 26 steps; 30 a day by July 1948; about 8,000 dollars,
  about 400 up front; clause 25; Shelley v. Kraemer 1948; integration long after 1954), "Congress for the New
  Urbanism" (1993), "Zoning" (NYC 1916 first citywide; Euclid 1926; single-family zoning and suburbs; critics; Modesto
  1885), "1916 Zoning Resolution" (light and air), "National Flood Insurance Program" (1968; floodplain ordinances).
- Adventure Playground: Wikipedia "Adventure playground" (Sorensen 1931 proposal; Emdrup 1943 under occupation; Marjory
  Allen's 1946 book; the British name; about 1,000 in Europe); Sorensen 1893-1979, Allen 1897-1976.
- Home Automation, Telecare Centre: Wikipedia "ECHO IV" (Westinghouse; surplus boards; uses; public 1966 - the
  builder's name is left out because I could not establish that he has died), "X10 (industry standard)" (1975, Pico
  Electronics, Glenrothes; shops 1978), "Telecare" (sensors, 24-hour centres, Building Telecare in England 2005, Whole
  System Demonstrator May 2008 with 6,191 patients, results, telecare not cost-effective at 92,000 pounds per QALY).
- Grown Architecture, Living Root Bridges, Mycelium Habitat, Mycelium Joinery: Wikipedia "Living root bridge" (Ficus
  elastica; Khasi and Jaintia hills; areca trunks, scaffolds; up to 15 years; centuries; Rangthylliang near Pynursla
  over 50 m; Nongriat double-decker about 200 years; Yule 1844 astonishment), "Henry Yule" (Scottish geographer,
  1820-1889), "Baubotanik" (term 2007, Stuttgart; footbridge, tower; plane tree cube, Nagold 2012; root bridges as
  precedent), "Mycelium-based materials" (Hy-Fi at MoMA PS1 2014; moulds, myco-welding); NASA "Myco-architecture off
  planet" (30 March 2018; Ames; shell, feedstock, growth stopped by heat; regolith or water shielding; melanised fungi;
  dormant mycelium regrown to repair; fertiliser at end of life). Mycelium Habitat and Mycelium Joinery are
  extrapolations and their texts say so.

## Doubts and open points

- Lee Kuan Yew quotation: secondary source only (see table). Fallback ready.
- `iPopulationgrowthratepercentage` on Levittown: read in the DLL (`CvCity::growthThreshold`, CvCity.cpp 6105-6115:
  a negative value lowers the food needed to grow; city only). Live values -80 to +25; -20 is mid-range.
- `BuildingHappinessChanges` on Saltaire, Frankfurt Kitchen and Levittown is player-wide (CvPlayer.cpp 7593-7596
  `changeExtraBuildingHappiness`); the Frankfurt and Levittown lines name the live auto-built Housing (Apartments),
  Housing (Projects) and Housing (Suburbs), which many late cities have - in a 161-city game that is a real but bounded
  bonus (+1 per such city).
- `iMaintenanceModifier -10` on the Mycelium Habitat (live: 140 uses, Planning Office -5).
- Living Root Bridges' woodland gate (`PrereqOrFeature` JUNGLE / BAMBOO / FOREST in the work radius, plus a river):
  generous on purpose, since late Earth maps have lost much jungle.
- Validator: no error or warning; nothing to report about the tool except the re-home tool gap above.
