# Batch IA - the civic category Family (round 11 "Grandeur")

Author `r11-ia`, 2026-11-28. Generator `_work\gen_ia.py` (one table; every XML / tsv file is written from it), checker
`_work\verify_ia.py`, comparison `_work\compare_ia.py` (-> `_work\compare_IA.txt`, `compare_IA.md`), helpers
`_work\live_ia.py` (live civics, new-grid columns, eras, buildings, global techs), fact check `_work\factcheck_IA.md`.
Run from `HZ`:

    python staging\IA\_work\gen_ia.py          prints which technology each civic uses (plan / FALLBACK)
    python staging\IA\_work\verify_ia.py       plan, new-category rules, whitelist, buildings alive, LADDER, texts, art
    python staging\IA\_work\compare_ia.py      each civic beside its era's live neighbours
    python tools\validate_r11.py staging\IA    ERRORS: 0 (11 warnings, all R11-F4 = the RD building names, DECISIONS_R11 14)
    python tools\names_r11.py --batch IA       0 clashes

STATUS 2026-11-28: complete and PROVISIONAL on four technologies. verify_ia OK; validate_r11 ERRORS 0 / WARNINGS 11
(R11-F4 only); names 0 clashes. `TECH_PLAN_R11.tsv` holds 74 round-11 rows and NONE of the Cradle's (RD) technologies,
no `.final` marker: four civics stand on the plan's live fallback. When the plan holds them, re-run `gen_ia.py` (it
switches by itself and re-sorts by column), then `verify_ia.py` (era of the new column = the plan's era; the ladder).

## Files

- `Modules\Horizons\Horizons_IA_CIV4CivicOptionInfos.xml` - `CIVICOPTION_HZ_FAMILY` (Type + Description; root as VP).
- `Modules\Horizons\Horizons_IA_CIV4CivicInfos.xml` - 11 civics, the default first, then by technology column.
- `XML\GameText\Modules\Horizons\Horizons_IA_CIV4GameText.xml` - 35 keys: option "Family", abbreviation
  `TXT_KEY_CIVICOPTION_ABBR_HZ_FAMILY` "Fam." (the Foreign Advisor title through `HzTapestry.civicColumns`), per civic
  name, pedia (113-142 words), strategy (1-2 sentences, no digits).
- `art_IA.tsv` - 11 icon requests `hz_civic_<name>`.

## What I made (as generated; columns on the new grid)

| # | Type | name | era | technology (col) | upkeep | AI w | effects |
|---|---|---|---|---|---|---|---|
| 0 | CIVIC_HZ_KIN_BAND | Kin Band | default | NONE | - | - | none (no tag at all) |
| 1 | CIVIC_HZ_MATRILINEAL_CLANS | Matrilineal Clans | Ancient | TECH_MATRIARCHY (29) | LOW | - | growth 5, health +1; anarchy 1 |
| 2 | CIVIC_HZ_PATRILINEAL_CLANS | Patrilineal Clans | Ancient | TECH_PATRIARCHY (30) | LOW | - | growth 5, great people +5; anarchy 1 |
| 3 | CIVIC_HZ_FILIAL_DUTY | Filial Duty | Classical | TECH_PHILOSOPHY (41) | LOW | - | growth 5, health +1, happy +1, GP +5, culture +1 percent; Birthing House +1 happy |
| 4 | CIVIC_HZ_MARRIAGE_BY_CONSENT | Marriage by Consent | Medieval | TECH_THEOLOGY (48) | MEDIUM | 4 | growth 8, health +1, happy +1, GP +5, culture +2; Birthing House, Foundling Wheel +1 happy |
| 5 | CIVIC_HZ_COMPANIONATE_MARRIAGE | Companionate Marriage | Renaissance | TECH_ENLIGHTENMENT (69) | MEDIUM | 4 | growth 8, health +1, happy +2, GP +10, culture +3; Birthing House, Foundling Wheel, Orphanage +1 happy |
| 6 | CIVIC_HZ_PROTECTED_CHILDHOOD | Protected Childhood | Industrial | FALLBACK TECH_HZ_PEDAGOGY (81) for TECH_HZ_CHILD_PROTECTION | MEDIUM | 4 | growth 10, health +2, happy +2, GP +10, research +2, culture +3; Kindergarten, Orphanage, Juvenile Court +1 happy |
| 7 | CIVIC_HZ_PLANNED_FAMILIES | Planned Families | Atomic | FALLBACK TECH_COUNTERCULTURE (107) for TECH_HZ_FAMILY_PLANNING | MEDIUM | 5 | growth 10, health +2, happy +2, GP +15, gold +2, research +3, culture +3; Family Planning Clinic, Day Care Center, Kindergarten +1 happy |
| 8 | CIVIC_HZ_BEANPOLE_FAMILIES | Beanpole Families | Information | FALLBACK TECH_MOLECULAR_MEDICINE (127) for TECH_HZ_GERONTOLOGY | MEDIUM | 5 | growth 12, health +3, happy +3, GP +15, gold +2, research +4, culture +4; Geriatric Ward, Retirement Home, Day Care Center +1 happy |
| 9 | CIVIC_HZ_HABITAT_NATALISM | Habitat Natalism | Nanotech | FALLBACK TECH_HZ_SPIN_GRAVITY (144) for TECH_HZ_SPACEBORN_CHILDHOOD | MEDIUM | 5 | growth 15, health +3, happy +3, GP +20, gold +2, research +5, culture +4; Spin Nursery +2, Spaceborn Creche +1, Retirement Home +1 happy |
| 10 | CIVIC_HZ_GENERATIONAL_KINSHIP | Generational Kinship | Stellar | TECH_HZ_WORLDSHIP_SOCIETIES (171) | MEDIUM | 6 | growth 15, health +3, happy +4, GP +25, gold +3, research +6, culture +5, percent anger -5; Spin Nursery +2, Spaceborn Creche +1, Geriatric Ward +1 happy |

"growth N" = `iPopulationgrowthratepercentage -N` (food to grow N percent less; multiplied across sources, CvPlayer.cpp
26753-26756, never reaches -100). Anarchy: Family 0, the two Ancient clans 1 (DECISIONS_R11 6.2). No yields, no
maintenance lines, no property lines (nothing the AI cannot see). Counts by era: default 1, Ancient 2, Classical 1,
Medieval 1, Renaissance 1, Industrial 1, Atomic 1, Information 1, Nanotech 1, Stellar 1 (no Transhuman civic, as planned).

## Deviations from the plan (each is in the generator's comments)

1. **Filial Duty: TECH_CONFUCIANISM -> TECH_PHILOSOPHY.** The plan's technology is a religion-founding technology with
   `bGlobal 1`; `CvPlayer::canResearch` (CvPlayer.cpp 8365) closes a global technology to every team once ANY team
   knows it, so only one civilization in the world could ever adopt the civic. Philosophy: same new-grid column (41),
   Classical, not global; the pedia's Confucius fits it. verify_ia now refuses any bGlobal technology.
2. **Patrilineal Clans: production +2 percent -> great people +5** (precedent: round 7's Council of Elders, GP +5,
   Prehistoric). With a yield line that no later Family civic has, the Ancient sidegrade out-rated EVERY later rung
   wherever happiness is not short (my AI estimate, "spare" columns) - the opposite of the ladder rule. The pair stays
   a sidegrade (health vs great people); the planner's idea "a little more work from the household" is lost.
3. **Filial Duty: + culture 1 percent** - without it Filial Duty only ties Patrilineal Clans where happiness is not short.
4. **Upkeep: HIGH -> MEDIUM** for the four Atomic-Stellar civics, and **AI weights 4 / 4 / 4 / 5 / 5 / 5 / 6** from
   the Medieval civic on (plan: 1 / 1 / 1 / 2 from the Atomic era). Reason: DECISIONS_R11 14 (a later rung must win for
   16 AND 160 cities). With the plan's upkeep a 160-city AI with happiness to spare rated every MEDIUM / HIGH rung below
   the LOW ones and the HIGH rungs below the empty default (HIGH upkeep at 160 x 68 citizens ~ 2,160 rating points,
   more than the 10-per-city weight cap can repay). With MEDIUM + the weights the ladder holds in all six cases
   (era-typical empire, 16 cities, 160 cities; at the happiness cap and with happiness to spare) - `verify_ia.py`
   checks exactly that. validate_r11 wants weights of 2-10, hence no weight 1.
5. Building lines are mine (the plan named five live buildings): cumulative up to three per civic, live buildings of
   the era plus the Cradle's (RD) staged buildings that RD's notes offer to IA. Total building happiness never falls
   along the ladder (1, 2, 3, 3, 3, 3, 4, 4).

## The ladder (house rule; verify_ia "LADDER")

For every civic and every civic of an EARLIER era: no line is worse (growth, health, happiness, great people, gold,
research, culture, espionage, calm, total building happiness, yields) and at least one is better; and the AI estimate
(arithmetic on `CvPlayerAI::AI_civicValue` terms, `verify_ia.ai_estimate`: 6 + weight per city, -0.8 x upkeep by the
engine formula, GP x C / 10, commerce x C / 3 x weight, growth 0.4 x |GR| x (2 x era + 3) flat (13582-13629, 20 turns
to grow), a face 8 / a health 4 per city at the cap, building happiness for half the cities) is strictly higher in all
six cases. Same-era pairs (the two clans) are sidegrades: health vs great people, anarchy 1 against flip-flopping.
Estimates for the era-typical empire, at the cap / with happiness to spare: Matrilineal 67 / 43, Patrilineal 46 / 46,
Filial 190 / 62, Marriage 322 / 122, Companionate 534 / 150, Protected 739 / 199, Planned 919 / 271, Beanpole
1,274 / 314, Natalism 1,520 / 376, Generational 2,642 / 458. Arithmetic, not a game run: the bench's
`CyPlayer.AI_civicValue` is the real test (ENGINE_FACTS_R7_CIVIC (d) G5).

Against the era's live civics (`compare_IA.md`): every line sits inside the whitelist's sane range, but the Family
civics stack several people-lines, so from the Industrial era on their health / happiness are one above the best
single live civic of the era (Industrial H +2 / HE +2 vs live +1 / +1; Information H +3 / HE +3 vs +2 / +2). That is the
category's design (the planner's "levers are people"); a reviewer who wants it flatter should cut health first.

## Buildings named (verify_ia checks: live or staged, available by the end of the civic's era, not obsolete before it ends)

| building | source | technology | obsolete | used by |
|---|---|---|---|---|
| BUILDING_HZ_BIRTHING_HOUSE | staged RD | TECH_HZ_MIDWIFERY (plan 43, Classical) | never | Filial, Marriage, Companionate |
| BUILDING_HZ_FOUNDLING_WHEEL | staged RD | TECH_HZ_FOUNDLING_HOSPITALS (plan 55, Medieval) | never | Marriage, Companionate |
| BUILDING_ORPHANAGE | core | Civil Service (48) | Cultural Evolution (173) | Companionate, Protected |
| BUILDING_HZ_KINDERGARTEN | round 7 | Pedagogy (81) | Holographics (141) | Protected, Planned |
| BUILDING_HZ_JUVENILE_COURT | staged RD | TECH_HZ_CHILD_PROTECTION (draft, Industrial) | never | Protected |
| BUILDING_DAY_CARE_CENTER | core | Women's Suffrage (85) | Cultural Evolution (173) | Planned, Beanpole |
| BUILDING_HZ_FAMILY_PLANNING_CLINIC | staged RD | TECH_HZ_FAMILY_PLANNING (draft, Atomic) | never | Planned |
| BUILDING_RETIREMENT_HOME | core | Modern Health Care (105) | Cultural Evolution (173) | Beanpole, Natalism |
| BUILDING_HZ_GERIATRIC_WARD | staged RD | TECH_HZ_GERONTOLOGY (draft, Information) | never | Beanpole, Generational |
| BUILDING_HZ_SPIN_NURSERY | round 7 (TO), orbital | Spin Gravity (144) | never | Natalism (+2), Generational (+2) |
| BUILDING_HZ_SPACEBORN_CRECHE | staged RD, orbital | TECH_HZ_SPACEBORN_CHILDHOOD (draft, Nanotech) | never | Natalism, Generational |

The Stellar civic drops the Retirement Home (obsolete at column 173, inside the Stellar era). **IA names six RD Types**
(R11-F4, accepted by DECISIONS_R11 14): IA and RD must be installed and removed together. `gen_ia.py` drops an RD name
that is no longer staged (prints `RD-PENDING`; switch `USE_RD`), so the XML never names an unknown Type; the civics
reviewer re-checks the names after RD's review. If RD's Spin Nursery re-home lands, nothing changes here (same Type).

## What an old save receives

Kin Band in every slot of the new category (repair in `CvPlayer::read`, ENGINE_FACTS_R7_CIVIC 6c): no effect, no upkeep,
so the recalculation popup changes nothing. Nothing else opens in the player's Ancient game until Matriarchy (29) /
Patriarchy (30) - both after the cut-off 24. One "new civic" popup per technology: the clans share Matriarchy /
Patriarchy with the live Power civics, so only one of the two is announced (cosmetic, CvTeam.cpp 5576-5590).

## AI notes

No line is invisible to the AI (no properties, no other-area maintenance). Happiness / health lines count only where
cities need them, so in a happy empire the category is carried by growth, great people, commerce and the weights.
Small AIs take a clan at once (flat growth line) - intended by the plan. Anarchy 0 from the Classical era on and every
rung strictly better: an AI climbs and has no reason to step back (no near-equal pairs after the clans). Bench test:
`AI_civicValue` of each Family civic for a small AI and for the 160-city save copy (G5), and that the AIs adopt them.

## Texts and sources

Pedias 90-150 words (113-142), told as history with the real places; living traditions (Minangkabau, Akan,
Haudenosaunee, Confucian and Islamic law, family-planning debates incl. faiths that teach against contraception and the
coercive campaigns of India 1976 and China 1980-2015) are described evenly, without judgement. Sources and verdicts of
every claim: `_work\factcheck_IA.md` (three page-fetch passes; reports `content\r11\research\factfetch\fetch_042`,
`fetch_047`, `fetch_054`). Plan claims I could NOT verify and therefore left out: the al-Bukhari hadith wording,
Bengtson / Rosenthal / Burton 1990 as coiners of "beanpole family", mouse embryos on the ISS (2021-23), Smith's
14,000-44,000, Moore 2003 "kin-based colonisation". Two textbook statements stand unfetched (reviewer may confirm): the
Roman name of the gens from the father, and "novus homo" for the first of a family to reach the consulship; also
Aeneas / Anchises and Exodus 20:12 (quoted from the King James text). Single-summary [S] items are marked in the
fact-check table.

## Doubts / for the coordinator

1. The four fallbacks: when the plan places Child Protection, Family Planning, Gerontology, Spaceborn Childhood, re-run
   the generator; if one lands outside its era the verifier says so (then keep the fallback by removing the plan
   technology from the row, or move the civic).
2. Deviations 1-4 above (Confucianism is bGlobal - the plan's row cannot stand; Patrilineal's line; upkeep / weights)
   need the coordinator's nod; all are one-line changes in the generator if overruled.
3. TECH_CONFUCIANISM may be the home of other round-11 content too (the civics plan used it once; other batches should
   check `bGlobal` before putting anything everyone should reach on a religion technology).

## Ideas for other batches

- Stories (EB, the Cradle's era slots): the Hadza berry-season camps; the 1549 Prayer Book's "mutual society, help and
  comfort"; Ellen Key's "century of the child" (1900).
- JB (projects): "Declaration of the Rights of the Child" (1924) as a world project (RD suggested the same).
- Validator idea (tools): refuse a `bGlobal` technology as the main technology of any non-religious content.
