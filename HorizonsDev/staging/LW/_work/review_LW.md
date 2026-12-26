# Review of batch LW (5 World Wonders, 1 team project) - r15-rev-xml, 2026-12-06

## 1. Rebuild and checks

| check | before | after |
|---|---|---|
| `gen_lw.py` (own checks) | 0 failures; output reproduces byte for byte | 0 failures; GameText and `art_LW.tsv` rewritten (module XML unchanged) |
| `validate_r15.py staging\LW` | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 0 |
| `cost_r15.py check` | 6 priced, 0 PRICE / WEAK; WW 1.01-1.04 x era median | same |
| `names_r15.py --batch LW` | 0 clashes | 0 clashes |

## 2. Against the plan

All six rows present with the plan's Type, name, kind, technology. Added construction gates (an LH building in the
city: Testbed, Dust Range, Heliopause Observatory, Earthshine Observatory, Light Curve Works) - none obsoletes, each
is on the same or an earlier technology, space wonders need a building space cities can have: all can be met.
IMAP placed in space (plan left it to the author).

## 3. Facts (pages fetched by me; scratch copies)

Confirmed: 'Oumuamua found 19 Oct 2017 with Pan-STARRS on Haleakala, about 40 days after perihelion of 9 Sept;
Project Lyra started 30 Oct 2017 by i4is, Jupiter flyby + Solar Oberth, flights over 20 years; 2I found 2019 (named
"2I" only, decision 4.3); Project Hyperion December 2011, team moved to i4is, competition 2024, Chrysalis (Italian
team) first in July 2025; IMAP selected 2018, launched 24 Sept 2025 to L1 about 1.5 million km, spin-stabilised, ten
instruments, three ENA imagers, the IBEX ribbon's source, IDEX built at LASP Boulder; LIFE initiated 2017 by a
collaboration led by ETH Zurich, five spacecraft (four collectors in a plane + a combiner), mid-infrared nulling,
dozens of planets, builds on Darwin and TPF-I, a proposed concept.

**Exo-Earth Imager (decision 10, its numbers).** ESA-ESO Working Group report (arXiv astro-ph/0506163, abstract fetched;
the author's PDF text read): "In the approach of Labeyrie (1999b) a 30-min exposure using a hypertelescope comprising
150 3-m diameter mirrors in space with separations up to 150 km, would be sufficient to detect 'green' spots similar
to the Earth's Amazon basin on a planet at 10 light-years". The numbers stand. But its reference list makes 1999b
= Science 285, 1864 (1999), and 1999a = the Dana Point proceedings (Working on the Fringe, ASP 194): the pedia gave
the numbers to the Dana Point talk alone -> now "In 1999 a French astronomer proposed an Exo-Earth Imager, at a
conference on interferometry at Dana Point in California and in the journal Science: ...". The Luciola proposal's
"proposed 100km Exo-Earth Imager" is a later figure; not used. The astronomer (living) is not named.

## 4. Text rules

ASCII, no percent sign, no colon in names, strategies without digits; no living person (LIVING list checked by emit).

## 5. Engine sense and balance

World Wonders at 1.01-1.04 x the era median (Transhuman 5.50, Galactic 6.15), window 1.0-1.6; priced x6 at cost_col;
space wonders inside round 9's caps (flat commerce 190 / 290 / 310 of 240 / 360 / 360, percent <= 15 local, 3 global,
specialists <= 2); no food, population or "+N from every X"; iConquestProb 100, bNukeImmune, splash define for World
Wonders only.

**The Atlas against round 8's team projects (decision 10).** Live DV projects: Near Star Census (169) 57,640 for +5
percent research; Founders' Charter (176) 70,040 for +2 happiness in all cities; Laser Network (177) 72,840 for +10
percent culture. Priced at their own rates (10 percent culture per 72,840; 1 happiness per 35,020), the Atlas's
+8 percent culture + 1 happiness is worth 58,270 + 35,020 = 93,290 hammers against its price of 90,840 (x1.03): at
their level, not below. **Kept at +8 / +1.**

**The Atlas's Python.** The plan row says the Voyages tab reads `PROJECT_HZ_LV_ATLAS` (CyTeam.getProjectCount) and
then draws the planets. PYTHON_SPEC_R15 names no such rule, and the staged tab (LO, `HzVoyagesScreen.py`, `gen_lo.py`)
does not read it - it shows every star's facts for everyone. The Strategy promised "Once it is complete the Voyages
tab of the History screen draws those planets": **removed**; the summary and the generator's docstring say why. The
XML effect stands alone. If the coordinator wants the tab effect, LO must add it and the sentence can come back.

## 6. Art

5 icons + 5 splashes + 1 project button; each brief says shape, material, colour; no text, flags or faces; silhouettes
differ (probe and rock, ring-module ship, flat disk, four-plus-one formation, ring of mirrors, open atlas).
**Changed id: `hz_lv_exo_earth_imager` (icon and splash)** - a "blue-green planet" and an image "with pale patches of
land and cloud" invented what a real exoplanet looks like; now a pale grey planet / a pale disc with a few lighter and
darker smudges.

**Update (decision 16 a, 2026-12-06):** LO now reads the Atlas (`HzVoyagesScreen.py` `ATLAS_PROJECT`, `PLANETS`,
`_atlas`; its tests 76 + 24 pass under python24, run by me). The Strategy sentence is back, worded as what the tab
does: "Once your team has it, each star's card in the Voyages tab lists its planets as the astronomers of our own
time know them, each marked confirmed or candidate." (no digits allowed in a Strategy, hence no "2026"). Validator
0 / 0, names 0 clashes, emit 0 failures. The planet table itself: `staging\LO\_work\review_LO_planets.md`.

## Open

None.
