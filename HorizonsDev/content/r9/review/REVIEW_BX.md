# Review of batch BX "Wonders I" (16 World Wonders, Nanotech) - 2026-11-15

**Verdict: ACCEPTED WITH CHANGES** - one wonder replaced (near-repeat of a live wonder), one effect that did
nothing for space ships redirected, the culture-percent trim of decision 13 applied, five pedia texts corrected
after the fact check. All changes made in `staging\BX\_work\gen_bx.py` (each marked with a `review` comment) and
listed below.

Runs after the changes:
* `python staging\BX\_work\gen_bx.py` -> `BX: 16 World Wonders written`
* `python staging\BX\_work\verify_bx.py` -> `wonders 16: structures 11, institutions 5; per-citizen commerce on 2` /
  `verify_bx: ERRORS 0  WARNINGS 1` (Lunar Tourism already has one orbital wonder - a preference only)
* `python content\r9\tools_wip\validate_r9.py staging\BX` -> `ERRORS: 0  WARNINGS: 11` (5 x R9-W6 cislunar vicinity
  gate, 3 x R9-C2 megastructure cost, 2 x R9-E13 partner commerce, 1 x R9-W4)
* `python content\r9\tools_wip\names_r9.py --batch BX` -> `batch BX: 0 clash(es)`

## What I changed (old -> new)

1. **The Jubilee of the Hull-Born (Nanotech Lifestyle) -> The Fallen Astronaut Memorial (Lunar Tourism)**,
   `BUILDING_HZ_FALLEN_ASTRONAUT_MEMORIAL`. The Jubilee was an invented festival that repeats the live Monument to
   the First Billion (OW: the first generation born off Earth, "every habitat sends the children born in that year")
   and sits beside the live Festival of a Thousand Hulls. The new subject is one of the five seeds left in no batch:
   Apollo 15's memorial at Hadley (1971). Same class (WW institution), cost rule (rule_WW at cost_col 103 = 21990),
   same effects (gold 20, culture 50 + 0.5 per citizen - still one of the batch's two per-citizen wonders - +4
   happiness, Great Artist 2, tourism 20); the population gate (> 20) is dropped: it only served the festival.
   Name search: free. Link: Lunar Tourism - visitors go out to Hadley. The live Orbital Heritage Trust on the same
   technology keeps station relics (Skylab, Mir), not the dead: a different subject.
2. **Fusion Drive Proving Ground: `iMilitaryProductionModifier` 15 -> `UnitCombatProdModifiers`
   UNITCOMBAT_NUCLEAR_SPACESHIP 15.** Engine: `CvCity::getProductionModifier` (CvCity.cpp 3892-3918) adds the city's
   military modifier only for units with `bMilitaryProduction`; of the 125 units with an orbital map category only
   the space infantry (Cislunar / Deep Space / Planetary Infantry, Swarm Guardian) carry it - no space warship does.
   The combat-type modifier is applied per building (CvCity.cpp 4858) and read for the unit's combat type and
   sub-combats (CvCity.cpp 3903-3911). Strategy text now says "Nuclear Spaceships are built faster".
3. **Deep-Time Beacon: culture +10 percent -> +5 percent** (decision 13: the batch's summed culture percent 10 ->
   5; no other BX wonder had one).
4. Texts after the fact check:
   * Aragoscope: "In 1818 ... Arago showed" -> "In 1819" (Wikipedia: Arago confirmed Poisson's prediction in 1819);
     disc "up to a kilometre across" -> "up to 800 metres across" (CU Boulder: "up to a half mile").
   * Oberth's Mirror: removed "light cities at night" (Oberth 1923 proposed frost protection and warming of northern
     lands; lighting cities is Ehricke's later lunetta); "in 1929 Oberth also warned ... weapon" made explicit.
     Strategy "Light on demand for Earth's nights" -> "Sunlight on demand for Earth's fields".
   * Von Braun's Wheel: "an observatory and weather post and ... the yard where expeditions to the Moon and Mars
     would be assembled" -> "the staging point where the ships of an expedition to Mars would be assembled" (only
     the Mars staging role is in the source).
   * Habitat Prize (the author's own doubt): "the rivals had between them spent many times the purse" -> "the money
     the contestants had put into the chase came to many times the purse" (Wikipedia: investment "many times the
     value of the prize"; the 400,000-dollar figure is not in the source and is not used).
   * Habitat Compact: "before anyone went ashore" -> "at anchor off Cape Cod" (the source says signed aboard ship at
     anchor in Provincetown Harbor; it does not settle the order of landing and signing).

Not changed, judged sound: Kondratyuk Station (trade route + 15 percent route yield, near-Earth), the Tug's and the
Powersat's +5 gold per partner copy (decision 12: at most 5 - met), the three megastructure costs (Glaser's Powersat
5 GW and kilometres long, Oberth's Mirror 100-300 km, the L1 Sunshade of trillions of flyers: all three really are
megastructures, 1.5 x accepted), the near-Earth vicinity gates (R9-W6 warnings: `TERRAIN_CISLUNAR_SPACE` is the
habitat's own terrain, always in reach).

## Repeats and links (step 2-3)

* Checked against `orbital_buildings_now_r9.tsv`, live texts and the staged batches: Jubilee -> replaced (above).
  Oberth's Mirror vs the live Sunlight Bureau (TD), whose pedia also names Oberth's 1929 mirror: the Bureau is the
  office that keeps the timetable of light, the wonder is the mirror itself - plainly different angle, kept.
  Habitat Compact vs the live Lagrange Concord and Habitat League Chamber: a founding text vs a council - kept.
  Glaser's Powersat vs its own prerequisite Powersat Assembly Yard (the yard builds them; the wonder is the first
  full-size one) - kept. Conjunction Relays vs BS's tracking network / BL's testbed - distinct (author's view shared).
* Every subject follows from its technology in one sentence; no change needed beyond the Memorial's own link.

## Numbers (step 5)

Live space World Wonders of the era for comparison (`showb.py`): Noordung's Wheel (+1 research per citizen, +30
culture), the Lagrange Concord (-15 percent maintenance empire-wide, +3 happiness everywhere, +60 culture). In a
habitat of 300+ citizens those are far stronger than any BX wonder - by design of guide 5 (flat caps, two
per-citizen wonders), not an outlier inside the batch. Inside BX: flat commerce 50-100, production at most 40, one
percent modifier each; the Aragoscope (research 70 + 10 percent, 2 Scientists, GS 3) and the Habitat Compact
(-15 percent maintenance, gated at 41 citizens) are the strongest, none is a must-build; the Fusion Drive Proving
Ground is the weakest but now does what it says. No pointless wonder.

## Fact checks (claim - source - verdict)

| wonder | claim | source | verdict |
|---|---|---|---|
| Fallen Astronaut Memorial (new) | Apollo 15, Hadley, Aug 1971 (2 Aug UTC); aluminium figure 8.9 cm; plaque of 14 names, 8 US astronauts and 6 Soviet cosmonauts; to commemorate those who died advancing space exploration | en.wikipedia.org/wiki/Fallen_Astronaut | true (artist not named: authorship is disputed between the artist and the crew) |
| Rescue Accord | opened 22 Apr 1968, in force 3 Dec 1968; notify launching authority and UN Secretary-General; all possible help on landing; search beyond territory | en.wikipedia.org/wiki/Rescue_Agreement | true |
| Kondratyuk Station | Shargei 1897 Poltava; name from 1921; WWI notebooks; 1929 book, 2,000 copies paid himself, Novosibirsk, much typesetting himself; lunar orbit rendezvous used by Apollo; died 1942 | Wikipedia "Yuri Kondratyuk", "The Conquest of Interplanetary Spaces" | true |
| Mass-Driver Tug | O'Leary et al., NASA Ames summer study 1977; exhaust ~8 km/s; 1977 HB; ~100 m fragment, ~10^6 t; ~532,000 t to high Earth orbit; 1974-day mission; competitive with lunar materials | settlement.nss.org/spaceres/IV-2.html (NASA SP-428) | true |
| Pirquet Station | 1880-1966, Austrian; Die Rakete and Ley's essay book 1928-29; three stations: near-Earth weather and Earth watch, 200-minute orbit platform for interplanetary flight, elliptical shuttle between them; ships too big to lift from the ground | Wikipedia "Guido von Pirquet"; nmspacemuseum.org/?p=708; lindahall.org | true |
| Glaser's Powersat | Arthur D. Little, Cambridge MA; Science 22 Nov 1968; patent 1973; Apollo 11 retroreflector manager; died 2014; DOE/NASA reference 1978-79: 5 GW, GEO, 2.45 GHz, 1 km antenna, 10 km rectenna, two satellites a year for 30 years | Wikipedia "Peter Glaser", "Space-based solar power"; DOE/ER-0023 (NTRS 19790013367, search summary) | true |
| Great Orbital Exposition | Great Exhibition opened 1 May 1851, Crystal Palace, Hyde Park; closed October (15 Oct); about six million visits | Wikipedia "Great Exhibition" | true |
| Conjunction Relays | Mars conjunction about every 26 months (synodic period 25.6 months); about two weeks without commands | NASA 2023 announcement via search (two weeks, 11-25 Nov 2023) | true |
| Aragoscope | Arago's spot - 1818 | Wikipedia "Arago spot" (confirmed 1819) | corrected to 1819 |
| Aragoscope | Webster Cash, U. of Colorado, NIAC Phase I 2014; disc up to a kilometre | colorado.edu 2015-01-23 (up to half a mile, telescope tens to hundreds of miles behind) | disc corrected to 800 m; rest true |
| Oberth's Mirror | 1923 and 1929 books; 100-300 km; frost protection, warming north, weapon warning (1929); lighting cities | Wikipedia "Space mirror (geoengineering)" | lighting cities removed; rest true |
| Oberth's Mirror | Znamya 2, 4 Feb 1993, 20 m mirror beside Mir, ~5 km spot, full-moon brightness, across Europe | Wikipedia "Znamya (satellite)" | true |
| L1 Sunshade | Roger Angel, U. of Arizona, PNAS 2006; ~2 ft (60 cm) flyers of about a gram; trillions; L1; electromagnetic launchers; ~25 years; a few trillion dollars; "no substitute" for renewable energy | sciencedaily.com 2006-11-04 (1.8 percent from the PNAS article the author read; ScienceDaily rounds to about 2) | true |
| Von Braun's Wheel | Collier's "Man Will Conquer Space Soon!" from 22 Mar 1952; von Braun, Ley; Bonestell paintings; 76 m, three decks, 3 rpm, 1/3 g, crew 80, 1,730 km; staging for Mars | Wikipedia "Von Braun wheel", "Man Will Conquer Space Soon!" | true; observatory / weather / Moon roles not in source - removed |
| Habitat Prize | 25,000 dollars, 1919, New York hotel owner Orteig; six died before Lindbergh; 20-21 May 1927, ~33.5 h | Wikipedia "Orteig Prize" | true; spending clause reworded to the source |
| Habitat Compact | 11 Nov 1620 (O.S.), 41 men, "civil body politick", "just and equal laws ... general good of the colony"; signed aboard at anchor | Wikipedia "Mayflower Compact" | true; "before anyone went ashore" replaced |
| Deep-Time Beacon | LAGEOS 4 May 1976; 60 cm; 426 reflectors; ~5,900 km; re-entry in ~8.4 Myr; Sagan's plaque: continents 268 Myr ago, now, 8.4 Myr ahead; numbers in binary | Wikipedia "LAGEOS" | true |

Living persons named: Roger Angel, Webster Cash (for their published proposals), David Scott is not named.

## For the coordinator

* **`iMilitaryProductionModifier` does nothing for space warships** (no orbital warship has `bMilitaryProduction`;
  only the four space infantry units). Any round-9 building of another batch that promises faster ships through it
  (BM's defence buildings?) promises nothing; the validator could warn on it for orbital buildings. I fixed BX and
  BY (Medusa) only.
* KEO, the fifth free seed, is not placed: BX's Deep-Time Beacon (LAGEOS anchor, a library on a million-year orbit)
  is the same idea; placing KEO anywhere would repeat it.
* `notes_BX.md` (the author's) still lists the Jubilee; this review supersedes it, the generated `table_bx.md` is
  current.

## To see in the game later

* The Fusion Drive Proving Ground's 15 percent on a Nuclear Spaceship (e.g. Escort Frigate) in the city's build
  time; the Fallen Astronaut Memorial's per-citizen culture in a 300-citizen habitat.

## Follow-up by r9-rev-b (2026-11-15, decision 22)

* The Rescue Accord: flammability -20 moved from a per-turn `PROPERTYSOURCE_CONSTANT` (added every turn without limit -
  flammability has no decay and is not source-drain) to the static `Properties` form, same size (-20). New table key
  `sprops` and emitter branch in `_work\gen_bx.py`; disease -20 stays a per-turn source (source-drain property).
  Texts unchanged ("less disease and fire risk" stays true). Nothing else changed.
* Runs: `verify_bx: ERRORS 0 WARNINGS 1` and `validate_r9.py staging\BX` `ERRORS: 0 WARNINGS: 11` (both as before);
  `names_r9.py --batch BX` 0 clashes.

* 2026-11-15 late, decision 23: culture-percent halving undone - Deep-Time Beacon back to +10 percent culture (batch sum 5 -> 10); nothing had been given in exchange, no checker limit changed; gen / verify_bx (ERRORS 0) / validate_r9 (ERRORS: 0, WARNINGS: 11) re-run.
