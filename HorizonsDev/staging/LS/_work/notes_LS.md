# Batch LS - the 36 star stories (round 15 "The Long Voyages")

Author `r15-ev1`, 2026-12-06. Generator `_work\gen_ls.py` (one table: texts, effects, art); own checks
`_work\verify_ls.py`; sources fetched by `_work\fetch.py` into `_work\web\` (Wikipedia plain text, revision time in
each file), searched with `_work\kw.py`. Files: `Modules\Horizons\Horizons_LS_CIV4EventTriggerInfos.xml` (36),
`..._CIV4EventInfos.xml` (108), `XML\GameText\Modules\Horizons\Horizons_LS_CIV4GameText.xml` (180 keys),
`_work\art_LS.tsv` (12 event pictures).

## The list

Types are the plan's (`plan\events_r15.tsv`). Per star `<S>`: `EVENTTRIGGER_HZ_LS_<S>_APPROACH | _LANDFALL | _VOICE`,
choices `EVENT_HZ_LS_<S>_<G>_1..3`, art `hz_ls_<s>` (one picture per star, shared by its three stories).

| group | name | gate (BuildingsRequired, iNumBuildings 1, bPickCity 1, iWeight -1, not recurring) | event city | Python |
|---|---|---|---|---|
| APPROACH | First Light of <star> | `BUILDING_HZ_DEPARTURE_<S>` | the hall's city | `PythonCanDo hzVoyagesStory` (LV's `_STORIES` table already names the 12 Types) |
| LANDFALL | Word from <star> | `BUILDING_HZ_LV_<S>_S1` (batch LK) | capital | none |
| VOICE | A Voice from <star> | `BUILDING_HZ_LV_<S>_S4` (batch LK) | capital | none |

Stars (kind): Alpha Centauri, Barnard's Star, Epsilon Eridani, Ross 128, Tau Ceti, Teegarden's Star (worldships);
Lalande 21185, Gliese 1061, Luyten's Star, Wolf 1061, Gliese 1002, TRAPPIST-1 (seedships).

Subjects, three different per star (First Light / Word from / A Voice from):

| star | First Light | Word from | A Voice from |
|---|---|---|---|
| Alpha Centauri | the one star opens into two suns (80-year orbit, 11.2 AU periastron) | no confirmed planet of A / B, 2024 candidate; Proxima 13,000 AU off, two confirmed planets | Goddard's ark of sleepers (1918) against ten lived generations |
| Barnard's Star | aiming at a moving star (10.3 arcsec a year, Barnard 1916) | four sub-Earth-mass planets (2024-25), all closer in than the temperate zone; van de Kamp's 1960s claims | Daedalus (1973-78): fly-by in 50 years at 0.12 c; ours took six times as long and stopped |
| Epsilon Eridani | young star's wind 30 x the Sun's; bow shock ahead | the giant (7.29 years), named AEgir / Ran 2015 | Project Ozma 1960 heard nothing; the colony keeps its own listening watch on 21 cm (reviewer: was "answers", too close to Luyten's) |
| Ross 128 | a quiet star; it will pass within 6.2 ly of the Sun in about 71,000 years | Ross 128 b (HARPS 2017): 1.4 Earth masses, 9.9 days, 38 percent more light, likely tidally locked | Bernal's hollow globe (1929, 16 km, 20-30 thousand people) built at last |
| Tau Ceti | ten times the Sun's debris (2004): braking early | arrival; no planet confirmed beyond doubt; the letter is only names | the Sun from Tau Ceti: a magnitude-2.6 star in Bootes |
| Teegarden's Star | so faint it was found only in 2003 (asteroid images; 1951 plates); still invisible to the eye at 1.25 ly | three planets (2019, 2024), b in the optimistic temperate zone | Chrysalis (Project Hyperion competition, July 2025) and what the town became |
| Lalande 21185 | charted 1801; false planets of 1951 and 1996 | arrival, machines build; two planets + one candidate | first child from a frozen embryo (1984, two months frozen) |
| Gliese 1061 | thought twice as far (25 ly) until RECONS 1997 | three planets (Red Dots, Aug 2019), d temperate, quiet star | the magnetic sail brake (first proposed 1988) kept as a ring |
| Luyten's Star | Procyon 1.2 ly away, magnitude -4.5 in its sky | two planets (2017), b 18.65 days at the inner edge; two candidates (2019) | the 2017 Ramfjordmoen message (33 pieces of music) answered |
| Wolf 1061 | Max Wolf's 1919 catalogue, asteroid astrograph; friend of Barnard | three planets (UNSW, Dec 2015, 10 years of HARPS data) | the carried biosphere (cells and seeds) alive again |
| Gliese 1002 | a slow, magnetically quiet star | two Earth-mass temperate planets (2022), not transiting | two temperate worlds: two capitals, one assembly by turns (reviewer: calendar dropped, LP "A Calendar of Two Suns" tells calendars) |
| TRAPPIST-1 | seven planets inside Mercury's orbit, resonance chain 8:5 5:3 3:2 | JWST 2023: b no real atmosphere, c no thick CO2; no atmosphere shown on any; 42 flares in 80 days | 40.7 years each way: they send books, not questions |

## Numbers (house rule: small against the column; compared with the live AX letters)

| group | choice 1 | choice 2 | choice 3 |
|---|---|---|---|
| First Light (hall's city) | +12,000 culture | -15,000 gold (speed-scaled): +200 research on that Departure Hall (`BuildingExtraCommerces`, the trigger's ONLY required building, so the bonus lands on it) | +1 happy for 15 turns (FREE) |
| Word from (capital) | +1 happy for 20 turns, the feast (FREE) | -15,000 gold: 2 settled great people (artist for a worldship, scientist for a seedship) | +10,000 culture |
| A Voice from (capital) | +15,000 culture | -15,000 gold: 2 settled great scientists | +3 happy, permanent (FREE) |

Live AX letters (column 122-184, same pack): culture 10,000-15,000; gold -15,000 / -20,000 for 2 great specialists;
happy turns 15-20; happy +4 / +5. LS stays inside that band. Live DV gives +300 research on its building for free;
LS's +200 costs gold.

Deliberate departures from the plan's "gives" column (no Type changed):
- "great people points" (Word from) is realised as two SETTLED great people (`FreeSpecialistCounts`, the AX form):
  the event schema has no great-people-points tag, and `iTechPercent` is forbidden (PRIMER 4.12).
- "research" is realised without `iTechPercent`: First Light as research on the hall, A Voice from as two settled
  great scientists. Not on the marker: markers are replaced at each stage and re-given on a capital move
  (PYTHON_SPEC 3 step 4), which would orphan a building-bound bonus.
- Each story has a THIRD choice that is free of gold and culture (memory note: a culture choice can be unavailable
  near the int32 culture ceiling, and a -1 trigger with no available choice re-fires every turn).

## Facts that differ from the plan's anchor column (the texts follow the fetched page)

- Alpha Centauri A-B period 79.76 years (plan 79.9): text "about every eighty years".
- Barnard's proper motion 10.3 arcsec a year (plan 10.4).
- Epsilon Eridani "about a billion years old" (plan "under a billion").
- Project Ozma: some 150 hours over FOUR months (plan "two months").
- Ross 128 closest approach in about 71,000 years at 6.23 ly (plan 79,000 years, 6 ly).
- Ross 128 b receives about 38 percent more light (plan 1.4 times): text "about two-fifths more".
- Lalande: the number 21185 came with the 1847 edition of the catalogue (page); the text says only "charted in 1801".
- Magnetic sail first proposed 1988 (plan 1991); the proposers are living and not named.
- Luyten's message: the page gives "soonest response by 2042"; arrival "around 2030" is 2017 + 12.3 years.
- GJ 1002's periods (10.3 / 21.2 days) are not on the fetched page: not used.
- Teegarden b's 4.9-day year is not on the fetched page: not used; the instrument of the 2024 planet is not named.
- Chrysalis "2,400 people, four centuries" is not on the fetched page: not used.
- Goddard's sealed envelope / 1972 printing is not on the fetched pages: not used (only "The Ultimate Migration, 1918",
  an ark whose crew sleeps for centuries - Generation ship page).
- TRAPPIST-1: JWST 2023 rules out a significant atmosphere on b and a THICK CO2 one on c (plan "b and c have no
  thick atmosphere"); the page also says no atmosphere has been shown on any planet.

Derived numbers (arithmetic on fetched figures): Barnard's star moves 10.3 x 300 = 3,090 arcsec (0.86 degree) during
the voyage, "well over the width of the full Moon" (page: a quarter degree per lifetime = half the Moon); Teegarden
at 1.25 ly has visual magnitude about 17.2 + 5 log10(0.038) = 10.1, "far too faint for the eye"; Gliese 1061 at 25
ly would add 13 ly / 0.043 c = about three centuries; letter ages "more than N years" = floor(0.9 x ly).

No person living today is named (Drake, Goddard, Bernal, Barnard, Max Wolf, van de Kamp, Lalande are dead; the
discoverers of Teegarden's Star, Tau Ceti's disc, the magsail, the Daedalus and Hyperion leaders and the embryo child
are left unnamed). No brand: METI and the festival of the Luyten message are not named.

## Sources (fetched 2026-12-06 by `_work\fetch.py`; revision time in each file)

en.wikipedia.org: Alpha_Centauri, Proxima_Centauri, Barnard's_Star, Project_Daedalus, Epsilon_Eridani,
Epsilon_Eridani_b, Project_Ozma, Ross_128, Ross_128_b, Bernal_sphere, The_World,_the_Flesh_and_the_Devil, Tau_Ceti,
Teegarden's_Star, Project_Hyperion_(interstellar), Lalande_21185, Jerome_Lalande, Gliese_1061 (GJ 1061),
Luyten's_Star, Wolf_1061, Max_Wolf, Gliese_1002 (GJ 1002), TRAPPIST-1, TRAPPIST-1b, TRAPPIST-1c, Generation_ship,
Magnetic_sail, Embryo_space_colonization, Embryo_cryopreservation, Robert_H._Goddard, Procyon, Proper_motion.

## Open / for the reviewer

- Word from fires only if the S1 marker is ever given: a ship caught up at activation (PYTHON_SPEC 4, "one marker, the
  last") skips it and the Landfall story is lost for that ship; A Voice from still fires. Acceptable (nothing breaks).
- AI players get the stories too (their halls and markers are real); `iAIValue 1` as AX.
- Plan "two authors (worldships, seedships)": all 36 written here by one author.
- No `ObsoleteTechs` (last era; no `iTechPercent`, so the Kardashev overflow guard is not needed).
