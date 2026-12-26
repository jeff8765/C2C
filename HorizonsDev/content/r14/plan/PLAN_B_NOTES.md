# Plan B notes - wonders, civics, infill picks (r14-plan-b, 2026-12-05)

Tables (tab-separated, UTF-8), all placed on LIVE techs only, every tech checked live / not `bGlobal` / column >= 40:
- `plan\wonders_r14.tsv` - 54 World Wonders (48 main + 6 reserves, one per batch). W1 Cla+Med 8, W2 Ren 7, W3 Ind 8,
  W4 Atomic 11, W5 Information 11, W6 Nanotech-Transhuman 9 (Nanotech 6, Transhuman 2, reserve 1). Earliest column 40.
  Europe-first rows 10 of 54 (limit 18). After 1990: real missions / observatories, and from column 139 real proposals and
  studies named as such ("(proposal)", "(concept)", "(study)", "(plan)").
- `plan\civics_r14.tsv` - 54 civics: V1 = 13 ladder rungs (Family 4, Urbanism 4, Doctrine 4, Language 1), V2 = 24 sidegrades
  below column 120, V3 = 17 sidegrades from 120. 33 in columns 100-137, 9 in 138-151, 12 elsewhere (droughts 34-64, 71-97,
  84-105). None in Government / Rule / Power / Society / Economy; no new category. prev / next rung filled by the checker
  (live + new). Ladder rungs never share a column with another rung.
- `plan\infill_r14.tsv` - 130 ordinary buildings on 111 thin pack techs: F1 16, F2 15, F3 15, F4 Atomic 40, F5 Information
  28, F6 Nanotech/Transhuman 16; Atomic + Information 68 (52 %). Techs with 0 buildings get 2 (Dikes and Sluices, Modern
  Policing, Ship Canals, Perennial Irrigation, Desert Reclamation, Comparative Planetology, Building with Nature, Albedo
  Modification, Planetary Quarantine) or 1 (Flash Locks, Windmill Drainage, River Regulation). `now` = live ordinary
  buildings on that tech. Full thin-tech list with counts: `_work_b\out\thin_techs_b.tsv` (279 pack techs in the census
  thin columns, plus the core techs there).

Scripts (`_work_b`, read only outside `plan`): `techinfo_b.py out` (live techs with bGlobal / disabled flags and per-tech
ordinary buildings via `survey\c2c_model.py`), `thin_b.py out`, `check_b.py` (re-checks techs, names against
`names_live_r14.tsv`, wonders_taken_by_threads.tsv, civic neighbours; rewrites tech_col / now / prev / next; report
`_work_b\out\check_b_report.txt`), `swap_b.py` (one-off name swaps). Remaining checker hits are generic substrings only
(Laboratory, Observatory, Missile Battery, Textile Mill, Treasury) - judged acceptable.

## Findings
- The census "free" list missed taken items (its regexes were narrow): Lunar Gateway (= live Lunar Orbital Platform-Gateway),
  Universal Declaration of Human Rights (= Human Rights Declaration), Ceres settlement study (= Ceres Megasatellite), Three
  Gorges Dam, Great Green Wall, Lunar Crater Radio Telescope, Callisto HOPE (= Mission to Callisto), Menlo Park (= Edison's
  Workshop), First Geneva Convention (close to Red Cross), Apollo 11 (= Apollo Program project), Super-Kamiokande (generic
  Neutrino Observatory, kept IceCube only). All dropped. Gross National Happiness, Water Board, Orangery, Wafer Fab, Think
  Tank, Fertility Clinic, Data Embassy are live names - swapped.
- Tennessee Valley Authority dropped: still an operating federal corporation (rule 7 risk); Nuremberg Trials instead.

## For the coordinator to decide
1. `wonders_taken_by_threads.tsv` did not exist when I finished: re-run `python check_b.py` when it does; it flags overlaps.
   Likely thread interest: Darjeeling Himalayan Railway (Pass), Hiroshima Peace Memorial (Mend), Nuremberg Trials (Blue Helmet),
   Origin of Species, Eastern State Penitentiary. Each batch has one reserve.
2. Civic screen: 11 categories reach 21 rungs (Agriculture, Currency, Education, Garbage, Military, Religion, Welfare,
   Workforce at 21; Foreign Affairs, Immigration, Justice, Purpose at 20). The icon display holds 20 at 1440 / 1280
   (CIVICS_NOTES_R11, ENGINE_FACTS_R7_CIVIC 5); the player uses the list display. Accept, or drop one V2 row in each 21 category.
3. Loose tech fits (flagged in the `note` column): Rubin (Space Domain Awareness), Desertec reserve (Photon Thermodynamics),
   Metropolitan Cathedral (Silver Amalgamation), Nikko Toshogu (Divine Right, col 64 vs date 71), Parental Leave (Medical
   Imaging), Regularization (Digital Rights). Swap if the tech planner has a better live home.
4. Einstein Telescope is a third gravitational-wave wonder (LIGO, LISA triangle live): keep or use the W6 reserve.
5. Sources: 8 pages fetched 2026-12-05 (Wikipedia summaries: ILRS, Nautilus-X, Neptune Odyssey, Desertec, Gibraltar
   tunnel, Einstein Telescope, Rubin, Antarctic Treaty; Moon Village redirects to "Moonbase", Mars Ice Home has no page);
   the rest are standard references NOT fetched - authors fetch each before writing pedia text. Civic institution dates
   are from memory: UNVERIFIED until the author checks (esp. Flexitime 1967, Draft Lottery date, Mothers' Pensions 1911,
   Multigenerational Homes programme 2006, AirLand Battle 1982, Multi-Domain Operations 2018).
6. Ladder numbers are for the civic author (house rule: never worse than the rung before; Language >= +3 gold / research
   over Plain Language and below Universal Translator).
