# Review of batch JB (round 11) - reviewer r11-rev-m1, 2026-11-28

Rulings: DECISIONS_R11 14 (JB accepted; its three `AnyonePrereqProject` chains are a bench test item). `TECH_PLAN_R11.final`
did not exist. All changes are text changes in `_work\gen_jb.py` (the `PROJECTS` table); XML regenerated.

## 1. Rebuild and re-check (last lines)

| check | before (author's notes) | after |
|---|---|---|
| `validate_r11.py staging\JB` | `ERRORS: 0  WARNINGS: 0` | `ERRORS: 0  WARNINGS: 0` |
| `names_r11.py --batch JB` | 0 clashes | 0 clashes |
| `_work\verify_jb.py` | `26 projects ... - 0 errors` | `26 projects (Clas 3 Medi 3 Rena 3 Indu 5 Atom 3 Info 4 Nano 2 Tran 3), 78 text keys, 52 art rows - 0 errors` |

Four projects still sit on live fallbacks because the plan does not hold their draft technology yet (Carte du Ciel ->
Photography, Polar Year -> Meteorology, Georgetown -> Information Theory, Sixth Council -> Minority Rights).

## 2. Tags (PRIMER 4.13 short list)

Used across the 26: Type, Description, Civilopedia, Strategy, MapCategoryTypes, TechPrereq, iMaxGlobalInstances (25) /
iMaxTeamInstances (1, the Assize), iCost, CommerceModifiers, iGlobalHappiness, iGlobalHealth, iWorldHappiness,
iWorldHealth, iTechShare, iGlobalMaintenanceModifier, iDistanceMaintenanceModifier, iNumCitiesMaintenanceModifier,
AnyonePrereqProject, MovieDefineTag, Button. All on the short list (plus the art tags every project carries). No
building prerequisite, no yields, no victory tags, no bSpaceship. World against team: the 25 world projects are each
one historical undertaking that happened once; the Assize is the one thing every realm could do for itself - right.

## 3. `AnyonePrereqProject` - the engine reading, checked myself

- Read: `CvProjectInfo::read` stores the raw string (`engine\c2c\Sources\CvInfos.cpp` 17120-17121,
  `m_aszExtraXMLforPass3`); `CvXMLLoadUtilitySet.cpp` 916 calls `readPass3()` for every project after all files are
  loaded, and `readPass3` resolves it with `GC.getInfoTypeForString` (CvInfos.cpp 17248) - so a module project may name
  a project of another module (JA's `PROJECT_HZ_JULIAN_CALENDAR`, installed) in any file order. An absent tag gives an
  empty string -> NO_PROJECT, the path every live project already takes.
- Used: `CvPlayer::canCreate` (CvPlayer.cpp 7008-7014) refuses while `CvGame::getProjectCreatedCount(prereq) == 0` -
  a GAME-wide count, so stage 1 built by ANY team opens stage 2 for all. Only inside `if (!bTestVisible)`: stage 2 is
  listed (greyed) before stage 1 exists, with the help line `TXT_KEY_PROJECTHELP_REQUIRES_ANYONE`
  (CvGameTextMgr.cpp 24399-24404). Merge path copyNonDefaults 17189 (not used here).
- **I agree with the author's reading**, with one correction to the notes: `CvCityAI::AI_projectValue` (CvCityAI.cpp
  6336-6339) adds 10 only for `getProjectsNeeded` (PrereqProjects), NOT for AnyonePrereqProject - so the AI values the
  three first stages (Julian Calendar, Yongle Encyclopedia, General Bathymetric Chart) by their own effects only. They
  carry commerce modifiers the AI counts, so they will be built, but nothing pushes the AI to build them for the
  chain. Risk stays as the author wrote: if no one builds stage 1, stage 2 never opens. Bench test item (decision 14).
- Aside, not JB's: `readPass3` bounds `PrereqProjects` indexes by `GC.getNumEventInfos()` (CvInfos.cpp 17236) - an
  old engine slip; JB uses no PrereqProjects.

## 4. Facts

Corrections of the helper report (`factfetch\fetch_044_a43eba3ae2.md`) - each checked in the text: Yongle 22,937
rolls (was 22,877; the text now says "rolls", the page's word), 2,169 scholars -> "more than two thousand", fewer than
400 volumes; Siku Quanshu ordered 1772 (not 1773), about three and a half thousand works in 36,381 volumes, nearly four
thousand copyists (3,826), nearly three thousand titles banned (2,855), FOUR of the seven sets survive; Seabed 2030's
launch year disputed (2016 / 2017) -> "in the middle of the 2010s"; Qin standard axle LENGTH; "much of Italy";
Amedee Mouchez; Bills' last weekly bill 1858; ILC conventions "nearly two hundred" (193).

The eleven memory-only facts (`factcheck_JB.md` section 3) - none kept as a claim:
1. Ban Liang "with its square hole" -> removed.
2. Assize "usually dated to 1266, in the reign of Henry III" -> "a statute of the thirteenth century whose exact date is
   uncertain" (the page files it as Stat. Temp. Incert.).
3. Alfonso X "reigned from 1252 to 1284", "al-Zarqali", "at Toledo ... Christian, Jewish and Muslim scholars", "printed
   at Venice" -> "came to the throne in 1252", "the earlier Toledan Tables", "had works of science translated and
   written in Castilian", "first printed in 1483".
4. Bills: "more boys than girls", Petty and "political arithmetic" -> removed; "his little book stands at the beginning
   of statistics and demography".
5. Siku: "recovered hundreds of lost works from the Yongle Encyclopedia" -> removed (also "a great annotated catalogue"
   and "housed in libraries built for them", not on the page); the chain's history rests on the strategy text only.
6. Polar Year: Greely's Lady Franklin Bay sentence -> removed.
7. ILC: the constitution's peace-and-social-justice phrase and "minimum age of fourteen" -> "so that the conditions of
   work would no longer be left to each country alone"; "a minimum age for work in industry".
8. Marshall: "cure rather than a mere palliative", "initiative must come from Europe" -> "proposed American help for
   the recovery of Europe"; "production rose well above its pre-war level" -> "recovered".
9. Georgetown "in New York" -> removed.
10. Rinderpest "Carried into the Horn of Africa in the late 1880s ... within a decade", "safe and cheap", "1950s and
    1960s" -> "When it reached Africa it swept across the continent"; Plowright's vaccine without dates.
11. LISA "first caught on Earth in 2015, from two black holes merging" -> "can now be caught by detectors on the
    ground, but these hear only the higher notes".
Also: Yongle "at Nanjing" and "thousands of works" -> removed / "many works"; Sixth Council's list of five countries
and the edition comparison -> "from eight countries", "recited and checked the whole Pali canon together"; Earth
Microbiome "published in 2017" (paper behind a login) -> removed; Seabed 2030's "Mars mapped in more detail than the
ocean floor" opening -> "most of the floor of Earth's ocean was still known only roughly".

**Mars Sample Return** - written so that the text no longer depends on the programme's fate: the 2026 cancellation
(one page only) is gone; the text now says the return campaign planned by NASA with ESA "would gather the tubes ...;
its estimated cost climbed from about seven to some eleven billion dollars, and its plans were argued over for years.
Whichever mission finally comes for them, the sealed tubes wait on Mars." True whether the campaign is revived,
replaced or abandoned.

Pedia lengths now 124-165 words. No quotation. ASCII; percent only spelled out.

## 5. Names

Kept: Human Cell Atlas, Earth Microbiome Project, Seabed 2030 and LISA are named research programmes / missions
(undertakings, in the pattern of the game's ITER and Hubble Space Telescope projects, PRIMER 4.3), not companies or
brands; Marshall Plan, Ottawa Treaty, Gregorian Calendar Reform are historical acts. Flag for the coordinator only if
the "living organisation" rule is meant to cover living research consortia too (Human Cell Atlas, Seabed 2030).

## 6. To re-run after `TECH_PLAN_R11.final`

`python _work\gen_jb.py` (the four fallback projects move to Astrophotography, Polar Exploration, Machine Translation,
Self-Determination if the plan holds them), `python _work\verify_jb.py` (J7: no two projects on one technology; J2
prices), `names_r11.py --batch JB`, `validate_r11.py staging\JB`.

## 7. Open

- Bench (decision 14): the three AnyonePrereqProject chains (stage 2 greyed with the help line, opens for every team
  once any team has completed stage 1); Laser Broom / LISA / Orbilander buildable in an orbital city.
