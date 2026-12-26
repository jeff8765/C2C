# Batch RD - the Cradle (round 11 "Grandeur", thread of family, childhood and population)

Author `r11-rd`, 2026-11-28. Generator `_work\gen_rd.py` (one table; every XML / tsv / json file is written from it),
checker `_work\verify_rd.py`, fact check `_work\factcheck_RD.md`. Run from `HZ`:

    python staging\RD\_work\gen_rd.py        prints PROVISIONAL lines for technologies the plan does not hold yet
    python staging\RD\_work\verify_rd.py     quotas, prices, values, space caps, role scan, texts, sources
    python tools\validate_r11.py staging\RD  ERRORS: 0
    python tools\names_r11.py --batch RD     0 clashes

STATUS 2026-11-28 (REVIEWED by r11-rev-t3 on the FINAL plan; `_workeview_RD.md` overrides this file where they differ): no RD technology dropped; neighbour names and "leads on to" removed from all texts; capstone trimmed to the rule; Spin Nursery re-home withdrawn (d +22), Orphanage kept (d +7); memory facts checked. Original status 05:20: complete and PROVISIONAL. verify_rd 0 problems; names 0 clashes; validate_r11 gave
ERRORS: 0 while the plan had no round-11 rows (04:50), and gives ERRORS: 11 since the partial plan of 05:01 - all 11
are "unknown tech" for the five RD technologies the partial plan does not hold yet (`hz_r11.load_tech_plan` takes
the plan as the only source once it has any round-11 row, so draft-only technologies become unknown). They go away
when the plan holds the five rows; nothing in the batch needs to change for that except a re-run of the generator.

## State of the technology plan (read this first)

When this batch was written `TECH_PLAN_R11.tsv` held round-11 rows for only TWO of the seven technologies (Midwifery:
CLASSICAL, live 43, cost_col 39, OR Natural History, AND Folk Medicine, required by Anatomy; Foundling Hospitals:
MEDIEVAL, live 55, cost_col 48, OR Perspective, AND Infirmaries + Guilds, required by Humanism). The generator takes
those two from the plan and the other five from the draft with a PROVISIONAL cost_col (the middle cost_col of the
live technologies of the draft era: Renaissance 55, Industrial 67, Atomic 79, Information 92, Nanotech 105).
`weave\plan_by_thread_r11.tsv` did not exist. No `spare` row of RD was placed.

When the plan is complete, re-run the generator (prices follow automatically) and then CHECK BY HAND the neighbour
names in the texts: the `_PEDIA` and `_STRATEGY` of Obstetrics (Germ Theory, Anesthesia), Child Protection (Compulsory
Education, Human Rights), Family Planning (Counterculture, Minority Rights), Gerontology (Molecular Biology,
Personalized Health, Anti-Aging Medicine) and Spaceborn Childhood (Deep Space Colonies, Generation Ships) name the
DRAFT's neighbours. Midwifery and Foundling Hospitals already name the plan's (Anatomy; Humanism). If the plan moves
Foundling Hospitals beyond live 55, drop the Orphanage re-home (d would exceed +9). If a technology is dropped, the
generator stops with a message; move its buildings to the nearest RD technology and delete its TECHS entry.

## What I made

Two of seven technologies carry a whitelist effect: Midwifery `iHealth:1`, Child Protection `iHappiness:1`.

| name | Type | class | technology | effect (one line) |
|---|---|---|---|---|
| Birthing House | BUILDING_HZ_BIRTHING_HOUSE | REG | Midwifery | +1 health, growth 5 percent faster, disease -3 |
| Mammisi of Dendera | BUILDING_HZ_MAMMISI_OF_DENDERA | WW | Midwifery | +3 culture (doubles), +2 health, +1 area health, growth 10 percent, Great Doctor 2; pop 5, river, Birthing House |
| Foundling Wheel | BUILDING_HZ_FOUNDLING_WHEEL | REG | Foundling Hospitals | +1 happiness, growth 5 percent, crime -3; Orphanage (or its successor) |
| Ospedale degli Innocenti | BUILDING_HZ_OSPEDALE_DEGLI_INNOCENTI | WW | Foundling Hospitals | +4 culture (doubles), growth 10 percent, every Foundling Wheel +1 happiness (player-wide), Great Artist 2; pop 6, river, Foundling Wheel |
| Lying-in Hospital | BUILDING_HZ_LYING_IN_HOSPITAL | REG | Obstetrics | +2 health, growth 10 percent, disease -8; Infirmary / Doctor's Office chain |
| Rotunda Hospital | BUILDING_HZ_ROTUNDA_HOSPITAL | WW | Obstetrics | +3 culture (doubles), +3 health, growth 15 percent, disease -15, Great Doctor 3; pop 8, Lying-in Hospital |
| Juvenile Court | BUILDING_HZ_JUVENILE_COURT | REG | Child Protection | +1 happiness, crime -10, education +5; Courthouse |
| Dom Sierot | BUILDING_HZ_DOM_SIEROT | WW | Child Protection | +4 culture (doubles), +3 happiness, growth 10 percent, crime -20, education +20, Great Doctor 2; pop 10, Juvenile Court |
| International Union for Child Relief | BUILDING_HZ_CAPSTONE_CRADLE | NW capstone | Child Protection | every Birthing House +1 happiness, every Foundling Wheel +2 culture, every Lying-in Hospital +1 gold +1 research; +3 culture, education +10, Great Statesman 2, tradition CRADLE (pending); needs 3 Birthing Houses, 2 Foundling Wheels, 2 Lying-in Hospitals |
| Family Planning Clinic | BUILDING_HZ_FAMILY_PLANNING_CLINIC | REG | Family Planning | +2 health, +1 happiness, education +8, disease -5; Hospital chain |
| Geriatric Ward | BUILDING_HZ_GERIATRIC_WARD | REG | Gerontology | +2 health, +2 happiness, +3 research, disease -10; Hospital chain |
| Spaceborn Creche | BUILDING_HZ_SPACEBORN_CRECHE | REG orbital | Spaceborn Childhood | +2 happiness, +2 health, growth 3 percent, education +15; Spin Nursery in the city |
| Habitat Gamete Bank | BUILDING_HZ_HABITAT_GAMETE_BANK | REG orbital | Spaceborn Childhood | +2 health, +8 research, growth 3 percent |
| Accoucheurs | UNIT_HZ_ACCOUCHEURS | unit (medic) | Obstetrics | clone of UNIT_DR: city disease -15, light healing; upgrades to Health Visitors |
| Health Visitors | UNIT_HZ_HEALTH_VISITORS | unit (medic) | Child Protection | clone of UNIT_MEDIC: city disease -30, light healing; upgrades to Medical Lab Technician |

Counts: ordinary 8 (= T + 1; 6 Earth, 2 orbital), World Wonders 4 (= round(7 / 2), one per technology on the first
four), National Wonder 1 (the capstone), units 2. Growth: "growth N percent" = `iPopulationgrowthratepercentage -N`
(the city's growth threshold, multiplied, CvCity.cpp 6105 `growthThreshold` / 20153); live precedent Fertility
Clinic -5, Hand Water Pump -5, Uterine Replicator -15, Levittown -20. Nothing adds population directly (PRIMER 8.2),
no food, no `iFoodKept`. Nothing obsoletes (no XR folding needed). Values (verify_rd, `wonder_rebalance.value()`):
Mammisi 15.5 / need 12.9, Innocenti 18.6 / 14.8, Rotunda 18.5 / 11.6 (provisional column), Dom Sierot 31.1 / 26.0
(provisional), capstone 49.2 / 34.1 (1.5 x Industrial median x investment 4,036 = own 1,540 + 3 x 270 + 2 x 368 +
2 x 475). These numbers move when the plan fixes the last five columns - re-run the verifier.

**Capstone tradition**: `PROMOTION_HZ_TRADITION_CRADLE` is written by batch NA, which is not staged; the validator
calls the Type unknown (ERROR). The generator therefore emits the `FreePromoTypes` block only when a staged NA file
or the installed module defines the promotion (prints `TRADITION PENDING`). Re-run after NA is staged. (Guide 4.1
says "the validator knows it" - it does not yet.)

**Display name of the capstone**: the body's French name is Union internationale de secours aux enfants, English
"International Save the Children Union". I chose the literal translation "International Union for Child Relief" so
that no item is named with the brand of a living organisation (Save the Children still exists); the pedia gives both
real names. The Union itself is defunct (merged 1946).

### Space buildings and the round-9 caps (ROUND9_GUIDE 5, by hand; verify_rd checks them)

Both sit on Spaceborn Childhood (Nanotech), map categories exactly CISLUNAR + SOLAR_SYSTEM, hurry 10000, conquest 66,
ratings 1/1/1/1, cost = rule_REG.

| building | flat commerce (cap 40) | production (cap 10) | happiness + health (cap 4) | percent modifiers (one, cap 3) | food / per-citizen |
|---|---|---|---|---|---|
| Spaceborn Creche | 0 | 0 | 2 + 2 = 4 | growth 3 | none |
| Habitat Gamete Bank | 8 research | 0 | 0 + 2 = 2 | growth 3 | none |

Education 15 on the Creche is a property source "as live buildings of the era (10-35)". I counted
`iPopulationgrowthratepercentage` as the one percent modifier (strict reading: the guide's list says "and the
like"); it does not raise the round-3 food ceiling, it only speeds the way to it. The coordinator may prefer 0.

### Units (DECISIONS_R11 7.5; role scan in verify_rd)

The units plan holds `UNIT_HZ_MIDWIVES` (UB20, Ancient, prefers Midwifery): so this thread has NO midwife unit. Its two
units are civil healers of the live medic role (Combat HEALTH_CARE, DefaultUnitAI PROPERTY_CONTROL, UnitAIs HEALER +
PROPERTY_CONTROL - the AI trains medics for both), made for what the real people did: fight disease in a city. Edits
against the clone (each justified) are in the table `UNITS[...]['diff']` of the generator. Edges:
Accoucheurs -> Health Visitors (own, later column), Health Visitors -> Medical Lab Technician (live x124; the Medic's
own edge). No merge entries into live units. Role scan: both edges keep AI, combat, property role and map
categories, no UnitAI lost. Gate check by hand (7.4): Accoucheurs need no resource, Health Visitors need none, so the
first edge hides Accoucheurs as soon as Health Visitors are trainable (their building lists overlap: Doctor's Office
chain); Medical Lab Technician has its own gates (Nanotech), so Health Visitors stay longer where those are missing.
Cost = the median live unit cost at the provisional cost_col (475, 650).

### Re-homes (`rehome_RD.tsv`; rehome_check.py does not know round-11 technologies: verdicts by hand)

1. `BUILDING_HZ_SPIN_NURSERY` (batch TO, Spin Gravity 129) -> Spaceborn Childhood: its pedia IS the technology's
   subject; d = +1 to +7; no dependants in the game; my Creche needs it in the city (same technology after the move).
2. `BUILDING_ORPHANAGE` (Civil Service 46) -> Foundling Hospitals (plan: live 55): d = +9, the edge of the rule.
   Not re-homed: Foundling Hospital (national wonder on Ancient Medicine 38: d = +17), Retirement Home (Modern Health
   Care 94 -> Gerontology, not the same subject), Day Care Center, Kindergarten (subjects of other technologies).

## For other batches

- **IA (Family civics)** - buildings of mine its civics could strengthen through `BuildingHappinessChanges` /
  `BuildingHealthChanges`-style lines: Protected Childhood (Child Protection) -> BUILDING_HZ_JUVENILE_COURT,
  BUILDING_HZ_FOUNDLING_WHEEL; Planned Families (Family Planning) -> BUILDING_HZ_FAMILY_PLANNING_CLINIC; Beanpole
  Families (Gerontology) -> BUILDING_HZ_GERIATRIC_WARD; Habitat Natalism (Spaceborn Childhood) ->
  BUILDING_HZ_SPACEBORN_CRECHE; Filial Duty / Marriage by Consent -> BUILDING_HZ_BIRTHING_HOUSE (live from the
  Classical era). (Only once those Types are "fixed in advance" for IA - PRIMER 4.0.)
- **PF (Europe wonders)**: Ospedale degli Innocenti, Rotunda Hospital and Dom Sierot are taken here - PF must not
  make them again (the names registry only sees staged batches).
- **EA / EB / EC (stories)**: Coram's tokens (the keepsakes mothers left with foundlings in London, now shown at the
  Foundling Museum); the Chamberlen forceps kept secret for a century; Agata Smeralda, the first child of the
  Innocenti (1445); the Mary Ellen Wilson case (1874); a centenarian's letter (Gerontology); the first child born in
  an orbital city (Spaceborn Childhood; cap any population effect).
- **JB (projects)**: "Declaration of Geneva" (1924) as a world project (+happiness), the 1959 Declaration / 1989
  Convention as its later steps.
- **UE / units**: a space medic for orbital cities (none exists before the Fleet Hospital Ship).
- **Spare technologies** I would weave if room appears: Paediatrics (Enfants-Malades 1802, Great Ormond Street 1852,
  the Goutte de Lait milk depots 1894) between Vaccination and Modern Health Care; Artificial Wombs (Haldane 1923,
  the 2017 lamb "biobag") before Embryo Colonization; Filial Piety (the Xiaojing, the xiaolian of 134 BC).

## Doubts

- Five of seven columns are provisional (above). Rotunda / Dom Sierot / capstone values are judged at provisional
  columns; the World Wonders have room (the weakest margin is the Mammisi, 15.5 / 12.9).
- The Mammisi is a temple building of the ancient Egyptian religion (not practised today) - described from the
  reliefs; the wonder's effect is health and growth, not faith.
- Gamete Bank: a real research direction (ISS mouse sperm, founder-population studies), but the building itself is
  extrapolation and the pedia says so.
- Web search budget of the session ran out during the fact check: the items marked "memory" in factcheck_RD.md were
  checked against one source only. They are standard facts, but a reviewer may want a second source.

## Sources

Technologies:
- Midwifery: Kahun Gynaecological Papyrus (c. 1800 BC, Lahun, found by Petrie 1889) - Wikipedia "Kahun Gynaecological
  Papyrus" (memory); Abydos birth brick c. 1750 BC (Wegner, Penn Museum excavation 2001; scout page cradle.md);
  Meskhenet; Exodus 1:15-21 (Shiphrah, Puah) and the quote Exodus 1:17 KJV; Plato, Theaetetus 149a (Phaenarete);
  Soranus of Ephesus, Gynaecology (early 2nd c. AD; tr. O. Temkin 1956) - scout page.
- Foundling Hospitals: Datheus of Milan 787, Enfants-Trouves letters patent 1670 - Wikipedia "Foundling hospital"
  (read 2026-11-28 through the API: 1670 confirmed; Datheus from memory / scout); Innocenti 1419 / first child 5 Feb
  1445 - web search (Wikipedia, Atlas Obscura, The Art Newspaper); Coram's charter 1739, the picture rooms (Foundling
  Museum); Chinese infant-nurturing halls (yuying tang) - memory, UNVERIFIED second source; quote = the corporate
  name in the 1739 charter.
- Obstetrics: Roesslin, Der Swangern Frauwen und Hebammen Rosengarten (1513); Louise Bourgeois, Observations diverses
  (1609); Chamberlen forceps; Mosse 1745; Smellie's Treatise (1752, Wikipedia "William Smellie (obstetrician)", read);
  du Coudray (Wikipedia, read: machine, Abrege 1759, about 4,000 pupils); Semmelweis 1847; Simpson 1847; quote Holmes,
  "The Contagiousness of Puerperal Fever" (1843) - Fordham sourcebook full text, read and matched word for word.
- Child Protection: Mary Ellen Wilson 1874 (Wikipedia, read: Bergh, Gerry), NYSPCC 1875; Prevention of Cruelty to, and
  Protection of, Children Act 1889; Illinois Juvenile Court Act 1899 (memory); Jebb, Declaration 1923 / League 1924
  (web search: University of Minnesota library, Humanium); quote = the Declaration's preamble.
- Family Planning: Aletta Jacobs 1882 (Wikipedia, read); Sanger, Brownsville, 16 Oct 1916, raided (memory); Stopes,
  Mothers' Clinic, 17 March 1921, 61 Marlborough Road, Holloway (web search: Embryo Project, Britannica, RCN archive);
  Thompson 1929 / Notestein 1945 (demographic transition; scout); IPPF Bombay 1952, India 1952, the pill 1960
  (scout / memory); quote Proclamation of Teheran para 16 (web search: UMN, UNFPA).
- Gerontology: Mechnikov / Metchnikoff coined "gerontology" 1903 (Wikipedia "Gerontology", read); Nascher
  "geriatrics" 1909 (Wikipedia, read); Marjory Warren 1935 / BMJ 1943 (Wikipedia, read); Baltimore Longitudinal Study
  of Aging 1958 (memory); Hayflick and Moorhead 1961 (Wikipedia "Leonard Hayflick", read; Hayflick died 2024); quote UN
  Principles for Older Persons, res. 46/91, principle 17 (web search: UN DESA).
- Spaceborn Childhood: quail hatched on Mir 1990 and medaka on STS-65 1994 (Wikipedia "Animals in space", read);
  ISS mouse sperm (Wakayama et al., Science Advances 2021) and embryos (iScience, 27 Oct 2023) - scout page, which
  verified the 2023 doi; quote NASA SP-413 (1977), chapter "Human Needs in Space" (space.nss.org text, read and matched).

Buildings and wonders:
- Birthing House: Deir el-Medina "birth arbour" ostraca and the Abydos birth brick (Hathor) - memory / scout.
- Mammisi of Dendera: web search (Wikipedia "Mammisi", MIT Dome record): Nectanebo I (380-362 BC), Ihy son of Hathor,
  the Ptolemaic wall across it, the Roman birth house under Trajan and Hadrian.
- Foundling Wheel: ruota / tour; Innocenti basin -> wheel 1660 (web search, Atlas Obscura); decree of 19 January 1811
  requiring a wheel in every arrondissement's hospice (web search: Wikipedia "Foundling hospital", Sorbonne dossier);
  closures in the 19th century (sources differ on dates - the text gives none).
- Ospedale degli Innocenti: Arte della Seta 1419, Brunelleschi, loggia; della Robbia roundels 1487 (memory); first
  child February 1445; still an institute and museum (web search).
- Lying-in Hospital: Hotel-Dieu ward for childbirth (memory); Dublin 1745; London lying-in hospitals from 1747
  (Middlesex Hospital lying-in ward 1747, British Lying-in Hospital 1749 - memory); childbed fever in wards.
- Rotunda Hospital: Wikipedia "Bartholomew Mosse" and "Rotunda Hospital" (read): old theatre in George's Lane 1745,
  New Gardens with concerts, building by Richard Cassels (Castle) opened 8 December 1757, royal charter 1756, oldest
  continuously working maternity hospital; Rotunda room 1764 (memory, "in the 1760s" in the text).
- Juvenile Court: Illinois act 1 July 1899, Cook County court, Hull House reformers; Children Act 1908 (memory).
- Dom Sierot: Wikipedia "Janusz Korczak" (read): Krochmalna 92, Wilczynska, parliament / court / newspaper, the
  ghetto 1940, Treblinka 1942; founding 1912 (standard date; memory); the building survives (memory).
- International Union for Child Relief: web search (Wikipedia "International Save the Children Union", Geneva city
  pages): Jebb and Buxton, 6 January 1920, ICRC support, Declaration 1923 / 1924, merger 1946; Russian famine relief
  1921-22 (memory).
- Family Planning Clinic: Sanger 1916; Stopes 17 March 1921 Holloway, free advice to married women (web search); birth
  spacing and health (WHO recommendation of at least 24 months, memory).
- Geriatric Ward: Marjory Warren (Wikipedia, read); NHS 1948.
- Spaceborn Creche: NASA SP-413 (1977) - children among the residents and the design criteria (read).
- Habitat Gamete Bank: ISS freeze-dried mouse sperm, healthy pups (Wakayama et al. 2021; scout page); founder
  population studies (C. Smith, Acta Astronautica 2014 - civics plan row; memory).
- Accoucheurs: Wikipedia "William Smellie (obstetrician)" (read): London 1739, 900 pupils in ten years, his manikin,
  free deliveries for poor women whose births his pupils watched; the Treatise 1752.
- Health Visitors: Ladies' Sanitary Reform Association 1862 (Wikipedia "Health visitor", read; "of Manchester and
  Salford" from memory); Notification of Births Act 1907 (memory, the text gives no date).
- Great people (gp_names_RD.tsv): dates from the same pages (Soranus, Bourgeois, Mosse, Smellie, du Coudray, Coram,
  Pestalozzi, Jebb, Korczak, Jacobs, Stopes, Warren); none is in the game's great-person names (registry search).
