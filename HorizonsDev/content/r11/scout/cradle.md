# Domain `cradle` - the Cradle (family, childhood, population)

Scout: `r11-scout-life`, 2026-11-28. Rows: `scout\candidates_r11-scout-life.tsv` (domain `cradle`, 11 rows). Cut-off: decision 3 (no new tech at column 24 or earlier). Sources READ: live `CIV4TechInfos.xml` + `Horizons_TX_CIV4TechInfos.xml` (prerequisites), `research\save_techs.tsv` (live columns and names, 1,140 enabled techs), all tech pedias in the game text, names registry r9 + r8 plan (name clashes). Every from / also / to was checked by script: exists, earlier column, room before the `to`.

## What exists (enabled techs, column)

| era | col | tech | relevant content / pedia (READ) |
|---|---|---|---|
| Prehistoric/Anc | 20 / 21 / 22 | Community, Caste System, Ancestor Worship | Charity civic, Town Hall; Childbirth Hut is on Shelter Building |
| Ancient | 25 / 29 / 30 / 33 | Folk Medicine, Matriarchy, Patriarchy, Census | Census = counting for tax and levy (Palermo Stone) |
| Classical/Med | 38 / 49 | Ancient Medicine, Infirmaries | Foundling Hospital bldg on Ancient Medicine; Orphanage, Almshouse on Civil Service (46) |
| Renaissance | 63 | Probability | pedia already covers Graunt's 1662 tables and Halley's 1693 life table (so no "Demography" candidate) |
| Industrial | 71 / 73 / 74 / 76 / 77 | Statistics, Vaccination, Pedagogy, Germ Theory, Anesthesia, Medicine, Women's Suffrage | National Census; Kindergarten (Pedagogy); Day Care Center (Suffrage); Semmelweis named in Germ Theory |
| Ind/Atomic | 80 / 94 | Compulsory Education, Modern Health Care | Youth Center, Retirement Home, National Insurance civic |
| Atomic-Info | 100 / 101 / 108 / 117 / 119 | Genetics, Bioethics, Cloning, Personalized Health, Replacement Organs | |
| Nanotech | 126 / 129 / 132 | Mainstream Cloning, Anti-Aging Medicine, Spin Gravity, Regenerative Medicine | Longevity civic; Spin Nursery bldg |
| Trans/Stellar | 139 / 155 / 158 | Homo Superior, Embryo Colonization, Gerontocracy | Embryo Colonization pedia mentions ectogenesis in passing |

Searched (names and all pedia texts): midwi, obstetr, childbirth, childbed, birth, matern, foundling, orphan, kindergarten, pediatr/paediatr, infant, child, juvenile, cruelty, family planning, contracep, birth control, pill, demograph, fertility, inherit, primogen, heir, dowry, adoption, kinship, lineage, filial, elder, old age, pension, geriatr, gerontol, aging, senesc, longev, womb, ectogen, incubat, nursery, reproduc. None of the candidates exists as a tech.

## Candidates in historical order (rank)

1. **Midwifery** (Ancient, A) - Folk Medicine -> Ancient Medicine. Kahun Gynaecological Papyrus c. 1825 BC, birth bricks, Soranus' Gynaecology: the first medical specialty, absorbed into learned medicine.
2. **Filial Piety** (Classical, B) - Ancestor Worship (+ Patriarchy) -> Confucianism, Civil Service. Xiaojing; Han recruitment of the "filial and incorrupt" from 134 BC; Roman pietas. Care of the old as a public virtue.
3. **Primogeniture** (Medieval, C) - Feudalism -> Chivalry, Colonialism. Undivided fiefs, landless younger sons (Duby 1964).
4. **Foundling Hospitals** (Medieval, A) - Infirmaries (+ Guilds) -> Public Museums, Pedagogy. Milan 787, the Innocenti (1419-45, the silk guild), Coram's London hospital with Hogarth's gallery (1739), Pestalozzi's orphans at Stans.
5. **Obstetrics** (Renaissance, A) - Anatomy (+ Printing Press) -> Germ Theory, Anesthesia. Roesslin 1513, forceps, Rotunda Dublin 1745, Smellie 1752; Semmelweis' childbed fever, chloroform in childbirth.
6. **Child Protection** (Industrial, A) - Pedagogy (+ Emancipation) -> Compulsory Education, Human Rights. NYSPCC 1875, Act of 1889, first juvenile court 1899, Declaration of Geneva 1924.
7. **Paediatrics** (Industrial, B) - Vaccination (+ Germ Theory) -> Modern Health Care. Enfants-Malades 1802, Great Ormond Street 1852, the milk depot (1894): infant mortality falls.
8. **Family Planning** (Atomic, B) - Women's Suffrage (+ Medicine) -> Counterculture, Minority Rights. Jacobs 1882, Sanger 1916, IPPF and India 1952, the pill 1960, Tehran 1968; carries the demographic transition.
9. **Gerontology** (Information, A) - Molecular Biology (+ Modern Health Care) -> Personalized Health, Anti-Aging Medicine. Metchnikoff 1903, geriatric wards 1935, Hayflick 1961, lifespan genes.
10. **Artificial Wombs** (Nanotech, B) - Replacement Organs (+ Mainstream Cloning) -> Embryo Colonization. Haldane 1923, the 2017 lamb "biobag".
11. **Spaceborn Childhood** (Nanotech, A) - Spin Gravity -> Deep Space Colonies, Generation Ships. Quail on Mir 1990, medaka on STS-65 1994, mouse sperm and embryos on the ISS 2017-2023.

## The thread I would pick (8)

Midwifery - Filial Piety - Foundling Hospitals - Obstetrics - Child Protection - Family Planning - Gerontology - Spaceborn Childhood. It follows a life from birth to old age and then off the planet: the craft of birth, the duty to the old, the abandoned child, birth as science, the child under law, the chosen family, the science of ageing, the first children born in space. Each era from Ancient to Nanotech has one. Spares: Paediatrics (if a medical step is wanted; it overlaps the Remedy), Artificial Wombs (strong late link to Embryo Colonization), Primogeniture (weakest).

**Space city late game:** Spaceborn Childhood (and Artificial Wombs) let an orbital megacity grow its own citizens instead of importing them: a Spaceborn Creche (+growth, +happiness) for 300-citizen habitats; Gerontology's ward keeps an old population productive.

## What else the thread could carry

- **Units:** a healer line Midwife (Ancient) -> Health Visitor (Industrial) -> Community Nurse; Foundling as a cheap free worker or settler from the Foundling Hospital; the existing Medic stays with Medicine.
- **Civics (category Welfare, `CIVICOPTION_WELFARE`):** "Xiaolian" (Filial Piety: officials chosen for conduct, +happiness from old citizens), "Child Benefit" (Child Protection / Family Planning: growth for gold), "Habitat Natalism" (Spaceborn Childhood: growth in space cities). A Population or Society civic "Demographic Transition" on Family Planning.
- **Quests and events:** "The First Spaceborn Generation" (quest: raise a space city to N citizens born there); Centenarian (event on Gerontology); Coram's Tokens (story: the tokens mothers left with foundlings, kept in London); Twenty-four Filial Exemplars (event chain); projects: "Declaration of Geneva" (one per world, +happiness everywhere).

## Doubts

- **The one that matters:** Primogeniture is the only kinship / inheritance step I could weave convincingly, and it is weak (its links are a historians' thesis, not a dependency). Kinship as such is prehistoric (Nomadism, Tribalism pedias) and inheritance law sits inside Code of Laws and Common Law. I would leave kinship out of the thread.
- Overlap with the r11 work scout: their Factory Acts limits child labour; my Child Protection is family and welfare law (cruelty, juvenile courts, rights of the child). Keep both or fold the factory clauses into theirs.
- Foundling Hospitals -> Public Museums rests on the London hospital's picture rooms (often called Britain's first public art gallery); Pedagogy is the firmer `to`.
- Filial Piety is mostly Chinese evidence; the pedia must name Rome and the Hebrew law too, and must not imply it is only Chinese. Mouse embryos on the ISS: VERIFIED (Wakayama et al., iScience, 27 Oct 2023, doi 10.1016/j.isci.2023.108177; embryos launched August 2021, grew to blastocysts in 4 days, lower survival than on Earth).
