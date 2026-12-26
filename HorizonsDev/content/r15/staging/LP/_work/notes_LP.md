# Batch LP - 18 stage and programme stories (round 15 "The Long Voyages")

Author `r15-ev2`, 2026-12-06. Generator `_work\gen_lp.py` (ONE table `STORIES`), verifier `_work\verify_lp.py`,
art `_work\art_LP.tsv`, sources `_work\web\` (fetched by `_work\fetch_lp.py`, first line = revision time).
State: `validate_r15.py staging\LP` -> ERRORS 0 WARNINGS 0; `names_r15.py --batch LP` -> 0 clashes (18 names
claimed); `verify_lp.py` -> 0 problems (18 plan rows, 18 triggers, 36 choices, 55 text keys).

## The list (Types are the plan's; names claimed)

All: `iWeight -1`, not recurring (once per player), choices named `EVENT_HZ_LP_<KEY>_1..n`. "free" = no gold,
culture, tech or population (the choice that keeps the popup from re-firing, gotchas note).

| Trigger | Name | Gate (XML) | Python rule | Choices (Normal speed) |
|---|---|---|---|---|
| FOOTHOLD_W | The Second Town | Foothold/Settlement/Daughter World marker of a worldship (18), bPickCity = capital | none | culture 10,000 / free: 1 Great Scientist |
| FOOTHOLD_S | The Children of the Ship | same, seedships (18) | none | free: 1 Great Scientist / culture 10,000 |
| SETTLEMENT_W | The Charter Amended | Settlement/DW marker, worldship (12) | none | culture 12,000 / free: +3 happiness |
| SETTLEMENT_S | The First Elders | Settlement/DW marker, seedship (12) | none | culture 12,000 / free: 1 Great Doctor |
| CARRIER | The Carrier Wave | any Departure Hall (12), hall city | hzVoyagesStory | culture 8,000 / -15,000 gold: 2 Great Scientists / free: 10 turns +1 happy |
| SILENCE | The Long Silence | any hall | hzVoyagesStory | free: 15 turns happy / -15,000 gold: 2 Great Scientists |
| SHIELD | The Shield Report | Interstellar Dust Shielding + any hall | hzVoyagesStory | free: 1 Great Scientist / free: 1 Great Engineer |
| TWO_SKIES | The Two Skies | Deep-Space Parallax + any hall | hzVoyagesStory | free: 1 Great Scientist / culture 10,000 |
| WAIT | The Faster Ship | Wait Calculation + any hall | hzVoyagesStory | free: +3 happiness / -15,000 gold: 2 Great Scientists |
| RIVAL_SAIL | A Rival Sail | Generation Ships + Palace (capital) | hzVoyagesStory | free: 10 turns happy / -15,000 gold: 2 Great Engineers |
| STAR_TAKEN | The Star Is Taken | Worldship Yard (yard city) | hzVoyagesStory | culture 10,000 / free: 1 Great Scientist |
| ORPHAN | The Orphan Ship | Interstellar Laser Links + Palace | hzVoyagesStory | culture 10,000 / free: nothing ("let it go") |
| QUIET_AIR | The Quiet Air | Atmospheric Biosignatures + any marker (48) | hzVoyagesStory | free: 1 Great Scientist / culture 10,000 |
| CONVERSATION | The Slow Conversation | any marker (48) | hzVoyagesStory | culture 10,000 / free: 1 Great Artist |
| FLARE | The Flare | Red Dwarf Habitability + Foothold or later marker of the 9 red-dwarf stars (27) | none | free: 1 Great Scientist / -10,000 gold: +3 happiness |
| CALENDAR | A Calendar of Two Suns | Settlement or later marker (24) | none | culture 10,000 / free: 15 turns happy |
| LAST_SHIP | The Last Ship | any hall | hzVoyagesStory | culture 15,000 / free: 15 turns happy |
| YEAR | Year of the Daughter Worlds | 3 of the 12 Daughter World markers, player-wide (no bPickCity) | none | golden age (single choice, free) + world news |

Red dwarfs (`plan\ships_r15.tsv` star_class): all stars but Alpha Centauri, Epsilon Eridani, Tau Ceti.

## Numbers

Compared with the live worldship letters (batch AX, installed): free culture 10,000-15,000, -15,000 to -20,000 gold
(speed-scaled) for 2 great specialists, free +4-5 happiness, free 15-20 happy turns; round 8 DV: culture
12,000-25,000 and a golden age at Word of Landfall. LP is smaller ("small" in the plan): culture 8,000-12,000
(15,000 for The Last Ship, once per game per hall owner), one free great specialist, +3 happiness, 10-15 turns,
-15,000 / -10,000 gold with `bGameSpeedScale`. Culture and timers do not scale with speed (as AX). No
iTechPercent (PRIMER 4.12): "research" = free Great Scientist specialists, as AX does. One golden age, at three
Daughter Worlds (plan).

## Decisions and departures from the plan rows (for the reviewer)

1. **Stage gates include later markers.** Foothold stories accept S2-S4, Settlement S3-S4 (stage-major list, so
   `%s5_building` names the earliest stage found). A catch-up pulse gives only the LAST marker (PYTHON_SPEC 4), so a
   gate on S2 alone would skip the story for an overdue colony.
2. **Every trigger has a free choice without culture.** Where the plan's pair had none (Carrier: culture / gold;
   Last Ship: culture only) a third or second choice was added (a happiness timer). Wait: plan "keep faith
   (culture, happiness)" became +3 happiness only.
3. **"Culture in every one of your cities" (Last Ship) is not possible in event XML**: city effects go only to the
   picked city (`CvPlayer::applyEvent`, CvPlayer.cpp 22214, `isCityEffect` = the EventInfo's bPickCity). It is the
   hall city.
4. **Picked cities.** Plan "culture in the capital" (Carrier) is the hall city (the receivers are in the hall, AX
   pedia). Rival Sail and Orphan Ship are gated on `BUILDING_PALACE` so bPickCity picks the capital.
5. **Year of the Daughter Worlds** has no bPickCity: with bPickCity the engine tests one building per city
   (CvCity.cpp 18422-18430), so iNumBuildings 3 would pass with one Daughter World. Player-wide the counts sum
   (CvPlayer.cpp 21162-21176).
6. **Renamed** "The Wait Calculation" -> **"The Faster Ship"**: the names tool refused the plan name (it equals
   the planned technology Wait Calculation of LT; a leading "The" is ignored).
7. **World news** only for Year of the Daughter Worlds: the pulse already sends world news for every stage (spec 3).
8. **Event pictures**: 6 shared (BATCHES_R15 "6 event pictures (shared)"); `art_LP.tsv` names who shares each.

## Open question 1 (coordinator): A Rival Sail and "relations +1 with that civilization"

The engine can do it (`bPickPlayer` + `iAttitudeModifier` / `iOurAttitudeModifier`, CvPlayer.cpp 21813-21831,
22171-22186; Python may rewrite the picked player: `pTriggerData->m_eOtherPlayer` is re-read after PythonCanDo,
CvPlayer.cpp 21519-21531, and `eOtherPlayer` is read-write in Python, CyStructsInterface1.cpp 88). But the staged LV
rule (`HzVoyages.story(sTrigger, iPlayer)`, staging\LV HzVoyages.py ~1320) gets no trigger data, so the engine's
random met civilization would get the goodwill and be named in the text. **Staged: `RIVAL_PICK = False`** - the
free choice is a 10-turn happiness timer and the text names no rival. To switch: LV's `storyCanDo` passes `data`
to the rule and `_rRivalSail` sets `data.eOtherPlayer` to a met, living, not-at-war rival of another team that
has a ship; then set `RIVAL_PICK = True` in gen_lp.py (bPickPlayer 1, mutual attitude +1, text names the rival).
Not written to INTERFACE_CHANGES_R15.md: my brief allows writes only under staging\LP.

Observation for LV (not mine to change): `_rRivalSail` fires when ANY met civilization has a ship, the player's own
ships included in the picture - the text was written to stay true either way ("A ship of another civilization is
on its way"); a teammate's ship may count as a rival's if `_metTeam` is true for one's own team (UNVERIFIED).

## Sources (fetched 2026-12-06 by fetch_lp.py; Wikipedia revision time in each file's first line)

| Story | Fact used | Source |
|---|---|---|
| Second Town | (reviewer, review_LP.md 7) Tsiolkovsky 1928: an ark whose people no longer called the Earth home; the town is an orbital habitat | Generation ship |
| Children of the Ship | JBIS 2012 paper; robots raise the first generation; whether robots can, and the ethics, open | Embryo space colonization (rev 2026-11-02) |
| Charter Amended | Mayflower Compact signed aboard ship, anchored off Cape Cod, 1620 | Mayflower Compact (rev 2026-11-11) |
| First Elders | founder effect, first fully outlined by Ernst Mayr in 1942; loss of variation | Founder effect (rev 2026-11-27) |
| Carrier Wave | Voyager 1 launched 1977, 3.7 m dish, DSN 70 m dishes. The plan's "about 20 watts" was NOT found: not used | Voyager 1 (rev 2026-12-04), Voyager program, NASA Deep Space Network |
| Long Silence | unreadable data from 14 Nov 2023; repeating ones and zeros; 20 April 2024 code moved away from the failed FDS memory chip; heliopause 2012 | Voyager 1 |
| Shield Report | VBSDC built by students at CU Boulder; weighs nano- to picogram grains on PVDF panels | New Horizons (rev 2026-11-30) |
| Two Skies | 22-23 April 2020, Proxima and Wolf 359, over 6.4 billion km apart, parallax easily visible | Proxima Centauri (rev 2026-12-03), New Horizons |
| Faster Ship | Forward: missions over 50 years should not start, later faster ships pass them; 2006 calculation of departure dates for Barnard's Star (author not named: may be living) | Interstellar travel (rev 2026-11-30) |
| Rival Sail | Sputnik 1, 4 Oct 1957, 58 cm, radio for three weeks; NASA 29 July 1958; NDEA within a year, college funding six-fold by 1960 | Sputnik 1, Sputnik crisis |
| Star Is Taken | Scott at the pole 17 Jan 1912, 34 days after Amundsen; 18 Jan tent, note, letter to King Haakon VII to deliver | Terra Nova Expedition (rev 2026-11-30) |
| Orphan Ship | Pioneer 10 last signal 23 Jan 2003; towards Aldebaran, more than two million years | Pioneer 10 (rev 2026-11-04) |
| Quiet Air | Lovelock 1965 "A physical basis for life detection experiments"; oxygen + methane disequilibrium; no claim of any detection | Biosignature (rev 2026-11-27); K2-18b (2025 DMS claim "controversial": not used) |
| Slow Conversation | Arecibo, 16 Nov 1974, less than three minutes, about 25,000 ly | Arecibo message (rev 2026-11-27) |
| Flare | March 2016 Evryscope superflare, flux x ~68, "naked-eye brightness"; ozone of an Earth-like atmosphere down 90 percent within five years under repeated flaring | arXiv 1804.02001 abstract (fetched); Proxima Centauri (magnitude about 6.8) |
| Calendar | Pathfinder landed 4 July 1997; Pathfinder, MER, Phoenix, MSL teams on Mars time; MER members wore Mars-time watches; sol 24 h 39 m 35.244 s | Mars Pathfinder, Timekeeping on Mars (rev 2026-11-17) |
| Last Ship, Year | the live rule (twelve stars, one ship each, iMaxGlobalInstances 1); sober extrapolation | game XML (AX, DV) |

Living persons: none named (the 2012 paper's authors, the 2006 author, the Evryscope team and the Darian calendar's
author are left unnamed). Named, all dead: Bernal, Mayr, Forward, Lovelock, Scott, Amundsen.
Already told elsewhere in the pack (checked by grep of every GameText): the Mayflower compact (a round-7/8 civic or
tech text), the South Pole dates, Mayr's founder effect, the Arecibo message, the Darian calendar (a live building,
so CALENDAR uses Mars time instead). LP uses each as a one-line aside with a different detail (Scott's tent and the
King's letter; Arecibo's three minutes and the round trip) - a reviewer may prefer other anchors.
