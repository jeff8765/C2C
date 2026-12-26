# C2C_Sol.py revision 3: what changed and why

## Revision 3 (2026-11-13, Horizons round 6, batch AY)

**One change: the Horizons Earth natural wonders are placed after `fixEarthClimate`.** `MGU.placeC2CBonuses()` ends
with `NaturalWonders().placeNaturalWonders()`, and at that moment ALL of Earth's water is still tropical (bench log of a
real Sol map: COAST_TROPICAL 948, SEA_TROPICAL 801, no other Earth water; review A, AN-4). So the Maelstrom (polar /
temperate water) and the Twelve Apostles (temperate) could never appear on Sol, and the Galapagos, Great Blue Hole and
Ha Long Bay could land in polar rows and keep their tropical water there (`fixEarthClimate` skips natural-wonder
plots).

`afterGeneration` now calls `HzAtlas.deferEarthWonders()` before `MGU.placeC2CBonuses()` (that generation's natural-
wonder pass skips every Horizons Earth wonder; the 22 old wonders and the 18 space wonders are placed as before) and
`HzAtlas.placeDeferredEarth()` after `fixEarthClimate()` (the Earth wonders are placed on the final water terrains, by
the same rules - quota by world size counted in successful placements, 2-plot spacing, no resource). Both calls are in
try / except: if `Contrib\HzAtlas.py` is missing or raises, the script is revision 2 exactly. The switch clears itself
(used by the next generation plan only if set for a map of the same size within 10 minutes; cleared by the deferred
placement in every case).

Diff against revision 2 (`proofs/diff_v2_v3.txt`): the two guarded blocks in `afterGeneration` (14 lines) and the
revision number in the header comment. Nothing else.

Proof (offline, `proofs/README.txt`): the revision-2 emulator jobs (34 maps: every world size and Earth option, other
climates, sea levels, worst-case starts) run on this script give results byte-identical to revision 2's stored proof
output (`compare_v2_v3.txt`) - with HzAtlas absent (Python 3 and the game's python24.dll) and with HzAtlas importable
but the emulator's natural-wonder pass a stub (the switch is set and cleared, nothing changes). The placement itself is
tested in `HorizonsDev\staging\AY\_work\py_check` (stub section 14: on a map whose water is all tropical at generation,
revision 2 cannot place the Maelstrom or the Twelve Apostles; revision 3 places both after the climate fix, and every
water wonder stands on water of a zone it lists).

Has an effect only together with AY's patch of `Platyping\NaturalWonders.py` (either version: `earthPlan` and the
first version's `earthQuotaSkips` both honour the switch). With an unpatched `NaturalWonders.py` the switch is never
used, the deferred call places nothing, and the Earth wonders are placed during `placeC2CBonuses` as in revision 2.

# Revision 2

Drop-in replacement for `PrivateMaps/C2C_Sol.py` ("v1" below is the script installed now). No other file changes. It only acts when a new map is generated, so existing saves are not affected. Not yet run in the game: it was tested offline against a port of the DLL's map-generation code, inside the game's own Python 2.4 interpreter (see `proofs/README.txt`).

## Bugs fixed

1. **Map generation crashed.** v1 never initialised the continents fractal, so the DLL read a null array at "Setting plot types". All fractals are now initialised.
2. **Uranus and Neptune had no plots** at any size (their centres lay outside the grid), and **Saturn was cut off by the map edge**. Every body is now placed by rules that keep it whole, on the map, and at least one plot away from the edge and from any other body.
3. **Rivers and lakes in space.** The DLL's river and lake passes treat space (flat land) like any other land: 1,600 to 10,300 river edges per map in the tests, plus lakes (water plots with Earth's coast terrain). Rivers there would also have blocked Helium-3 and CO2 ice, which refuse river sides. The script now removes every river edge outside Earth right after the DLL's river pass and makes lakes itself, on Earth only, by the DLL's own rule. Earth's rivers are still drawn by the DLL.
4. **Mars had no polar ice.** The cap test compared against the centre of the map instead of the centre of Mars, so it was never true. Mars now has a cap at each pole (8 to 18% of its plots).
5. **Moons were dice.** A giant's moons were random single plots on its disc, and small maps often had none of a kind. Each moon is now its own small disc beside its planet, the same on every map.
6. **Starting positions could loop forever** (the stock helper retries endlessly when no plot has a positive found value). The script now makes one pass and falls back to the open plot farthest from the capitals already placed. At least 96 open land plots are guaranteed inside the start zone.
7. **Latitude was 0 on every plot** because the script did not define the map's latitude range. A bonus with a minimum latitude could not be placed at all, and one with a maximum latitude could be placed anywhere its terrain allowed, poles included. See "Latitude" below.

## Size and layout

Earth's disc now has as many plots as a normal map of the same world size (within 2%), and the whole map is 37 to 51% of v1.

| World size | Grid (plots) | Total plots | v1 total | Earth disc | Normal map | Earth radius / half grid |
|---|---|---|---|---|---|---|
| Duel | 88 x 88 | 7,744 | 20,736 | 1,508 | 1,536 | 0.50 |
| Tiny | 120 x 120 | 14,400 | 28,224 | 3,436 | 3,456 | 0.55 |
| Small | 136 x 136 | 18,496 | 36,864 | 4,716 | 4,704 | 0.57 |
| Standard | 152 x 152 | 23,104 | 50,176 | 6,172 | 6,144 | 0.58 |
| Large | 168 x 168 | 28,224 | 65,536 | 7,788 | 7,776 | 0.59 |
| Huge | 184 x 184 | 33,856 | 82,944 | 9,572 | 9,600 | 0.60 |
| Giant | 200 x 200 | 40,000 | 102,400 | 11,572 | 11,616 | 0.61 |
| Gigantic | 216 x 216 | 46,656 | 123,904 | 13,740 | 13,824 | 0.61 |

- The map is laid out from the outside in: the inner system is as wide as the Sun needs, cislunar space as wide as the Moon needs, and Earth gets the rest. That is why Earth's share of the grid is smaller on small maps, where the fixed gaps weigh more.
- Going outwards: Earth, ocean rim, orbit ring, cislunar space with the Moon, inner system (Sun, Mercury, Venus, Mars, all inside the asteroid belt), asteroid belt, outer system with one giant per corner, trans-Neptunian fringe, Oort cloud in the corner tips.
- Body sizes on Standard (they scale with world size): Sun 137, Moon 69, Mercury 25, Venus 57, Mars 89, Jupiter 101, Saturn 81, Uranus 57, Neptune 57, Titan 37, Ganymede, Callisto, Umbriel and Triton 21 each, Io, Europa and Enceladus 9 each. Every disc is centred on a plot, so the shapes are symmetric.
- **Earth size option** (same three names): Large Earth takes 15% off the radius of the Sun and the Moon and gives the room to Earth (+16% plots). Small Earth gives 8% of Earth's radius to the inner system (-15% plots).
- Unchanged: the map is square, without wrap and without interstellar terrain; all civilizations start on Earth; Earth's terrain, features and bonuses come from the same shared generators as before.

## Earth

- **Land share is fixed inside the disc.** Exactly the highest 33% of the disc becomes land (47 / 40 / 33 / 26% for very low / low / medium / high sea level). v1 set the sea level over the whole grid, so Earth's share depended on which part of the fractal the disc happened to cover (23% on Standard).
- Usually 2 or 3 continents; on about one map in four a single continent holds nearly all the land (`CONTINENT_GRAIN = 4` in the script gives more and smaller continents). Ground sinks a little towards the ocean rim so that the rim cuts fewer continents off.
- Capitals stay at least 7 plots away from space, so nothing the DLL does around a starting plot can reach it.
- The DLL sizes the distance it wants between capitals by all land on the map. v1 corrected that with a fixed -25%, which left it at several hundred plots, more than the map is wide. The script now scales it to what Earth alone would give (roughly 10 to 40 plots, depending on world size, sea level and number of civilizations).

## New in space

- **Orbit ring** (TERRAIN_ORBIT, about 2 plots) between the ocean rim and cislunar space, as on the hand-built maps: it is what the space-station improvements need, and it is impassable to ordinary units.
- **Titan** is big enough for a city to work two rings (three rings from Standard up) and has 2 or 3 single-plot methane seas (TERRAIN_METHANE_OCEAN on water plots, as on the hand-built maps), which the Titan shore buildings need.
- **Features**, none of which v1 placed; several buildings need them near a city:
  - asteroids: near-Earth (just outside cislunar space), the belt, a few strays in the outer system and beyond Neptune
  - a closed planetary ring around Saturn and around Uranus
  - small moons touching each giant (Jupiter 4, Saturn 3, Uranus 3, Neptune 2)
  - craters on the Moon (3 to 8)
  - sednoids in every corner, Oort cloud on the corner tips
- Counts on Standard: 344 asteroids, 144 Oort cloud, 82 ring, 12 small moons, 10 sednoids, 4 craters (the hand-built map of similar size has 326 / 248 / 74 / 25 / 11 / 14). Amounts are fixed shares with a floor; the dice only pick the plots.
- Asteroid-surface rocks and Kuiper belt objects are now counted out (22 and about 26 plots on Standard) instead of 352 and 71 by per-plot dice.
- Mars: fewer desert and dune plots (no city can stand on them, nor on the new ice): about a quarter of Mars in all.
- The two asteroid bonuses (metallic asteroids, organic volatiles) can now also sit on asteroid and Oort-cloud features, as their XML intends. Their number should stay close to v1's: it follows the count of eligible plots, 536 on Standard against 423.

## Latitude

- The script now tells the DLL the latitude range of the map, so that the top and bottom of the Earth disc are the poles. It reads the bonus XML to see which scale is installed: with the "Rescaled Latitude Limits" XML (poles at about 14, as installed here) the map edge is set to 23 to 28 depending on world size; with stock XML (poles at 90) the DLL's cap of 90 leaves the edge of Earth at about 45 to 55 degrees. That cap is not worked around.
- Earth's seas get their polar and tropical variants, and the map rows their climate zones, from the same latitude as Earth's land. The shared helper `placeC2CBonuses` uses degrees and would call all of Earth tropical with the rescaled XML.
- Not changed: the aurora natural wonder needs latitude 70 or more and still cannot appear on this map.

## Not tested, and why

- **The game itself.** Everything above ran against a port of the DLL source from the date of the installed DLL, not the DLL. Every engine call the script makes is checked against that source (name, class, argument count) and against the names inside the installed DLL.
- **Start quality.** The AI's found values are replaced by a stand-in, so the tests show that every civilization gets a valid, distinct plot on Earth, not how good the plots are.
- **Bonuses, goody huts and start normalisation** are the DLL's defaults and were not emulated.
- **Looks and speed**: feature art in space (variety 0, as on the hand-built maps), the ring around a planet, load time.
