# Batch WN - fact check (2026-11-28)

One page-fetch helper (agent ad7f81ef435a93e19, report saved by the coordinator as
`content\r11\research\factfetch\fetch_051_ad7f81ef43.md`) checked 20 claims of the first texts against English Wikipedia
(three of the given URLs were 404; it used Reefer_ship, Abhaya_Wewa, Beemster instead). Every claim it could not
confirm was REMOVED or REWORDED in `gen_wn.py` (texts regenerated); nothing unconfirmed stays in a text except the
two lines marked "memory" below.

| item | claim | verdict | what the text says now |
|---|---|---|---|
| Summer Pasture | Mesta charter, Alfonso X, 1273 | confirmed ("earliest surviving charter"; the Mesta was older) | "was already old when Alfonso X granted the earliest of its surviving charters in 1273" |
| Summer Pasture | UNESCO 2019, Austria / Greece / Italy | NOT FOUND | removed |
| Summer Pasture | seter = Norwegian summer farm | confirmed | kept |
| Summer Pasture | yayla = Anatolian summer pasture | not defined on the page | removed |
| Summer Pasture | Alpine herders make cheese on the high pastures | memory (standard, not fetched) | kept in general words |
| Cattle Ranch | Columbus brought cattle to Hispaniola 1493 | NOT FOUND | removed; "The Spanish brought cattle to the Americas" |
| Cattle Ranch | McCoy, Abilene stockyard 1867 | confirmed | kept |
| Cattle Ranch | Glidden patent 1874 | confirmed | kept |
| Cattle Ranch | winter 1886-87 | confirmed: winters 1885-86 and 1886-87, hundreds of thousands of cattle, end of the open range, reorganisation | "the hard winters of 1885-1887 ... ended the open-range era and forced ranching to reorganise" (fenced pastures / hay removed) |
| Cattle Ranch | refrigerated ships late 1870s | Le Frigorifique 1876 (Argentina), Paraguay 1877; Strathleven 1879/1880 (page conflicts) | "From 1876 refrigerated ships carried meat from Argentina, and soon from Australia" (no Strathleven year) |
| Tuntian | Zhao Chongguo 61 BC memorial | confirmed (campaign 61-60 BC, repeated memorials, twelve advantages) | kept, as "the campaign of 61-60 BC" |
| Tuntian | Cao Cao 196, Xu, oxen lent | partly: from c. 196; oxen SOLD cheaply; over half the harvest; Xu not found | reworded accordingly, Xu removed |
| Tuntian | Ming hereditary military households | only "weisuo" variant found | "under the Ming the garrisons themselves farmed" (weisuo = garrison) |
| Breakwater | Caesarea, 22-10 BC, pozzolana from Italy, wooden forms | confirmed (pozzolana from Puteoli) | kept, Puteoli named |
| Breakwater | Portus, Claudius sank the obelisk ship | confirmed in substance ("filling one of the massive obelisk ships", obelisk of the Circus of Caligula); "sunk" not explicit | "filled solid and left on the sea bed"; Claudius not named |
| Breakwater | Plymouth Breakwater 1812, Rennie, finished 1841 | 1812 foundation stone confirmed; Rennie AND Joseph Whidbey; 1841 not found | "designed by John Rennie and Joseph Whidbey, was laid in 1812"; completion removed |
| Polder | Beemster 1612, Leeghwater, World Heritage | windmills 1609-1612 and WHS (1999) confirmed; Leeghwater not found | Leeghwater removed |
| Polder | Haarlemmermeer 1849-1852 | WRONG: pumping began 1848, dry by 1 July 1852, steam | corrected |
| Polder | Lorentz committee, Afsluitdijk 1932, Flevoland | confirmed (28 May 1932; Flevoland a province since 1986) | kept |
| Polder | water boards among the oldest bodies | confirmed: "one of the oldest democratic institutions" | kept |
| Village Tank | Abhaya Wewa, Pandukabhaya, 4th century BC | confirmed (built c. 380 BC; one section says Anuradha began it) | "Tradition credits King Pandukabhaya" |
| Village Tank | Parakramabahu I built the Parakrama Samudra | nuance: he joined / enlarged older reservoirs | "joined and enlarged older reservoirs into the Parakrama Samudra" |
| Village Tank | Culavamsa: no rain water to the sea unused | confirmed (Culavamsa vol. 1 p. 326) | paraphrased, no quotation marks |
| Village Tank | FAO GIAHS 2017 | confirmed (Wikipedia list) | kept |
| Village Tank | tanks in cascades; overflow feeds the next | memory (the GIAHS designation's very name: cascaded tank-village system) | kept |
| Saltpetre Beds | nitre beds: earth, dung, ash, lime, urine, a year | confirmed with "mortar or wood ashes" (not lime), about one year, leached | corrected |
| Saltpetre Beds | English saltpetre men dug dovecotes | NOT FOUND | removed; "Every state that made gunpowder needed such works." |
| Saltpetre Beds | Regie des poudres 1775, Lavoisier a commissioner, output raised | confirmed (Turgot and Lavoisier; one of four commissioners; quantity and quality greatly improved) | "French gunpowder became plentiful and good" |
| Saltpetre Beds | Haber-Bosch 1913 | confirmed (first plant at Oppau, 1913) | kept, Oppau named |
| Hydrophone Array | SOSUS from the 1950s | confirmed (test array 1951, full array 1952) | "From the early 1950s" |
| Hydrophone Array | Watlington at Bermuda | confirmed (c. 1958, Navy engineer) | kept, named |
| Hydrophone Array | Payne and McVay, Science 1971; album 1970 | confirmed | kept |
| Hydrophone Array | blue whales tracked by SOSUS after the Cold War | NOT FOUND (only "a lone whale" tracked, species not named) | "followed a single whale across an ocean by its calls" |
| Rodwell | Rodriguez, US Army, Greenland | confirmed + Henri Bader's idea, Camp Century, early 1960s | both named |
| Rodwell | South Pole water | Rodwell-1 1995, new wells 2003, 2012 | "since 1995, starting a new well every eight years or so" |
| Rodwell | NASA studies | confirmed: NASA working with CRREL on a proof of concept for Mars | "NASA has worked with the Army's cold regions laboratory on a Rodwell for Mars" |
| Rodwell | radar found ice a few metres down | fix: SHARAD found the big buried sheets; ice 1-2 m down was seen by HiRISE (camera) | "Orbiting radar has mapped great buried ice sheets ... orbiting cameras have seen ice only a metre or two under the dust" |

For the reviewer: the two "memory" lines above are general statements, not dates or names.
