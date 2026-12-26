# Review of batch LS (36 star stories) - r15-rev-ev, 2026-12-06

## 1. Rebuild and checks

| check | before | after |
|---|---|---|
| `gen_ls.py` self-check | OK (36 / 108 / 180 / 12) | OK (same counts) |
| `names_r15.py --batch LS` | 0 clashes | 0 clashes |
| `validate_r15.py staging\LS` | ERRORS 0 WARNINGS 0 | ERRORS 0 WARNINGS 0 |
| `verify_ls.py` | 36 plan rows, ERRORS 0 | same |

## 2. Against the plan

36 trigger Types = `plan\events_r15.tsv` LS rows exactly; gates as the plan (hall / S1 / S4 markers of LK, all 24
staged); `hzVoyagesStory` only on the 12 APPROACH triggers, which is what `HzVoyages._STORIES` holds
(HzVoyages.py 1315-1316, keys = `HzVoyagesData.SHIPS` 75-86 = LS keys). Voyage years in the texts = SHIPS column 8.

## 3. Facts (reviewer's own fetch: `_work\rev_fetch.py` -> `_work\rev_web\`, 33 Wikipedia pages, 2026-12-06; search `rev_kw.py`)

Checked every number and name of the 36 bodies. Confirmed: Alpha Cen 79.76 y / 11.2 AU / JWST Aug 2024 point source
still a candidate / Proxima 13,000 AU, two confirmed planets; Barnard 10.3"/yr 1916, four planets 2024-25 inside the
temperate zone's inner edge, van de Kamp 1960s; Daedalus 1973-78 BIS, 50 years, 0.12 c; Eps Eri ~1 Gyr, wind 30x,
astrosphere ~8,000 au with bow shock, b 7.29 y, Ran / AEgir Dec 2015; Ozma 1960 Green Bank, ~150 h over four months,
aircraft, 21 cm; Ross 128 71,000 y / 6.23 ly, quiet, b HARPS 2017 9.9 d, 38 percent more light, likely locked;
Bernal 1929 16 km 20-30,000; Tau Ceti >10x dust (2004), no unambiguous planet, Sun mag 2.6 in Bootes, closest
solitary G star; Teegarden 2003 NEAT, 1951 plates, CARMENES 2019 + third 2024, b between Earth and Venus, c outer
edge, d beyond; Chrysalis 1st prize July 2025 (Italian); Lalande 1801, claims 1951 / 1996, b 2.99 ME 12.95 d, c
several years and heavier, d candidate between; first frozen-embryo birth 1984, two months; GJ 1061 25 ly until
RECONS 1997, Red Dots Aug 2019, three < 2 ME, d ~13 d in the HZ, no flares; Luyten / Procyon 1.2 ly mag -4.5, b 2.89
ME 18.65 d innermost edge, two candidates 2019, Ramfjordmoen Oct 2017, 33 pieces, tutorial; Wolf 1061 Max Wolf 1919
>1,000 stars, Bruce astrograph built for asteroids, Barnard his friend, UNSW Dec 2015 10 y HARPS, c 17.9 d inner
edge, d just beyond; GJ 1002 two Earth-mass HZ planets 2022, non-transiting, slow rotator low activity; magsail 1988;
TRAPPIST-1 40.66 ly, all inside Mercury's orbit, 1.5-19 d, 8:5 5:3 3:2, radii 0.78-1.13 RE, 42 flares in 80 days
(K2), JWST 2023 b no significant atmosphere, c no thick CO2, none shown on any; Goddard 1918 ark, crew asleep.
Derived numbers re-done: Teegarden at 1.25 ly mag ~10.1; GJ 1061 at 25 ly ~300 more years; letter ages floor(0.9 ly).

Changed (through `gen_ls.py`):
- Barnard LANDFALL "every one smaller than the Earth" -> "less massive" (page: sub-Earth-MASS; sizes unknown).
- Ross 128 LANDFALL "at least 1.4 times" -> "at least 1.35 times" (page minimum mass 1.35); "about two-fifths" ->
  "nearly two-fifths" (38 percent).
- Ross 128 APPROACH: "has so far kept the name Earth's astronomers gave it" (unclear; the star has no such name) ->
  "lived up to what Earth's astronomers said of it".
- Luyten LANDFALL "Two planets were confirmed there in 2017" -> "first reported in 2017 had been confirmed" (2017
  reported them as candidates).
- GJ 1002 APPROACH: dropped "calmer than most of its kind" (not on the page).
- Notes table: Barnard row said "all inside the temperate zone" (text was right) - corrected.
No person living today is named (Zoe Leyland, Teegarden, Greaves, Andrews / Zubrin, Gatewood left out). No
candidate called a planet, no discovery invented, no life found.

## 4. Text rules

Self-check of the generator (ASCII, no bare percent, no `<>&[]`, no ':' in a choice label, 65-105 words, the
placeholders as AX: news `%s1_civ_adjective`, popup `%s2_city`, `%s5_building` in First Light only) - passes.

## 5. Engine (c2cbuild16 source)

- `iWeight -1`: `CvPlayer::getEventTriggerWeight` returns -1 (CvPlayer.cpp 23363-23364) and `doEvents` calls
  `trigger()` for it every turn, outside the event-chance roll (22825-22831); `isEventTriggerPossible` refuses a
  fired non-recurring trigger (23250-23253): once per player. Only `GAMEOPTION_NO_EVENTS` stops it (22801).
- `bPickCity`: city picked by `pickTriggerCity` (21138-21147) among cities with an ACTIVE required building; the
  trigger `PythonCanDo` gets the triggered data (21519-21525), as `HzVoyages.storyCanDo` expects (1343-1354).
- Gates: First Light = the star's hall (one building, so `BuildingExtraCommerces` names exactly the hall the city
  has); Word from / A Voice from = S1 / S4 markers, which stand in the capital from the news turn until the next stage
  (LK notes "How a stage replaces"): the story fires at the next doEvents. A ship caught up at activation skips S1 -
  its Word from never fires (accepted, decision 6).
- Recalculation: `CvCity::recalculateModifiers` replays every occurred city event with NULL data (CvCity.cpp
  22454-22461) after `clearModifierTotals` emptied `m_aBuildingCommerceChange` (22277) and the free specialists
  (22194). `applyEvent` re-adds `BuildingCommerceChanges` (18840-18853), `FreeSpecialistCount` (18787-18793) and
  `iHappy` (18683-18686), and skips culture, gold and the happiness timer (adjustModifiersOnly). So the +200 research
  on the hall, the settled great people and the +3 happiness are NEITHER lost NOR doubled by a recalculation. The
  loss of round 14 T11 (k) is a value written by PYTHON (not in `m_aEventsOccured`), not an event's.
- No `iTechPercent`, `iFood`, `<Properties>`, `BuildingExtraHappies/Healths`, `AdditionalEvents`; not recurring.

## 6. Gifts in numbers (decision 6)

Per star, one choice per story; S4 marker (LK) = worldship 400 culture / 250 research, +3 / +2 percent empire, +1
happy in every city, 4 GP points; seedship 250 / 400, +2 / +3 percent.

| route through the three stories | standing per turn | one time | below S4? |
|---|---|---|---|
| research: hall +200 / 2 GA or GS / 2 GS (45,000 gold) | 200 + 12-24 research (+24 culture for GA) in two cities | - | yes: under the S4 flat research alone (250 / 400), before its percents and happiness |
| culture: 12,000 / 10,000 / 15,000 (free of gold) | - | 37,000 culture | yes: S4 gives 250-400 culture + 2-3 percent of the empire's culture every turn for the rest of the game |
| free: 15 + 20 happy turns, +3 happy in the capital | +3 happy (one city) | - | yes: S4 gives +1 in every city |

Live letters of the same Voyage: AX culture 10,000-15,000, -15,000 / -20,000 gold for 2 great specialists, +4 / +5
happy, 15-20 turns; DV (same chain) +300 research on its building as a FREE choice. Every LS choice lies inside that
band (+200 for gold is under DV's free +300; +3 happy under AX's +4 / +5). Nothing cut. Each story keeps one choice
that costs nothing (First Light 3, Word from 1, A Voice from 3).

## 7. Tone

Three different subjects per star (notes table). Changed: Epsilon Eridani "A Voice from" told the colony ANSWERING
Earth's old radio effort - the same story as Luyten's "A Voice from" (the answer to the 2017 message). Rewritten:
the people of Ran keep their own listening watch outward on 21 cm and hear nothing, as Ozma did (no life found);
labels "Publish their record of the silent sky" / "Endow two radio astronomers to share the watch, settled here for
good" / "Mark the day Project Ozma began in the calendar".

Against batch LP (same reviewer): calendars were told three times (Alpha Centauri First Light "a new calendar ...
beside ours", Gliese 1002 A Voice from "a calendar that keeps both years", LP "A Calendar of Two Suns"). Alpha
Centauri now ends with the bow children's telescope and drawings (label "Show the children's drawings in the hall,
free to all"); Gliese 1002 keeps its two capitals with "an assembly that meets in each by turns" (labels "Publish
their account of the two capitals" / "Hold a feast of the two worlds each year"). Same effects.

Open, by the plan's design (anchors fact-checked against "live text AX"): several stories reprise a fact the star's
own unit or hall Civilopedia already tells (Goddard 1918, Ozma, Ran / AEgir, Teegarden 2003, Chrysalis, Ramfjordmoen,
Max Wolf 1919). Each story adds the colony's side and new numbers; left as designed.

## 8. Art

12 briefs, one per star, each says what it looks like and "no text"; silhouettes differ (two suns / navigation deck /
bow shock / half-lit planet / dust band / eyepiece / sleep vaults / ring of light / night horizon / dome garden / two
planets / seven planets and clock). No real faces, flags or logos. Unchanged.
