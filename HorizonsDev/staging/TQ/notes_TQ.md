# Batch TQ - "the Keel" (ships and the sea), round 7 "Tapestry"

Everything is written by `_work/gen_tq.py` from one table; `_work/verify_tq.py [--rehome]` checks the batch's own rules.
The folder was empty when this attempt began (nothing from the interrupted first attempt survived).

## What is here

| name | class | technology (cost col) | effect in one line |
|---|---|---|---|
| Canoe House | building 80 | Outrigger Canoes (14) | coastal; +1 gold, +10 percent ship production, +1 sea XP, Outriggers +25 percent; needs wood, bamboo or prime timber; obsolete with Steam Power |
| Spice Emporium | building 243 | Monsoon Sailing (36) | coastal, needs a harbour/port; +2 gold, +5 / +15 percent domestic / foreign trade, 1 merchant slot, +1 happy with Spices |
| Sail Loft | building 300 | Lateen Sail (42) | coastal, needs Cloth + Harbormaster's Office; +1 production, +1 gold, +15 percent ship production; never obsolete |
| Ropewalk | building 410 | Full-Rigged Ships (51) | coastal, needs a shipyard and hemp or cotton fibres; +2 production, +10 percent ship production, flammability 3 (static property); obsolete with Polymerization (review R7: the free Rope went, the live Roper supplies it; flammability was a +3 per-turn source) |
| Fisheries Laboratory | building 655 | Oceanography (63) | coastal port; +1 food per Fish / Crab / Clam / Shrimp / Lobster the city has, +2 research, 1 scientist slot, +3 education |
| Tide Gauge Station | building 655 | Oceanography (63) | coastal port; +1 research, +10 / +5 percent trade, naval units heal +4 |
| Container Terminal | building 1130 | Containerization (76) | needs Commercial / International Port or Ocean Administration and Steel Wares; +1 trade route, +10 / +15 percent trade, +4 gold, +2 production, +3 water pollution |
| Inland Dry Port | building 1130 | Containerization (76) | any city, needs Steel Wares; +1 trade route, +10 percent trade, +5 percent production, +2 gold |
| Berenike | World Wonder 1458 | Monsoon Sailing | needs Spice Emporium, coast, area 10; +1 trade route, +25 percent foreign trade, 3 gold 3 culture, Great Merchant points, +1 gold on every Spice Emporium; obsolete with Full-Rigged Ships (the Cape route) |
| Ribeira das Naus | World Wonder 2460 | Full-Rigged Ships | needs a shipyard + Ropewalk; +25 percent ship production, +2 sea XP, Carrack Merchant and Galleon +50 percent, Great Engineer points; obsolete with Screw Propeller (as the Venetian Arsenal) |
| Oceanographic Museum of Monaco | World Wonder 3930 | Oceanography | needs Fisheries Laboratory; 8 research 4 culture, 2 scientists, Great Scientist points, +2 research on every Fisheries Laboratory, education 6, tourism 5 |
| Port of Rotterdam | World Wonder 6780 | Containerization | needs Container Terminal, area 10; +2 trade routes, +25 percent trade, 10 gold, Great Merchant points, +3 gold per Container Terminal and +2 per Inland Dry Port, +5 water pollution |
| Trinity House (capstone) | National Wonder 820 | Full-Rigged Ships | needs 3 Sail Lofts + 2 Ropewalks (scaled by map size; the Sail Loft never obsoletes); 3 gold 3 culture, +1 coastal trade route, +2 sea XP, +1 gold per Sail Loft and Ropewalk (review R7: was +2), +1 per Canoe House, +1 gold +1 culture per Lighthouse |

Technologies: direct effects on two of six - Outrigger Canoes `bGoodyTech:1`, Containerization
`iGlobalForeignTradeModifier:10` (the plain meaning of the box: foreign trade got cheap). No `DomainExtraMoves`: the
mod already hands out sea moves elsewhere and a seventh-era-wide +1 move felt too strong to add on top.

Costs: house table at the plan's `cost_col` (14, 36, 42, 51, 63, 76) x1 / x2 / x6; no second AND technology anywhere.
Envelope checked against live Harbor, Port, Commercial / International Port, Shipyard, Drydock, Naval Yard, Emporium,
Marine Biology Lab, Deep Sea Lab, Shipwright, Spice Voyage, and the wonders Great Lighthouse, Magellan's Voyage,
Zheng He's Voyage, Venetian Arsenal, Bell Rock Lighthouse, East India Company, Manila Galleon, Portsmouth Block
Mills, Challenger Expedition, Keroman, and the guilds (Carpenters, Fishmongers: +5 gold per guild building - Trinity
House pays less per building but covers four kinds).

## Decisions and deviations

* **Units: none (quota said 2).** The thread note says an outrigger or a dhow only if truly missing - both exist
  (`UNIT_OUTRIGGER`, round-2 `UNIT_HZ_DHOW`), and so do the Caravel, Carrack Merchant, Galleon and Cargo Ship
  Merchant. A container ship would duplicate the Cargo Ship Merchant (Atomic, col 78). Instead the live units are
  proposed as re-homes. If the coordinator wants a unit anyway, the best candidate is a double-hulled voyaging canoe
  (a Prehistoric transport, cargo 2-3, ocean with Seafaring like the Outrigger) - not written.
* **Challenger expedition** already exists (round 1 batch HI): proposed as a re-home to Oceanography instead of a new
  wonder; the Oceanography wonder is the Oceanographic Museum of Monaco. Thread-note ideas used: Berenike (rather than
  Muziris, whose site is disputed - Muziris appears in the Spice Emporium text), Ribeira das Naus, a container port
  (Rotterdam). Lothal's dock was not used: it is Bronze Age Harappan and fits none of the six technologies.
* Capstone = **Trinity House** (royal charter 1514): a real guild of the sea, PrereqTech Full-Rigged Ships (4th of 6).
* Tech strategy texts do not name the re-homed units (they move only if the coordinator accepts).
* **Lateen Sail quote** is Marco Polo on the ships of Hormuz ("one mast, one sail, and one rudder"). It is genuine
  but it does not say the sail was a lateen (square rig still dominated the Indian Ocean in Polo's day, per the
  sources below). I found no verifiable lateen-specific quotation within the search budget (Cadamosto's praise of the
  caravel exists only in secondary paraphrase). Swap it if a better one is found.
* **Full-Rigged Ships quote** is my literal translation of Camoes' line "Por mares nunca de antes navegados"
  (Lusiads I.1); the Portuguese line is verified, the English words are mine (Burton 1880 renders it "o'er the
  waters ne'er by seaman crost").
* **Containerization quote** is a primary-document epigraph (McLean's patent), as the guide allows. The patent is
  signed "Malcolm P. McLean"; he later spelled his name Malcom, which the pedia (and the game's existing great
  person) use.
* Validator quirk: `hz_validate.py staging/TQ` (relative path, forward slashes) reports every great-person name and
  hint as "also in batch TQ" - it compares the file with itself. With the absolute Windows path it reports 0.

## Sources (checked 2026-11-14)

Quotations
* Cook: *A Voyage to the Pacific Ocean* (1784) vol. 2, text at whalesite.org "1784 - Cook - v2 sel" ("How shall we
  account for this nation's having spread itself, in so many detached islands, so widely disjoined from each other,
  in every quarter of the Pacific Ocean!"). The often-quoted manuscript wording "spreading it self so far over this
  Vast ocean" (Beaglehole) was NOT used: only seen second-hand.
* Periplus 57, Schoff 1912: Wikisource page scan of *The Periplus of the Erythraean Sea* p. 55 (wiki.1209k.com mirror).
* Marco Polo: Yule-Cordier, Project Gutenberg ebook 10636, vol. 1, book 1, ch. XIX (lines checked in the downloaded text).
* Camoes: line 3 of canto I st. 1 checked against Burton's version (Gutenberg 77660); Portuguese original well known.
* Maury: Wikisource, *Physical Geography of the Sea* (1855) ch. 1 sec. 1 - wording "severest of droughts" verified.
* McLean: Google Patents US2853968A (filed 26 Aug 1954, granted 30 Sep 1958), first sentence of the description.

Facts (Wikipedia unless noted)
* Outrigger boat: Austronesian expansion from about 3000 BC, crab claw sail, double canoe before outrigger, Madagascar.
  Settlement dates of Hawaii / Rapa Nui / Aotearoa (roughly 1000-1300 AD) and "widest language family before the
  16th century": general knowledge, NOT re-checked this session (search budget ran out).
* Hippalus; Muziris (Pliny: "first emporium of India", 40 days from Ocelis; Muziris papyrus, Hermapollon, about 9
  million sesterces; Pattanam brick wharf with nine bollards, 6 m canoe).
* Lateen: 2nd century AD, common by the 5th, dromon, Arab adoption, Nile felucca, square rig dominant in the Indian
  Ocean until about 1500, similar performance to square rig; Nina (ship): caravela latina re-rigged at Las Palmas.
* Carrack: 14th-15th c. Portugal/Spain, Santa Maria 1492, Sao Gabriel 1497, Cape route from 1498 about six months,
  Victoria 1519-22, galleon mid-16th c.
* Matthew Fontaine Maury (Depot of Charts 1842, charts 1847-48, Brussels 1853, 1855 book, telegraphic plateau);
  Challenger expedition (21 Dec 1872 - 24 May 1876, about 68,890 nmi, 360 stations, about 4,700 species, 50-volume
  report); ICES (22 July 1902, Copenhagen, eight nations); Tide-predicting machine (Thomson, 1872, harmonic analysis
  1860s, D-Day). Johan Hjort's year-class work (1914): general knowledge, not re-checked.
* Containerization (Ideal X 26 April 1956, 58 containers Newark - Houston; corner-fitting standard 1965; ISO 668 1968);
  Container crane (PACECO for Matson, Alameda 1959; spreader, twistlocks); Port Newark-Elizabeth Marine Terminal (the
  Sea-Land terminal "the prototype for virtually every container terminal"); Keith Tantlinger (1919-2011); Dry port.
* Ropewalk (1,000 ft naval rope; Chatham 1790, 1,135 ft, longest brick building in Europe; 200 men before steam
  1836; hemp-dust fires).
* Berenice Troglodytica (Ptolemy II, 275 BC; Sidebotham 1994-2001; 7.55 kg peppercorns; teak; Indian sailcloth;
  Tamil-Brahmi graffito; abandoned after the 6th c.).
* Ribeira Palace (begun 1498 by Manuel I, beside the Ribeira das Naus; Casa da India in its tower; destroyed
  1 Nov 1755); pt.wikipedia Ribeira das Naus (largest yards of the empire, model for Goa and Cochin; rebuilt as
  Arsenal Real da Marinha; Alfeite arsenal opened 1938).
* Oceanographic Museum (Albert I, 1910, 85 m facade, 11 years, 100,000 t stone from La Turbie, twenty ship names,
  Richet / anaphylaxis 1913 Nobel, Cousteau 1957-88, about 4,000 fish species).
* Port of Rotterdam (busiest 1962-2004 by tonnage; 40 km, 105 km2; Maasvlakte 1970s; Maasvlakte 2 approved 2006;
  automation, "ghost terminal").
* Trinity House (petition 19 March 1513; charter 20 May 1514; Sea Marks Act 1566; Lowestoft 1609; Nore lightship
  1732; Lighthouses Act 1836; Tower Hill house 1796; Elder Brethren; deep-sea pilots).
* Canoe House, Sail Loft: generic descriptions (pandanus sails, coconut-fibre lashings, sailmaker's palm) - common
  knowledge, no specific claims.

Great people: dates from general knowledge; Tantlinger checked (Wikipedia). Mau Piailug died 2010, nobody is living.

## Open / unsure

* Lateen Sail quotation (see above) - weakest item of the batch.
* Fisheries Laboratory bonus yields need the seafood resource in the city's radius (BonusYieldChanges acts per bonus
  the city has) - modest by design.
* The web-search budget of the session ran out mid-way; later facts were checked by direct page fetches only.
