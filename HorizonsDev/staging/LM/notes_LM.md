# Batch LM - the Mirror (round 11 "Grandeur", thread of the care of the body)

Author `r11-lm`, 2026-11-28. Generator `_work\gen_lm.py` (one table; every XML / tsv / json file is written from it;
infrastructure copied from `staging\RD\_work\gen_rd.py`), checker `_work\verify_lm.py`, fact check
`_work\factcheck_LM.md`. Run from `HZ`:

    python staging\LM\_work\gen_lm.py        prints PROVISIONAL lines for technologies the plan does not hold yet
    python staging\LM\_work\verify_lm.py     quotas, prices, values, space caps, texts, sources
    python tools\validate_r11.py staging\LM  ERRORS: 0
    python tools\names_r11.py --batch LM     0 clashes

STATUS 2026-11-28: complete, three technologies PROVISIONAL. verify_lm 0 problems; validate_r11 ERRORS 0 (8 warnings:
R11-K1 for the three unplaced technologies and "iCost not checked" for their five buildings); names 0 clashes.


REVIEW 2026-11-28 (r11-rev-t6, on the FINAL plan): `_workeview_LM.md` supersedes this file where they differ.
In short: all 6 technologies placed; the Barber-Surgeon re-home onto Barbering STANDS (SAFE-EARLIER; its window to the
Surgeon grows from 7 to 12 columns), the Plastic Surgery Clinic re-home is WITHDRAWN (12 columns later); the capstone
trimmed to the rule (14.4 against 14.7) with `bForceNoPrereqScaling`; Sidcup raised over the Atomic median; the three
orbital buildings' health 7 -> 5; the Hippocrates line replaced by the confirmed Juvenal line, Pare's English as
printed; the helper report's corrections applied (granite slabs, Memory of the World 2008; pedicle, Gibson-Medawar
1943, Varro / Pliny, "Great Competition", AGBRESA and the 2013 study removed or rewritten).

## State of the technology plan (read this first)

`TECH_PLAN_R11.tsv` (no `.final` marker yet) holds three of the six technologies: Gymnasia (CLASSICAL, new col 46,
cost_col 40, OR Memory Arts, required by Acoustics), Barbering (MEDIEVAL, 59, cost_col 49, OR Anatomy, required by
Battlefield Medicine, Obstetrics, Dentistry), Dentistry (MEDIEVAL, 60, cost_col 49, OR Barbering, required by Medicine -
the draft had it Renaissance). Physical Culture, Plastic Surgery and Microgravity Fitness are PROVISIONAL: cost_col =
the middle of the draft era's live technologies (Industrial 67, Atomic 79, Nanotech 105). No `spare` row of LM
(Wash-Houses, Aerobic Fitness) was placed. `weave\plan_by_thread_r11.tsv` did not exist.

When the plan is complete: re-run the generator (prices follow), then the verifier (values move with the price).
No text names a neighbour technology ("leads to" is checked by the verifier). If the plan drops a technology, the
generator stops: move its buildings to the nearest LM technology and delete its TECHS entry. If Plastic Surgery lands
at new column 106 or later, drop the Plastic Surgery Clinic re-home.

## What I made

Two of six technologies carry a whitelist effect: Gymnasia `iHealth:1`, Physical Culture `iHealth:1`.

| name | Type | class | technology | effect (one line) |
|---|---|---|---|---|
| Palaestra | BUILDING_HZ_PALAESTRA | REG | Gymnasia | +1 health, melee units +2 XP, education +2 |
| Gymnasium of Pergamon | BUILDING_HZ_GYMNASIUM_OF_PERGAMON | WW | Gymnasia | +2 health, +2 happiness, +3 research, +4 culture (doubles), melee +2 XP, education +6, tourism +2, Great Scientist 2; pop 6, Palaestra |
| Barber's Bathhouse | BUILDING_HZ_BARBERS_BATHHOUSE | REG | Barbering | +1 health, +1 happiness, +1 gold, disease -4 |
| Tooth-Drawer's Booth | BUILDING_HZ_TOOTH_DRAWERS_BOOTH | REG | Dentistry | +1 happiness, +1 health, +1 gold; Trading Post or Shopping District (the live Barber Shop's gate list) |
| Gymnastics Hall | BUILDING_HZ_GYMNASTICS_HALL | REG | Physical Culture | +1 health, +1 happiness, 1 Athlete slot, gun units +2 XP, education +5 |
| Wat Pho | BUILDING_HZ_WAT_PHO | WW | Physical Culture | +3 health, +2 happiness, +5 culture (doubles), education +8, tourism +4, Great Doctor 3; pop 8, river, Gymnastics Hall or Barber's Bathhouse |
| Royal Central Institute of Gymnastics | BUILDING_HZ_CAPSTONE_MIRROR | NW capstone | Physical Culture | every Gymnastics Hall +1 happiness, every Palaestra +1 research, every Barber's Bathhouse +1 gold; +2 health, +3 culture, education +10, tradition MIRROR; needs 3 Palaestras, 2 Barber's Bathhouses, 2 Gymnastics Halls |
| Burns Unit | BUILDING_HZ_BURNS_UNIT | REG | Plastic Surgery | +2 health, +1 happiness, heal people-units +5, disease -10; Hospital chain |
| Queen's Hospital, Sidcup | BUILDING_HZ_QUEENS_HOSPITAL_SIDCUP | WW | Plastic Surgery | +3 health, +2 happiness, +2 research, +4 culture (doubles), heal +10, disease -15, education +5, Great Doctor 3; pop 10, Burns Unit |
| Resistive Exercise Bay | BUILDING_HZ_RESISTIVE_EXERCISE_BAY | REG orbital | Microgravity Fitness | +3 health, +1 happiness, 1 Athlete slot |
| Bone Density Clinic | BUILDING_HZ_BONE_DENSITY_CLINIC | REG orbital | Microgravity Fitness | +2 health, +10 research, 1 Doctor slot, disease -15 |
| Short-Arm Centrifuge | BUILDING_HZ_SHORT_ARM_CENTRIFUGE | REG orbital | Microgravity Fitness | +2 health, +1 happiness, +5 research; one-time gate pop 40 |

Counts: ordinary 8 (T + 1 = 7 needed; 5 Earth, 3 orbital), World Wonders 3 (= round(6 / 2), one each on Gymnasia,
Physical Culture, Plastic Surgery), National Wonder 1 (the capstone), units 0. Nothing obsoletes (no XR folding).
No food, no population, no `iFoodKept`, no percent modifiers anywhere in the batch.

Values (verify_lm, `wonder_rebalance.value()`, at the current / provisional columns): Gymnasium of Pergamon 16.6 /
need 13.4; Wat Pho 32.3 / 26.0 (provisional); Queen's Hospital 46.0 / 40.2 (provisional); capstone 42.0 / 39.5
(1.5 x Industrial median x investment 4,680 = own 1,540 + 3 x 280 + 2 x 380 + 2 x 770; Great Doctor points taken off
to stay close to the capstone rule, decision 10). Re-run when the plan fixes
the last three columns.

The capstone carries `FreePromoTypes` PROMOTION_HZ_TRADITION_MIRROR (staged by NA: +10 heal in neutral lands, foot
and mounted). Its display name is the historical name of Ling's institute (Kungliga Gymnastiska Centralinstitutet,
1813); the body exists today under another name (the Swedish School of Sport and Health Sciences), so the item is
named by what it was, not by a living organisation. Queen's Hospital: the historical name of 1917-1930; the hospital
today is Queen Mary's Hospital, Sidcup - the item uses the name that no longer exists.

Experience lines (`UnitCombatFreeExperiences`, shape of the live BM entries and the Athletic Megacomplex): Palaestra and
Pergamon MELEE +2 (Greek citizens trained for the phalanx in the palaestra), Gymnastics Hall GUN +2 (Jahn's and Sokol's
gymnastics prepared recruits). The live Hellenic Gymnasia (no technology, religion Hellenism) is left alone and not
duplicated (decision 3).

### Space buildings and the round-9 caps (ROUND9_GUIDE 5; verify_lm and R11-SPACE check them)

All three on Microgravity Fitness (Nanotech), map categories exactly CISLUNAR + SOLAR_SYSTEM, hurry 10000, conquest
66, ratings 1/1/1/1, cost = rule_REG at the (provisional) cost_col.

| building | flat commerce (cap 40) | production (cap 10) | happiness + health (cap 4) | percent (one, cap 3) | slots (cap 2) | food / per-citizen |
|---|---|---|---|---|---|---|
| Resistive Exercise Bay | 0 | 0 | 1 + 3 = 4 | none | 1 Athlete | none |
| Bone Density Clinic | 10 research | 0 | 0 + 2 = 2 | none | 1 Doctor | none |
| Short-Arm Centrifuge | 5 research | 0 | 1 + 2 = 3 | none | 0 | none |

Seven health for an orbital city from the thread - the weight the brief asked for, flat (per-citizen health is
forbidden outside BH). Existing space content of the same subject and how these differ: Reconditioning Gymnasium (BH,
Rapid Recuperation: rehabilitation of crews back from long tours), FutureBuildings' Freefall Physiology Clinic (gene
editing of the bone pathways) and FB8's graded-gravity ward (a hospital). Mine are the daily regime for people who work
in free fall (exercise devices), screening and drugs, and intermittent artificial gravity - the countermeasures of
present space medicine.

### Units: none

The thread's people were civilians - gymnasiarchs, bath-keepers, tooth-drawers, gymnastics teachers, surgeons. The one
honest unit, the barber-surgeon who followed armies, already exists (`UNIT_HZ_BARBER_SURGEON`, round 8, batch MB) and is
re-homed onto Barbering instead (below). A Turner or Sokol regiment (the Turner regiments of the American Civil War)
would be a military formation for batch UM, not body care; a "Gymnasiarch" unit that trains units has no historical
counterpart as a moving unit and the Palaestra / Gymnastics Hall XP lines do that job; the Tooth-Drawer would be a
medic clone with nothing the Barber-Surgeon does not already do.

### Re-homes (`rehome_LM.tsv`)

1. `UNIT_HZ_BARBER_SURGEON` (Battlefield Medicine) -> Barbering: `rehome_check_r11.py` SAFE-EARLIER (cost column 53 ->
   49.5; new grid 64 -> 59), nothing stranded, PROVISIONAL until the plan is final. Edges unchanged: Doctor -> Barber-
   Surgeon (MB merge entry) and Barber-Surgeon -> Surgeon; the Doctor keeps Surgeon as a second target, so it is not
   hidden earlier.
2. `BUILDING_PLASTIC_SURGERY_CLINIC` (Modern Health Care, new 105) -> Plastic Surgery: cannot be judged by the tool yet
   (draft-only technology, exit 3); manual SAFE-EARLIER if the cell lands between 97 and 105.
   Not proposed: Barber Shop (Sanitation, d = +10.5 > +9), Dentist (Medicine, d = -17.5 < -15), Gym (Modern Health Care;
   its subject is the Aerobic Fitness spare, not placed), Hellenic Gymnasia (no technology; decision 3).

## For other batches

- **PF (Europe wonders)**: Barber-Surgeons' Hall, London (the 1540 company, Holbein's charter painting, the anatomy
  theatre of 1636, destroyed 29 December 1940) is free - a strong Renaissance wonder this thread had no slot for.
- **JB (projects)**: "Sokol Slet" (mass gymnastic festival, Prague, first in 1882) as a world-happiness project of the
  Industrial era.
- **EA / EB / EC (stories)**: Sandow's Great Competition (1901, Conan Doyle among the judges); the Guinea Pig Club
  (June 1941, 39 founding patients, 649 by 1945); Polyakov's 437 days; Kitty Wilkinson's wash-house (1832) - the
  spare Wash-Houses technology's subject.
- **ID / IE (civics)**: a Welfare or Education option "Physical Education" (scout page); live content it could name:
  BUILDING_GYM (live). My buildings only once fixed in advance.
- **Spare technologies** if room appears: Wash-Houses (Liverpool 1842, Baths and Washhouses Act 1846) and Aerobic
  Fitness (Cooper's Aerobics 1968, the running boom) - the Gym (Modern Health Care) could re-home onto Aerobic Fitness.

## Doubts

- Three of six columns provisional (above); values judged at provisional columns have room (smallest margin Queen's
  Hospital 46.0 / 40.2).
- Dentistry sits in the Medieval era of the plan (column 60), while its great names are of the 18th and 19th centuries;
  the Tooth-Drawer's Booth (fairs and markets) fits the column, the pedia tells the long story.
- Wat Pho is a working Buddhist temple: described from its own history (kings, inscriptions, the school), its effect is
  health and learning, not faith; it carries no religion tag. Facts single-sourced where marked in factcheck_LM.md.
- Quotations: Hippocrates (Regimen I.2) is marked VERIFY in factcheck_LM.md - the page-fetch helper could not reach a
  text of Regimen (fallback if it fails: Juvenal's "You should pray for a sound mind in a sound body", Satire X 356,
  verified); Xenophon was shortened to the part read verbatim.

## Sources

Technologies:
- Gymnasia: gymnasion / gymnos, strigil, oil, gymnasiarch, palaestra - Wikipedia "Gymnasium (ancient Greece)" (scout
  page; memory); Plato at the Academy c. 387 BC, Aristotle at the Lyceum 335 BC (draft row, standard dates); Galen On
  Exercise with the Small Ball, Philostratus Gymnasticus (draft row / scout); quote Xenophon Memorabilia III.12.8,
  Marchant (Loeb 1923) - Perseus, read verbatim (first half, used).
- Barbering: Varro via Pliny, Natural History VII.211 (barbers from Sicily 300 BC; memory, not found on the fetched
  page); London guild 1308 (Richard le Barbour), the Act of 1540, the split of 1745, the pole - Wikipedia "Worshipful
  Company of Barbers", "Barber surgeon" (read); Pare - Wikipedia "Ambroise Pare" / Wikiquote (quote "Je le pansai, Dieu
  le guerit", rendered "I dressed him, and God healed him"; Wikiquote gives "I bandaged him").
- Dentistry: al-Zahrawi's dental instruments and gold wire (Kitab al-Tasrif; memory); Fauchard 1728, two volumes,
  "father of modern dentistry" - Wikipedia "Pierre Fauchard" (read); Hunter 1771 (draft row); Baltimore College of
  Dental Surgery 1840 - Wikipedia (read: 2 June 1840, Hayden and Harris, first dental college); Wells December 1844,
  Morton 16 October 1846 (draft row; standard); quote Much Ado About Nothing V.i, Leonato - Wikiquote (read).
- Physical Culture: Jahn, Hasenheide 1811, grounds closed 1819 - Wikipedia "Friedrich Ludwig Jahn" (read); Ling 1813,
  Royal Central Institute of Gymnastics - Wikipedia "Pehr Henrik Ling" (read); Sokol, Prague 16 February 1862, Tyrs and
  Fugner - Wikipedia "Sokol" (read); FIG, Liege 23 July 1881, oldest existing international sports organisation -
  Wikipedia (read); Sandow, Royal Albert Hall 1901 (judges incl. Conan Doyle) - Wikipedia "Eugen Sandow" (read; the
  name "Great Competition" from the draft row); quote Locke, Some Thoughts Concerning Education (1693) section 1 -
  Wikiquote (read).
- Plastic Surgery: Sushruta Samhita nose flap (scout; memory); Tagliacozzi 1597 - Wikipedia (read); Gillies, Sidcup 1917,
  tubed pedicle (memory for the pedicle); McIndoe, East Grinstead, Guinea Pig Club June 1941 - Wikipedia (read); Gibson
  and Medawar 1943 (J. Anat. 77, 1943; memory, not found on the fetched page); quote Tagliacozzi in the English
  rendering quoted on his Wikipedia page (read).
- Microgravity Fitness: bone loss about 1-1.5 percent a month - Wikipedia "Effects of spaceflight on the human body"
  (read); Skylab cycle ergometer and Skylab 4 treadmill (memory); Polyakov 8 January 1994 - 22 March 1995, 437 days -
  Wikipedia (read); ISS at least two hours a day, the resistive device (Wikipedia gives its installation as 2009 - the
  text gives no year); quote Hippocrates, Regimen I.2, tr. W. H. S. Jones (Loeb 1931) - VERIFY (not reached).

Buildings and wonders:
- Palaestra: Wikipedia "Palaestra" (memory): sand court, colonnades, rooms for oiling and dusting, ruins at Olympia and
  Delphi.
- Gymnasium of Pergamon: Wikipedia "Pergamon" (read): 2nd century BC, terraces, the boys' gymnasium on the lowest, the
  palaestra on the upper; "one of the largest" (no superlative); Galen born 129 at Pergamon, from 157 physician to the
  gladiators of the High Priest of Asia (Wikipedia "Galen", read).
- Barber's Bathhouse: medieval bathhouses, bath-keepers' trades, decline in the 16th century (firewood, syphilis) -
  memory; general.
- Tooth-Drawer's Booth: travelling tooth-drawers; paintings by Honthorst (The Tooth Puller, 1627) and Jan Steen (The
  Tooth-Puller, 1651) - memory; the pelican - memory.
- Gymnastics Hall: Turnhallen, Sokol halls, Swedish drill halls, Turner clubs in the United States - memory / scout.
- Wat Pho: Wikipedia "Wat Pho" (read): older than Bangkok, Rama I from 1788, Rama III's renovation from 1832, the 46 m
  Reclining Buddha, the inscriptions (stone; the page says granite slabs, other sources marble - the text says stone),
  "Thailand's first public university", statues of hermits showing massage and yoga postures, Memory of the World
  (the page gives 2008 - the regional register; the text gives no year), the massage school (1955 or 1957 - no year in
  the text); next to the Grand Palace and the Chao Phraya (memory).
- Royal Central Institute of Gymnastics: Wikipedia "Pehr Henrik Ling" and "Swedish School of Sport and Health Sciences"
  (read): 1813, four branches pedagogical / medical / military / aesthetic, today GIH; Ling 1776-1839; fencing master
  and poet, medical gymnastics as a root of physiotherapy (memory).
- Burns Unit: McIndoe's saline baths instead of tannic acid, treating patients as men (Wikipedia "Archibald McIndoe",
  read in part; saline baths memory); post-war burns units - general.
- Queen's Hospital, Sidcup: Wikipedia "Queen Mary's Hospital, Sidcup" and "Harold Gillies" (read): opened 1917 in the
  grounds of Frognal House (the pages disagree on the month - the text gives none), more than 11,000 operations on over
  5,000 men, renamed Queen Mary's Hospital in 1930; Henry Tonks's drawings and the tubed pedicle (memory); the mirrors
  ("it is said").
- Resistive Exercise Bay: ISS treadmill with harness, cycle, resistive device with vacuum cylinders (Wikipedia
  "Advanced Resistive Exercise Device", read).
- Bone Density Clinic: bone loss rates (as above); bisphosphonate plus resistive exercise on the ISS (LeBlanc et al.,
  Osteoporosis International 2013 - memory, VERIFY).
- Short-Arm Centrifuge: the 2019 artificial-gravity bed-rest study at DLR :envihab, Cologne, with NASA and ESA (AGBRESA;
  memory - not found on the fetched page, VERIFY).
- Great people (gp_names_LM.tsv): dates from the same pages; none is in the game's great-person names (registry search:
  Pare, Fauchard and John Hunter are, so they are not used).
