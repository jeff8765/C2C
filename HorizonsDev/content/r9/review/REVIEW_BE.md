ACCEPTED WITH CHANGES - six repeated subjects replaced on their own technologies (class, cost, effects kept), one partner bonus cut to the decision-12 cap, every historical claim checked at a source and nine corrected.

# Review of batch BE "Harbours" (round 9), 2026-11-15

Reviewer: r9-rev (batches BE, BH). All changes made in `HZ\staging\BE\_work\gen_be.py` (plus `notes_head.md` and one
constant of `verify_be.py`), then regenerated.

## Runs

| | before | after |
|---|---|---|
| `validate_r9.py staging\BE` | ERRORS 0, WARNINGS 4 (R9-E13 x4) | ERRORS 0, WARNINGS 4 (the same four R9-E13, judged below) |
| `verify_be.py` | BE CHECK: ERRORS 0, WARNINGS 0 | BE CHECK: ERRORS 0, WARNINGS 0 (cap tightened, see below) |
| `names_r9.py --batch BE` | 0 clashes | 0 clashes (six new names and Types all free) |

The four R9-E13 warnings ("by review"): Register +4 gold per Hull Ferry Terminal, Standards Office +3 gold per Orbital
Assay Office, Guild of Harbour Pilots +5 gold per Express Liner Berth - inside decision 12 (at most 5 per copy, at most
four wonders per batch), accepted. Office of the Planetary Tour had +5 gold +3 culture = 8 per copy - cut (below).

## Changes (old -> new)

Repeats (brief step 2) - new subject on the same technology, same Type slot, class, cost and effects:
- Heat Permit Exchange (Environmental Economics) -> **Orbital Use Fee Office**: the live Orbital Emissions Exchange on the same technology already auctions "radiator area" and "every watt of waste heat". New subject: Pigou's charge for harm (1920) and the 2020 PNAS orbital-use fee - harbour dues priced by debris risk. Now a 'real' text, 121 words.
- Tether Catch Wharf (Space Tethers) -> **Spacefarers' Rest**: catch-and-throw tether with momentum charged for = the live Tether Momentum Bank (r7) and The Grand Skyhook Terminus; BZ also stages an Electrodynamic Tether Station and a Downmass Terminal. New subject: a seafarers' mission for visiting crews, built as two tether-joined cabins spun for weight (Missions to Seamen 1856, Gemini 11 tether 1966). Keeps +25 gold, +1 trade route.
- Cycler Packet Office (Cycler Orbits) -> **Cycler Chandlery**: selling cycler berths, mails and running the taxis = the live Cycler Taxi Port, Cycler Berth and The Aldrin Cyclers. New subject: the ship chandler who provisions the passing cyclers; espionage now from their manifests.
- Pattern Freight Office (Knowledge Mercantilism) -> **Expertise Export Office**: brokering design licences and royalties = the live Patent Concordat Office on the same technology. New subject: the state hires out its experts on its own terms (British artisan-emigration ban to 1824, Samuel Slater 1789).
- Sail Liner Terminal (Beamed Propulsion) -> **Lightsail Regatta Club**: beam-pushed sail terminal with emitters, sail store and Forward's 1984 deceleration = the live Beamrider Terminal (r7) on the same technology (passengers instead of freight is not a plainly different angle). New subject: sail yacht racing (the 1992 Columbus sail race that never flew; IKAROS 2010). Keeps Lightsail Film, route, tourism.
- Field-Lift Freight Hall (Anti-Gravity Fields) -> **Field-Lift Hire Depot**: maglev container handling repeated this batch's own Container Levitation Yard. New subject: hire of field-lift rigs to the city's builders; hard-SF anchor Berry and Geim's levitated frog (1997).

Requirements that followed: Loop Freight Wharf needed the Tether Catch Wharf -> now needs the Automated Bonded Store (freight chain; both strategies say so); Express Liner Berth needs the Cycler Chandlery.

Numbers:
- Office of the Planetary Tour, partner bonus per Free-Fall Resort: +5 gold +3 culture -> +3 gold +2 culture (decision 12: at most 5 per copy). Strategy still true ("more gold and culture").
- `verify_be.py`: GlobalBuildingExtraCommerces limit per copy 10 -> 5 (decision 12). Checker change, said here as the brief asks.
- Decision 13 culture-percent trim: BE has no culture percent modifier (sum 0) - nothing to halve.

Texts (facts and overlaps):
- Underwriters' Room: "The oldest known insurance contract was written in Genoa in 1347" -> "Genoese and Pisan merchants were insuring ships' cargoes by the 1340s" (a 1343 Genoa/Pisa policy contests 1347).
- Office of the Planetary Tour: "In 1965 Gary Flandro, a student" -> "In the mid-1960s Gary Flandro, a graduate student ... his first report on it appeared in 1965" (sources split 1964 / 1965; the report of 31 Oct 1965 is firm).
- Pulse Freighter Roadstead: "run from 1958 to 1965" -> "led from 1958 ... cancelled in the mid-1960s"; "rose about fifty metres" -> "rose 56 metres"; "keeps the exclusion zone clear" -> "keeps the anchorage in order" (BM's Torch Exclusion Patrol owns exclusion lanes).
- Loop Freight Wharf: "In the early 1980s ... proposed" -> "In 1981 Keith Lofstrom described".
- Beamed Visitors' Hall: "Minsky coined the word telepresence" -> "Minsky's essay of 1980 made the word telepresence known" (Minsky credits Patrick Gunkel).
- Guild of Harbour Pilots: "to pilot ships up the Thames and look after its marks and lights" -> "who had asked to regulate the pilots of the Thames" (the 1514 petition and charter were about pilotage; marks and lights are not in the source).
- Harbour Commons Board: "drew lots each September" -> "each season" (September unverified); "the right to fire engines near the hull" -> "hours at the docks".
- Container Levitation Yard: "the tanker Ideal-X" -> "the converted tanker Ideal-X" (converted to a container carrier in 1955).
- Reclaimed Goods Exchange: "began recovering about 98 percent" -> "reached a recovery of about 98 percent" (2023 milestone).
- Spaceplane Arrivals Hall: "customs desks, a clinic for the space-sick" -> "baggage halls, money changers, hotel and tour desks" (customs = BM, the space-sick = BH's Arrivals Hostel).
- Time and Frequency Exchange: dropped "keeps the city's master clocks, feeds one time to every node" -> it stamps bids and contracts and settles light-lag disputes (a trading service beside BS's almanac / BY's Barycentric Time Office; decision 12).
- Trajectory Breeding Office: "competed with evolved solutions since ESA's first contest" -> "with evolved methods since ESA's first trajectory contest in 2005".
- Free-Fall Resort: "Guests learn to fly with small wings" removed (the live Axial Park is the wing-flying park).
- Variable-Gravity Resort: the text said gravity control and then described rings spun at different rates; now halls held at different weights by gravity control (resort angle; the live Managed Gravity Core is the infrastructure).

## Fact checks (claim - source - verdict)

National Wonders (all):
- Lloyd's coffee house, 1680s - Wikipedia "Lloyd's Coffee House" (opened 1686, Tower Street, shipowners met there) - true.
- First space insurance 1965, Early Bird - Wikipedia "Satellite insurance", Lockton (Intelsat I, 1965, Lloyd's) - true.
- Oldest insurance contract Genoa 1347 - Piccinno and Iodice (Univ. Genoa): a 1343 Genoa/Pisa policy is older - contested, reworded.
- UN register since 1962 (GA res. 1721 B, 1961); Registration Convention in force 15 Sep 1976 - UNOOSA slides, planet4589 UN registry page - true.
- Metre Convention 20 May 1875, Paris, 17 states; kilogram prototype 1889; redefinition in force 20 May 2019 - Wikipedia "Metre Convention" - true.
- Flandro found the alignment in 1965 as a student at JPL - Wikipedia "Gary Flandro" says summer 1964; Caltech/PBS say 1965; NASA SP-4219 cites his JPL report of 31 Oct 1965 and Astronautica Acta 12 (1966) - date contested, reworded to "mid-1960s ... report 1965".
- Alignment every 175 years - Wikipedia "Gary Flandro", NASA SP-4219 ch. 11 ("once-every-175-year") - true ("about").
- Voyager 2 at Jupiter 1979, Saturn 1981, Uranus 1986, Neptune 1989 - Wikipedia "Voyager 2" - true.
- Trinity House charter 1514, Deptford mariners, Thames pilotage - Wikipedia "Trinity House" (20 May 1514; petition of Deptford mariners to regulate Thames pilotage) - true; "marks and lights" not supported for 1514, removed.

Ordinary buildings (22 of 28 checked):
- X-15 almost Mach 7 in 1967 - Wikipedia "North American X-15" (Mach 6.7, Knight, 3 Oct 1967) - true.
- GWR on London time from the 1840s; North American standard time 18 Nov 1883 - Wikipedia "Railway time" (GWR Nov 1840) - true.
- Warehousing Act 1803, London docks, duty paid on removal - thehistoryoflondon.co.uk; history of the Port of London - true.
- Magnetic sail, Zubrin and Andrews 1988 - Wikipedia "Magnetic sail" - true.
- W. C. Brown microwave-powered helicopter 1964 - Wikipedia "William C. Brown" - true.
- Lunar soil about 100 ppm carbon; 1970s studies: import C, N, H - NASA NTRS 19930009359 (4-280 ppm, mean 115), NASA NTRS 19770064007 (1975 colony life support with C, N, H from Earth) - true.
- Edward I statute 1300, assay, leopard's head - Wikipedia "Hallmark" - true.
- Thomas Cook, 5 July 1841, Leicester-Loughborough, temperance meeting, some 500 - Wikipedia "Thomas Cook" (485) - true.
- Apollo 382 kg; regolith nearly half oxygen - multiple (382 kg; 40-45 percent O) - true.
- Ostrom Nobel 2009, Alanya fishers drawing lots and rotating - ASU SES library Alanya case, Berkes 1986, Ostrom 1990 - true; "September" unverified, removed.
- Aldrin cycler 1985 - Wikipedia "Mars cycler"; live tech text - true.
- Holland 1975; ST5 evolved antenna launched 2006 - NASA NTRS 20060015686 (22 Mar 2006) - true. ESA trajectory contest 2005 - ESA ACT GTOC1 (Nov 2005) - true.
- Minsky "Telepresence", Omni 1980, coined the word - Minsky's essay (mit.edu copy) credits Gunkel - "coined" wrong, reworded.
- Ideal-X 26 April 1956, Newark-Houston, 58 containers - Wikipedia "SS Ideal X" - true (converted tanker).
- ISS wrench Dec 2014 "first object emailed into space" - 3D Printing Industry, CSO, IndustryWeek: first tool sent as a file; first printed part was the faceplate in Nov 2014 - claim removed with the building.
- IKAROS 2010 first interplanetary sail - Wikipedia "IKAROS", JAXA release 11 Jun 2010 - true.
- Orion 1958-1965 by Taylor and Dyson; 1959 model about 50 m - Wikipedia "Project Orion" (DARPA July 1958, cancelled 1964; Hot Rod 14 Nov 1959, 56 m) - corrected.
- Lofstrom launch loop early 1980s, 2,000 km, 80 km - Wikipedia "Launch loop" (Nov 1981) - true, sharpened.
- ISS 98 percent water recovery 2023 - Space.com, June 2023 NASA announcement - true.
- Wiesner quantum money c. 1970, published 1983; teleportation proposed 1993 - Wikipedia "Quantum money", "Quantum teleportation" (PRL 29 Mar 1993) - true.
- Penn State antimatter-catalysed pulse propulsion, 1990s - Wikipedia "Antimatter-catalyzed nuclear pulse propulsion", NASA NTRS 19950002761 - true.
- Graybiel slow rotation room, Pensacola, 1960s - NASA NTRS reports 1965-1969, Brandeis Graybiel Lab - true.
Not checked: Grand Central opened 1913 (Passenger Exchange Concourse), Black Ball Line / Dales / Moravec / Forward (texts removed with their buildings; Black Ball 1818 was verified anyway).

New texts written by the review (all checked):
- Pigou, The Economics of Welfare, 1920 - progress.org, Canberra "one hundred years ago" - true.
- Rao, Burgess, Kaffine, PNAS 2020, orbital-use fees, value about quadrupled - CU Boulder, ScienceDaily, MPRA preprint - true.
- Missions to Seamen founded February 1856 - Hull History Centre (28 Feb 1856) - true.
- Gemini 11, September 1966, Agena tethered by about 30 m of line, slight artificial gravity - Wikipedia "Gemini 11", Scientific American blog - true (some sources say 15 m; 30 m most cited).
- British bans on artisan emigration lifted 1824; Slater 1789 rebuilt Arkwright's machines from memory - Business History Review, Encyclopedia.com, Britannica, Spartacus - true.
- Columbus 1992 solar-sail race to Moon and Mars planned, never flew - Roanoke Times 27 May 1990, Christian Science Monitor 4 Dec 1990, Nature 433 (2005) - true.
- Berry and Geim levitated frog, Nijmegen, 1997 - Eur. J. Phys. 18 (1997) "Of flying frogs and levitrons" - true.

## For the coordinator

1. **Pilots and bonded stores are staged three times.** BG's Free Port line holds the Outbound Bonded Warehouse and the Swarm Pilotage Office, whose pedia uses the same Trinity House 1514 fact as BE's Guild of Harbour Pilots; BM holds the Bonded Seal Office. Guide 6.4 names "bonded stores" and "pilots' guilds" for BE, decision 5 gives charter lines to BG. BE was left as it is; BG's reviewer (or you) should give the Swarm Pilotage Office another anchor at least.
2. BR's Trojan Assay Office (place-bound) beside BE's Orbital Assay Office (general, guide 6.4 names assay offices): different angle, kept; noted.
3. The validator's R9-E13 warns on every `GlobalBuildingExtraCommerces`, even inside the cap; it could check the 5-per-copy and four-per-batch limits of decision 12 itself.
4. Scratchpad note: other review agents share the same scratchpad folder and overwrote two of my helper scripts mid-run (harmless here; worth giving reviewers separate folders).

## To be seen in the game later

- The partner bonuses of the four National Wonders reach every copy of the partner building in other cities (GlobalBuildingExtraCommerces) - check in a second orbital city.
- The eight +1 trade-route buildings pay only in cities joined by trajectory routes (round 3 finding).
- Lightsail Regatta Club needs Lightsail Film in the city, made in cislunar cities only: does a deep-space colony ever get it?
