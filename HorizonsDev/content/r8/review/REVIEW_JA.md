ACCEPTED (after fixes, 2026-11-15) - findings 1-3 and the optional 6 fixed and re-checked (section "Re-check" at the end)

(First verdict: ACCEPTED WITH FIXES - no BLOCKER, 3 FIX, notes.)

# Review of batch JA (fourteen projects of all ages)

Reviewer: r8-rev-world. Read: `notes_JA.md`, `_work\gen_ja.py` (the table and the writers), the staged project and
text files, `art_JA.tsv`; ENGINE_FACTS_R8_ENDGAME 4 and 8d; the live projects (`Assets\XML\GameInfo\CIV4ProjectInfo.xml`,
`Assets\Modules\Horizons\Horizons_PJ_CIV4ProjectInfo.xml`). Engine read: `CvInfoBase::read` (CvInfos.cpp 172-183,
reads Strategy), `CvProjectInfo::read` 17027-17060, `CvCityAI::AI_bestProject` / `AI_projectValue` (CvCityAI.cpp
6249-6400), `C2C_CIV4GameInfoSchema.xml` ProjectInfo.

Runs (2026-11-15): `validate_r8.py staging\JA` -> `ERRORS: 0 WARNINGS: 0` (the recursion bug is fixed);
`verify_ja.py` -> 0 errors; `names_r8.py --batch JA` -> 0 clashes; `hz_validate.py` -> 14 errors, all `<Strategy>` on a
ProjectInfo (accepted by the coordinator; the DLL reads it in `CvInfoBase::read`, the pedia shows it).

## The coordinator's four questions

* **Victory carriers: none.** No `VictoryPrereq`, `VictoryThresholds`, `VictoryMinThresholds`, `bSpaceship` or
  `PrereqProjects` anywhere (generator and XML read). The AI's project value counts thresholds only for projects that
  carry them, so nothing here disturbs the Space Race.
* **The three health treaties against Smallpox:** finding 1 (FIX), with a concrete proposal.
* **Al-Ma'mun's hedging:** right on people and places - the text keeps to al-Biruni's Sinjar account and puts the
  Palmyra survey and the names under "other accounts"; the sources do disagree (Wikipedia "Earth's circumference" even
  names al-Khwarizmi as leader and the Tadmur-Raqqa line). One sentence claims too much: finding 2.
* **History of each:** checked; one wrong number (finding 3), the rest right (finding 6).

## Findings

1. **FIX - play: make the treaties distinct.** Live projects already hold the pair "+1 health in own cities, +1 health
   in every city": Smallpox (PJ) and one core project (health 1 / world health 1 / +10 percent). JA adds three more of
   the same kind: Montreal Protocol (health 1, world health 1, +5 research), Polio (happiness 1, world health 1),
   Paris Agreement (health 1, world health 1, +5 gold). The engine has two other world effects that fit the subjects
   and that the AI values (`AI_projectValue` counts world happiness and world trade routes, weighted by its attitude
   to the other civilizations): `iWorldHappiness` (used by Longevity) and `iWorldTradeRoutes` (used by the Internet).
   validate_r8 accepts both (`_ENGINE_OK8['ProjectInfo']`). Proposal:
   * Montreal Protocol: `iWorldHealth 1` + research +5; **drop `iGlobalHealth`** (the ozone layer shields everyone
     alike - no own bonus);
   * Polio Eradication: as it is (own happiness + world health already differs from Smallpox);
   * Paris Agreement: `iWorldHealth 1` + `iWorldHappiness 1`, no own health, no gold (the later, costlier treaty; still
     far below Longevity's 25/10/10 + four effects at x116);
   * Law of the Sea: `iWorldTradeRoutes 1` ("kept the straits open to the ships of all nations") + gold +5 (down from
     10) + maintenance -5 (the Internet gives 1 route + 10/10/10 at x95).
   Then no two of the four treaties - and none of them and Smallpox - carry the same effect set. Add a checker rule
   (no two projects of the batch, and none with a live project, share an identical effect set).

2. **FIX - text, al-Ma'mun.** "How close they came depends on the length of their mile, which is no longer certain,
   but it may have been very close indeed." The source says "within 15 percent of the modern value, and possibly much
   closer", and that the method itself limited the accuracy to about 5 percent. Write: "How close they came depends on
   the length of their mile, which is no longer certain; their figure lies within about 15 percent of the true one
   and perhaps much closer."

3. **FIX - wrong number, Polio.** "By 2012 the confirmed cases had fallen to 650." 650 is the count of 2011; 2012 had
   223 (CDC, MMWR "Progress Toward Eradication of Polio - Worldwide, January 2011-March 2013", PMC4604928: "from 650
   in 2011 to 223 in 2012"). Wikipedia's "by 2012" is loose. Write "In 2011 there were 650 confirmed cases, and 223
   the year after."

4. **NOTE - engine.** Tags are all read by `CvProjectInfo::read`; the `iProductonModifier` spelling is the core's;
   bonus types live; the order differs from the schema's sequence exactly as round 2's PJ file does (MapCategoryTypes
   first, Button last), and PJ loads cleanly in the player's game, so the loader does not enforce it. Costs = 8 x base
   at the frozen cost column (checked by verify_ja; PJ reproduces with the same code). One of the instance limits on
   every project; Fish-Scale Registers as a team project is right for a survey of one's own realm.
5. **NOTE - play.** Every project carries something `AI_projectValue` counts (commerce, happiness, health); the
   maintenance modifiers come on top, invisible to the AI, as in PJ. The envelope matches live neighbours (Transit of
   Venus x54 research 10, Encyclopedia x57 research 15, Internet x95 10/10/10, Longevity x116 25/10/10): the early
   six give 5-10 percent of one or two commerces, Gaia and SKA 15 research. In the player's game all fourteen open at
   once; completion movies show only to the builder and only when the player chooses to build - no burst.
6. **NOTE - history checked** (Wikipedia unless named): Corpus Juris Civilis (527, Code 7 April 529 / 534, Digest 533,
   38 jurists, Institutes 533, "almost entirely in Latin", recovery about 1070, Pepo and Irnerius, the title first
   printed 1583 by Gothofredus) - right as written; strictly most of the Novels were issued in Greek, so "the work
   ... written almost wholly in Latin" right after the Novels sentence is loose - optional rewording "the Code, the
   Digest and the Institutes were written in Latin for an empire that spoke Greek". Al-Ma'mun (reign, Sinjar,
   method, 56-57 miles, al-Biruni accepting the figure - Wikipedia "Earth's circumference": "he accepted the value
   from the al-Ma'mun expedition") - right except finding 2. Polio (1988, 350,000 cases in 125 countries, partners,
   2021 Afghanistan and Pakistan) - right except finding 3. From my own knowledge, consistent with the notes'
   sources: Julian reform (46 BC, Sosigenes, 445 days, 1 January 45 BC, triennial error and Augustus' twelve years, a
   day in about 128 years, 1582), Montreal (Molina and Rowland 1974, Vienna Convention 1985 with twenty signatories,
   Farman / Gardiner / Shanklin 1985, 16 September 1987, 1 January 1989, universal ratification 16 September 2009,
   Kigali 2016), Paris (12 December 2015, Le Bourget, 175 parties on 22 April 2016, in force 4 November 2016,
   stocktake 2023), Gaia (19 December 2013 from Kourou, DR3 13 June 2022, ended 15 January / 27 March 2025), EHT
   (2017, eight telescopes, 1.3 mm, Haystack and Bonn, 10 April 2019, M87 6.5 billion suns / 55 million ly, Sgr A*
   12 May 2022), SKA (Rome, March 2019, seven countries; 5 December 2022; 197 dishes incl. MeerKAT's 64; 131,072
   antennas; first SKA-Low image March 2025) - right. No quotations. ASCII, no `%`, no raw `&` / `<` / `>`.
7. **NOTE - consistency.** No staged building or movie define shares a JA name (`ART_DEF_MOVIE_HZ_<NAME>` occurs once
   each). Other batches only mention these subjects in passing (XA's Calendar Priests' House cites the Astronomical
   Diaries as a source of the Babylonian calendar rule; VB's Sol Commons cites the 1982 convention) - no duplicate
   subject. The calendar split with XA (JA keeps the Julian reform) holds.
8. **NOTE for the coordinator - art build.** As the notes say: the art tool must map `hz_proj_<name>` to
   `PROJECT_HZ_<NAME>` and write the 14 `ART_DEF_MOVIE_HZ_<NAME>` movie defines, or the completion splash finds no
   define. Belongs on the install checklist.

## What the author must do

Findings 1-3 in `gen_ja.py`, the checker rule of 1, re-run gen, `verify_ja.py`, `validate_r8.py`, `names_r8.py
--batch JA`; tell me (`r8-rev-world`).

## Re-check (2026-11-15, after r8-ja's fixes)

Runs: `verify_ja.py` 0 errors (new rule R14: no effect set shared with another JA project or a live one);
`validate_r8.py` 0 / 0; `names_r8.py --batch JA` 0 clashes; `hz_validate.py` 16 errors, all its "used by two live
projects" rule (14 Strategy, iWorldTradeRoutes, iWorldHappiness - each used once live, read by the DLL, accepted by
validate_r8). Effect sets read from the staged file:
1. Montreal = world health 1 + research 5; Polio = happiness 1 + world health 1; Paris = world health 1 + world
   happiness 1; Law of the Sea = world trade route 1 + gold 5 + maintenance -5 - fixed. R14 also found two twins I had
   missed: Al-Ma'mun (now research 10 + gold 5, was = Transit of Venus) and SKA (now research 15 + culture 5, was =
   Gaia) - both changes small and inside the envelope; accepted.
2. Al-Ma'mun: "their figure lies within about 15 percent of the true one and perhaps much closer" - fixed.
3. Polio: "In 2011 there were 650 confirmed cases, and 223 the year after" - fixed.
6. Corpus Juris Civilis: the Novels "most of them issued in Greek"; Code, Digest and Institutes in Latin - done.
