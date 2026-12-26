# Review of batch LP (18 stage and programme stories) - r15-rev-ev, 2026-12-06

## 1. Rebuild and checks

| check | before | after |
|---|---|---|
| `gen_lp.py` self-check | OK (18 / 36 / 55 / 6) | OK (same counts) |
| `names_r15.py --batch LP` | 0 clashes | 0 clashes |
| `validate_r15.py staging\LP` | ERRORS 0 WARNINGS 0 | ERRORS 0 WARNINGS 0 |
| `verify_lp.py` | 0 problems | 0 problems |

## 2. Against the plan

18 trigger Types = the plan's LP rows. "The Wait Calculation" renamed "The Faster Ship" (decision 8). Techs of the
gates all at live column 173-184 (`cost_r15.py`: Generation Ships 178, Laser Links 177, Dust Shielding 173,
Biosignatures 182, Parallax / Wait / Red Dwarf 184). The 11 triggers with `PythonCanDo hzVoyagesStory` are exactly
the 11 LP keys of `HzVoyages._STORIES` (HzVoyages.py 1302-1314); the 7 without a rule are gated by markers or by
three Daughter World markers (YEAR). Departures 1-8 of notes_LP checked and sound (later markers in stage gates
for a caught-up ship; YEAR player-wide because bPickCity tests one building per city).

## 3. Facts (reviewer's own fetch: `LS\_work\rev_fetch.py` -> `LP\_work\rev_web\`, 22 pages + arXiv 1804.02001)

Confirmed: Voyager 1 launched 1977, 3.7 m dish, unreadable data from 14 Nov 2023 (repeating ones and zeros), FDS
memory fixed April 2024, heliopause 2012; DSN 70 m dishes; VBSDC built by students at CU Boulder, masses of nano-
to picogram grains on PVDF panels; New Horizons parallax 22-23 April 2020 easily visible; Forward's fifty-year rule
and its reason (Interstellar travel); Sputnik 1 4 Oct 1957, 58 cm, radio three weeks; NASA and the NDEA within a
year, college funding almost six-fold by 1960; Scott at the pole 17 Jan 1912, 34 days after Amundsen, on 18 Jan the
tent, note and letter to King Haakon VII to deliver; Pioneer 10 last signal 23 Jan 2003, Aldebaran in more than two
million years; Lovelock 1965, oxygen / methane disequilibrium; Arecibo 16 Nov 1974, under three minutes, M13 about
25,000 ly; Proxima superflare March 2016 (Evryscope abstract): flux x ~68, naked-eye brightness, ozone of an
Earth-like atmosphere down 90 percent within five years under repeated flaring; Pathfinder landed 4 July 1997, teams
on Mars time since, sol 24 h 39 m 35 s, MER team members wore Mars-time watches; Mayflower Compact signed aboard at
anchor off Cape Cod 1620; founder effect, Mayr 1942; JBIS 2012 embryo-colonisation paper, robots raising the first
generation and its ethics open; Tsiolkovsky 1928 ark (Generation ship). No living person named.

The Proxima flare wording (decision 8): the staged text was correct against the abstract ("about the limit of what
the naked eye can see", not "visible for minutes"); it is now shortened (see 7) and keeps only the ozone result.

## 4. Text rules

Self-check of the generator (ASCII, no bare percent, no `<>&`, no ':' in a label, 60-110 words, `%s1` only in world
news, no city placeholder on the player-wide YEAR) - passes.

## 5. Engine (c2cbuild16 source)

As LS (review_LS.md section 5): `iWeight -1` fires through `doEvents` every turn once possible (CvPlayer.cpp
22825-22831, 23363), once per player (23250); trigger `PythonCanDo` gets the triggered data (21519-21525).
- Palace gate + bPickCity (RIVAL_SAIL, ORPHAN): the capital is the picked city. Hall gates: the hall's city. Yard
  gate: the yard's city. Marker gates: the capital.
- YEAR: no bPickCity, so `getBuildingCount` sums over the player (21162-21176): three S4 markers needed;
  `bGoldenAge` -> `changeGoldenAgeTurns(getGoldenAgeLength())` (22013-22016). One free choice.
- Recalculation: settled great people and `iHappy` are replayed, culture / gold / timers are not (CvCity.cpp
  18683-18698, 18787-18797, 22454-22461): nothing lost, nothing doubled. No iTechPercent, iFood, Properties,
  BuildingExtraHappies, AdditionalEvents. `RIVAL_PICK = False` stays (decision 8); its attitude path is unused.
- `_rRivalSail` / `_metTeam` (HzVoyages.py 1234-1245) exclude the player's own team, so a teammate's ship never
  counts as a rival's (notes_LP "observation" settled).
- Every trigger has a choice with no gold and no culture (ORPHAN's "Let it go" has no effect at all - valid).

## 6. Numbers

Culture 8,000-15,000; one free settled great person; +3 happiness; 10-15 happy turns; -15,000 gold (speed-scaled)
for two great people; -10,000 gold for +3 happiness; one golden age at three Daughter Worlds. All inside the live
Voyage letters (AX: 10,000-15,000 culture, -15,000 / -20,000 gold for 2 specialists, +4 / +5 happy, -10,000 gold
for +5 happy; DV: a golden age at Word of Landfall). Nothing cut.

## 7. What I changed (through `gen_lp.py`) and why

Truth (no discovery invented; batch LK says the colonists live in habitats "built from the system's own material"):
- FOOTHOLD_W "The Second Town" put the town on planetary ground beside a landing field (and the picture under a pale
  sky) - it fires for any worldship, Barnard's Star included, whose planets are all too hot. Now the hull becomes the
  shell of a new habitat; the Bernal aside (already the subject of LS Ross 128 "A Voice from") replaced by
  Tsiolkovsky's 1928 ark whose people forgot the Earth, with the colonists naming their town after the city they
  left. Art `hz_lp_second_town`: a half-built wheel habitat beside a stripped worldship in black space.
- FLARE: "sheltered underground ... instruments on the surface" -> "behind rock ... instruments outside"; art
  `hz_lp_daughter_worlds` "cool blue sky" (an atmosphere) -> "black, star-filled airless sky".
- CALENDAR: "the days of its own star and world" -> "counted by the light of its own star".
Same fact told twice in one round (the story's own gate technology or round-15 building already tells it):
- TWO_SKIES: New Horizons 2020 is the core of LT Deep-Space Parallax and LH's parallax station Civilopedia; the
  story now tells the picture itself (half-year baseline at home against the voyage's, new constellations).
- QUIET_AIR: Lovelock 1965 / disequilibrium is LT Atmospheric Biosignatures' Civilopedia; the story keeps the test
  (oxygen and methane) without the retelling, and ends "the list of worlds searched in vain has grown by one".
- WAIT: the 2006 JBIS wait calculation is LT Wait Calculation's and LH Wait Calculation Bureau's Civilopedia; kept
  Forward's fifty-year rule (told nowhere else), dropped the 2006 sentence.
- FLARE: "brightening about 68 times ... naked eye" is in LT and LH Red Dwarf texts; kept only the ozone result.
- FOOTHOLD_S ended "they ask who their parents were" = LS Lalande "A Voice from" (ancestors); now they ask to hear
  more from the people whose recorded voices taught them to speak.
Kept as one-line asides with a detail of their own (told elsewhere in the pack, different round): Mayflower Compact
(DV Founders' Charter - The Charter Amended reads as its sequel), Mayr 1942 (ZN), Arecibo 1974 (DK, SETI building),
Sputnik and NASA (VP civic), Amundsen 14 Dec 1911 (SG, SR; the tent and letter are new).

## 8. Art

Six shared pictures, each brief says shape, material and setting, "no text", no real faces or flags; the two
changed above. Silhouettes differ (habitat and stripped ship / robot and children / dish at night / crater plate /
departing spindle / half-buried shelters under a red sun).
