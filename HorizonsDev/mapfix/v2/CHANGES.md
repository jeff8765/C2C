# C2C_Sol.py revision 2: what changed and why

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

### The size ladder since 2026-11-17 (revision 3 with the rescaled `getGridSize`; the installed script)

The user's first new Gigantic Sol game crashed right after map creation: at 216 x 216 plots the exe writes past a
fixed-size buffer (`Civ4BeyondSword.exe+0x7a370`, every time; `content\r10\ENGINE_RC3_RUN.md` "S7 Sol sizes"); 200 x 200
started at 3.0 GB of the 4 GB address space. The user: "Let's rescale things so that gigantic is safe, maybe in between
current standard and giant." So Gigantic = 44 cells = 176 x 176 plots (midway between the old Standard 152 and Giant
200), Duel keeps 22 cells (the least that keeps every body whole), the sizes between step by 3 or 4 cells. The old rule
(Earth disc = a normal map of the same world size) now holds for Duel only; from Tiny upward the disc has about 0.6 of a
normal map's plots. An unknown world size gets Gigantic's grid. Measured with the offline emulator (`v3\proofs`, both
hosts byte-identical, all 8 sizes x 3 Earth options: every body present, 0 failed checks, start plots for the default
number of civilizations of each size):

| World size | Grid (cells / plots) | Total plots | Earth disc: Standard / Large / Small Earth | Normal map | Default civs | Disc plots per civ (Standard Earth) | Land-capable per civ |
|---|---|---|---|---|---|---|---|
| Duel | 22 / 88 x 88 | 7,744 | 1,508 / 1,788 / 1,280 | 1,536 | 2 | 754 | 588 |
| Tiny | 25 / 100 x 100 | 10,000 | 2,136 / 2,512 / 1,804 | 3,456 | 4 | 534 | 439 |
| Small | 28 / 112 x 112 | 12,544 | 2,876 / 3,380 / 2,448 | 4,704 | 6 | 479 | 405 |
| Standard | 31 / 124 x 124 | 15,376 | 3,728 / 4,352 / 3,168 | 6,144 | 8 | 466 | 396 |
| Large | 35 / 140 x 140 | 19,600 | 5,056 / 5,884 / 4,296 | 7,776 | 10 | 505 | 429 |
| Huge | 38 / 152 x 152 | 23,104 | 6,172 / 7,176 / 5,228 | 9,600 | 12 | 514 | 435 |
| Giant | 41 / 164 x 164 | 26,896 | 7,352 / 8,516 / 6,228 | 11,616 | 14 | 525 | 444 |
| Gigantic | 44 / 176 x 176 | 30,976 | 8,628 / 9,984 / 7,328 | 13,824 | 16 | 539 | 458 |

Earth is tighter per civilization than on a normal map from Tiny upward (a normal Standard map: 768 plots per civ, Sol
Standard 466); the Earth share was not changed. Body sizes scale with the grid: Standard now Sun 89, Moon 45, Mercury 21,
Venus 37, Mars 57, Jupiter 69, Saturn 49, Uranus and Neptune 37, Titan 21; Gigantic Sun 177, Moon 97, Jupiter 137.

### History: the ladder of revisions 2 and 3 until 2026-11-17 (Gigantic crashed the exe, Giant left 1 GB of address space)

Earth's disc had as many plots as a normal map of the same world size (within 2%), and the whole map was 37 to 51% of v1.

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
- Body sizes on Standard in that ladder (they scale with world size): Sun 137, Moon 69, Mercury 25, Venus 57, Mars 89, Jupiter 101, Saturn 81, Uranus 57, Neptune 57, Titan 37, Ganymede, Callisto, Umbriel and Triton 21 each, Io, Europa and Enceladus 9 each. Every disc is centred on a plot, so the shapes are symmetric.
- **Earth size option** (same three names): Large Earth takes 15% off the radius of the Sun and the Moon and gives the room to Earth (+16% plots). Small Earth gives 8% of Earth's radius to the inner system (-15% plots).
- Unchanged: the map is square, without wrap and without interstellar terrain; all civilizations start on Earth; Earth's terrain, features and bonuses come from the same shared generators as before.

## Earth

- **Land share is fixed inside the disc.** Exactly the highest 40% of the disc becomes land (54 / 47 / 40 / 33% for very low / low / medium / high sea level): since 2026-11-17 every sea level gives what the next lower one gave before (the user: "lower all the sea levels a tier to allow for more land plots on the Sol maps"; `LAND_PERCENT` 33 -> 40, upper clamp 50 -> 60 so that very low reaches 54; revision 3 until then: 47 / 40 / 33 / 26%). The ocean rim is outside the land-capable zone, so Earth stays closed by ocean at every share. Emulator, Standard Earth, land plots on Earth for very low / low / medium / high: Standard size 2,007 / 1,745 / 1,484 / 1,225; Gigantic 4,644 / 4,041 / 3,441 / 2,838 (`v3\proofs\sea_2026-11-17\`). v1 set the sea level over the whole grid, so Earth's share depended on which part of the fractal the disc happened to cover (23% on Standard).
- Usually 2 or 3 continents; on about one map in four a single continent holds nearly all the land (`CONTINENT_GRAIN = 4` in the script gives more and smaller continents). Ground sinks a little towards the ocean rim so that the rim cuts fewer continents off.
- Capitals stay at least 7 plots away from space, so nothing the DLL does around a starting plot can reach it.
- **No capital on polar ground** (2026-11-17, after the bench's S9 game put Hatti and Gran Colombia on ice with 16 civs): both start passes (best DLL found value, then the plot farthest from the capitals placed) look first only at plots that are not TERRAIN_ICE / TERRAIN_PERMAFROST and have at least 5 non-polar, non-peak land plots among their 8 neighbours; only when no such plot is open does every open plot count (always a plot, never a loop). Tundra and taiga stay allowed. Emulator, 96 runs (8 sizes x 3 Earth options x 4 sea levels, default civs): polar capitals 116 in 63 runs before, 0 after; every polar capital before came from the found-value pass while a non-polar plot with a positive value was open (the emulator's found value is a stand-in for the DLL's, so this shows the rule, not the DLL's exact numbers).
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
