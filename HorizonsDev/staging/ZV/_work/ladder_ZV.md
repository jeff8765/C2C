# Batch ZV ladder test (round-11 method, `ladder_r14.py`)

Model: `content\r11\review\ladder_r11.py` docstring (imported unchanged). Player value = gold-per-turn units, gold / research priced at the empire's output, upkeep in real gold at Chieftain. d = against the best rung of the previous group, both rated by the empire at this rung's column. Live columns (techs_b.tsv).

## Summary (rows that involve a new rung)

- win   S16  HZ_LANGUAGE_REVITALIZATION               over HZ_PLAIN_LANGUAGE                    d player        3,474  (new rung)
- win   S16  UNIVERSAL_TRANSLATOR                     over HZ_LANGUAGE_REVITALIZATION           d player        4,807  (next live rung over the new one)
- win   L160 HZ_LANGUAGE_REVITALIZATION               over HZ_PLAIN_LANGUAGE                    d player       27,327  (new rung)
- win   L160 UNIVERSAL_TRANSLATOR                     over HZ_LANGUAGE_REVITALIZATION           d player       32,414  (next live rung over the new one)
- AI stall Language HZ_LANGUAGE_REVITALIZATION at 2 cities (best earlier HZ_MACHINE_AIDED_TRANSLATION)
- AI stall Language HZ_LANGUAGE_REVITALIZATION at 20 cities (best earlier HZ_PLAIN_LANGUAGE)
- AI stall Language HZ_LANGUAGE_REVITALIZATION at 100 cities (best earlier HZ_PLAIN_LANGUAGE)
- win   S16  HZ_MARRIED_WOMENS_PROPERTY               over HZ_COMPANIONATE_MARRIAGE             d player          233  (new rung)
- win   S16  HZ_PROTECTED_CHILDHOOD                   over HZ_MARRIED_WOMENS_PROPERTY           d player          218  (next live rung over the new one)
- win   S16  HZ_FAMILY_ALLOWANCES                     over HZ_PROTECTED_CHILDHOOD               d player           73  (new rung)
- win   S16  HZ_PLANNED_FAMILIES                      over HZ_FAMILY_ALLOWANCES                 d player          606  (next live rung over the new one)
- win   S16  HZ_PARENTAL_LEAVE                        over HZ_PLANNED_FAMILIES                  d player          532  (new rung)
- win   S16  HZ_BEANPOLE_FAMILIES                     over HZ_PARENTAL_LEAVE                    d player           64  (next live rung over the new one)
- win   S16  HZ_MULTIGENERATIONAL_HOMES               over HZ_BEANPOLE_FAMILIES                 d player          928  (new rung)
- win   S16  HZ_HABITAT_NATALISM                      over HZ_MULTIGENERATIONAL_HOMES           d player           22  (next live rung over the new one)
- win   L160 HZ_MARRIED_WOMENS_PROPERTY               over HZ_COMPANIONATE_MARRIAGE             d player        9,061  (new rung)
- win   L160 HZ_PROTECTED_CHILDHOOD                   over HZ_MARRIED_WOMENS_PROPERTY           d player        4,625  (next live rung over the new one)
- win   L160 HZ_FAMILY_ALLOWANCES                     over HZ_PROTECTED_CHILDHOOD               d player        1,310  (new rung)
- win   L160 HZ_PLANNED_FAMILIES                      over HZ_FAMILY_ALLOWANCES                 d player        7,826  (next live rung over the new one)
- win   L160 HZ_PARENTAL_LEAVE                        over HZ_PLANNED_FAMILIES                  d player        6,797  (new rung)
- win   L160 HZ_BEANPOLE_FAMILIES                     over HZ_PARENTAL_LEAVE                    d player          583  (next live rung over the new one)
- win   L160 HZ_MULTIGENERATIONAL_HOMES               over HZ_BEANPOLE_FAMILIES                 d player        6,612  (new rung)
- win   L160 HZ_HABITAT_NATALISM                      over HZ_MULTIGENERATIONAL_HOMES           d player           65  (next live rung over the new one)
- win   S16  HZ_IMPROVEMENT_COMMISSIONS               over HZ_GRAND_MANNER                      d player          223  (new rung)
- win   S16  HZ_GRAND_BOULEVARDS                      over HZ_IMPROVEMENT_COMMISSIONS           d player          124  (next live rung over the new one)
- win   S16  HZ_FUNCTIONAL_CITY                       over HZ_GRAND_BOULEVARDS                  d player          310  (new rung)
- win   S16  HZ_TOWN_AND_COUNTRY_PLANNING             over HZ_FUNCTIONAL_CITY                   d player          607  (next live rung over the new one)
- win   S16  HZ_TRANSIT_ORIENTED_DEVELOPMENT          over HZ_TOWN_AND_COUNTRY_PLANNING         d player          192  (new rung)
- win   S16  HZ_COMPACT_CITY                          over HZ_TRANSIT_ORIENTED_DEVELOPMENT      d player           24  (next live rung over the new one)
- win   S16  HZ_TORUS_PLANNING                        over HZ_HABITAT_ZONING                    d player          187  (new rung)
- win   S16  HZ_HABITAT_CLUSTERS                      over HZ_TORUS_PLANNING                    d player          907  (next live rung over the new one)
- win   L160 HZ_IMPROVEMENT_COMMISSIONS               over HZ_GRAND_MANNER                      d player        7,176  (new rung)
- win   L160 HZ_GRAND_BOULEVARDS                      over HZ_IMPROVEMENT_COMMISSIONS           d player          694  (next live rung over the new one)
- win   L160 HZ_FUNCTIONAL_CITY                       over HZ_GRAND_BOULEVARDS                  d player        6,760  (new rung)
- win   L160 HZ_TOWN_AND_COUNTRY_PLANNING             over HZ_FUNCTIONAL_CITY                   d player        7,957  (next live rung over the new one)
- win   L160 HZ_TRANSIT_ORIENTED_DEVELOPMENT          over HZ_TOWN_AND_COUNTRY_PLANNING         d player        1,377  (new rung)
- win   L160 HZ_COMPACT_CITY                          over HZ_TRANSIT_ORIENTED_DEVELOPMENT      d player          260  (next live rung over the new one)
- win   L160 HZ_TORUS_PLANNING                        over HZ_HABITAT_ZONING                    d player        1,777  (new rung)
- win   L160 HZ_HABITAT_CLUSTERS                      over HZ_TORUS_PLANNING                    d player        7,420  (next live rung over the new one)
- win   S16  HZ_CORPS_SYSTEM                          over HZ_DRILL_AND_VOLLEY                  d player            7  (new rung)
- win   S16  HZ_MISSION_COMMAND                       over HZ_CORPS_SYSTEM                      d player            6  (next live rung over the new one)
- win   S16  HZ_FLEXIBLE_RESPONSE                     over HZ_DEEP_OPERATIONS                   d player            1  (new rung)
- win   S16  HZ_AIRLAND_BATTLE                        over HZ_FLEXIBLE_RESPONSE                 d player            0  (new rung)
- win   S16  HZ_NETWORKED_FORCES                      over HZ_AIRLAND_BATTLE                    d player            2  (next live rung over the new one)
- win   S16  HZ_MULTI_DOMAIN_OPERATIONS               over HZ_SPACE_CONTROL                     d player           17  (new rung)
- win   S16  HZ_DETERRENCE_BY_DENIAL                  over HZ_MULTI_DOMAIN_OPERATIONS           d player           25  (next live rung over the new one)
- win   L160 HZ_CORPS_SYSTEM                          over HZ_DRILL_AND_VOLLEY                  d player            7  (new rung)
- win   L160 HZ_MISSION_COMMAND                       over HZ_CORPS_SYSTEM                      d player           20  (next live rung over the new one)
- win   L160 HZ_FLEXIBLE_RESPONSE                     over HZ_DEEP_OPERATIONS                   d player            6  (new rung)
- win   L160 HZ_AIRLAND_BATTLE                        over HZ_FLEXIBLE_RESPONSE                 d player            9  (new rung)
- win   L160 HZ_NETWORKED_FORCES                      over HZ_AIRLAND_BATTLE                    d player           14  (next live rung over the new one)
- win   L160 HZ_MULTI_DOMAIN_OPERATIONS               over HZ_SPACE_CONTROL                     d player           25  (new rung)
- win   L160 HZ_DETERRENCE_BY_DENIAL                  over HZ_MULTI_DOMAIN_OPERATIONS           d player           37  (next live rung over the new one)

## Language

### Language - S16

| rung | col | era | upkeep | gold/turn | player value | d player | AI value | d AI | verdict | lines |
|---|---|---|---|---|---|---|---|---|---|---|
| NONVERBAL | 0 | PREH | - | 0 | -140 |  | -44 |  | start | HE -1 |
| NATIVE_LANGUAGE | 1 | PREH | - | 0 | 44 | 184 | 180 | 224 | WIN | C 6/6/1/0 |
| TRADE_LANGUAGE | 25 | ANCI | LOW | 3 | 138 | 65 | 256 | 76 | WIN | C 13/13/3/0, DM +5, CM +5 |
| INTERPRETERS | 29 | ANCI | LOW | 3 | 309 | 101 | 337 | 80 | WIN | C 19/19/4/1, DM +5, CM +7 |
| HZ_SACRED_LANGUAGE | 40 | CLAS | LOW | 7 | 960 | 288 | 528 | 198 | WIN | C 22/23/5/0 |
| HZ_VERNACULAR | 54 | MEDI | LOW | 9 | 2,183 | 245 | 461 | -64 | WIN | C 25/26/5/0, GP +5, H +1, aiw -7 |
| HZ_STANDARD_TONGUE | 69 | RENA | MED | 23 | 3,840 | 293 | 500 | 42 | WIN | C 28/29/5/0, CM -5, BH 1 |
| HZ_LANGUAGE_ACADEMIES | 70 | RENA | MED | 23 | 4,471 | 388 | 506 | 7 | WIN | C 31/32/6/0, DM -10 |
| CODIFIED | 88 | INDU | HIGH | 54 | 9,460 | 775 | 478 | -20 | WIN | C 34/35/5/0 |
| HZ_AUXILIARY_LANGUAGE | 94 | INDU | HIGH | 54 | 12,040 | 1,068 | 585 | 106 | WIN | C 38/38/6/0, DM -10, FTR +10, BH 1 |
| WORLD_LANGUAGE | 103 | ATOM | HIGH | 68 | 16,284 | 2,170 | 585 | 22 | WIN | C 44/44/7/-2 |
| HZ_MULTILINGUALISM | 109 | ATOM | MED | 34 | 21,363 | 1,609 | 631 | 46 | WIN | C 47/47/8/0, H +2, CM +5, FTR +15, aiw -17 |
| HZ_MACHINE_AIDED_TRANSLATION | 116 | ATOM | MED | 34 | 29,410 | 1,702 | 888 | 258 | WIN | C 50/50/8/0, H +1, FTR +15, BH 1 |
| HZ_PLAIN_LANGUAGE | 127 | INFO | MED | 42 | 34,516 | 1,917 | 886 | 10 | WIN | C 53/53/0/0, H +1, CM -10 |
| **NEW** HZ_LANGUAGE_REVITALIZATION | 137 | INFO | EXT | 161 | 53,498 | 3,474 | 740 | -146 | WIN | C 56/57/8/0, H +1 |
| UNIVERSAL_TRANSLATOR | 148 | NANO | EXT | 189 | 70,335 | 4,807 | 757 | 61 | WIN | C 61/61/10/-3, H +1 |
| TELEPATHIC | 156 | TRAN | EXT | 235 | 74,137 | 9,632 | 905 | 222 | WIN | C 70/70/15/-10, H +2 |
| HZ_HABITAT_CREOLES | 170 | STEL | EXT | 280 | 77,576 | 9,113 | 916 | 84 | WIN | C 76/80/16/-5, H +1, OAM -10, BH 2 |
| XENOSEMIOTIC | 176 | STEL | EXT | 280 | 86,671 | 9,095 | 982 | 66 | WIN | C 82/90/20/-5, GP +5, H +1, DM +5, BP 20 |

### Language - L160

| rung | col | era | upkeep | gold/turn | player value | d player | AI value | d AI | verdict | lines |
|---|---|---|---|---|---|---|---|---|---|---|
| NONVERBAL | 0 | PREH | - | 0 | -1,407 |  | -441 |  | start | HE -1 |
| NATIVE_LANGUAGE | 1 | PREH | - | 0 | 46,687 | 48,094 | 1,790 | 2,231 | WIN | C 6/6/1/0 |
| TRADE_LANGUAGE | 25 | ANCI | LOW | 418 | 100,551 | 53,864 | 1,896 | 106 | WIN | C 13/13/3/0, DM +5, CM +5 |
| INTERPRETERS | 29 | ANCI | LOW | 418 | 147,200 | 46,649 | 2,681 | 786 | WIN | C 19/19/4/1, DM +5, CM +7 |
| HZ_SACRED_LANGUAGE | 40 | CLAS | LOW | 418 | 178,631 | 31,431 | 4,761 | 2,080 | WIN | C 22/23/5/0 |
| HZ_VERNACULAR | 54 | MEDI | LOW | 418 | 202,045 | 23,414 | 4,117 | -644 | WIN | C 25/26/5/0, GP +5, H +1, aiw -7 |
| HZ_STANDARD_TONGUE | 69 | RENA | MED | 838 | 224,060 | 22,015 | 4,076 | -41 | WIN | C 28/29/5/0, CM -5, BH 1 |
| HZ_LANGUAGE_ACADEMIES | 70 | RENA | MED | 838 | 247,074 | 23,014 | 4,159 | 83 | WIN | C 31/32/6/0, DM -10 |
| CODIFIED | 88 | INDU | HIGH | 1,657 | 269,376 | 22,301 | 3,037 | -1,122 | WIN | C 34/35/5/0 |
| HZ_AUXILIARY_LANGUAGE | 94 | INDU | HIGH | 1,657 | 294,636 | 25,260 | 4,142 | 1,104 | WIN | C 38/38/6/0, DM -10, FTR +10, BH 1 |
| WORLD_LANGUAGE | 103 | ATOM | HIGH | 1,657 | 340,682 | 46,047 | 4,325 | 184 | WIN | C 44/44/7/-2 |
| HZ_MULTILINGUALISM | 109 | ATOM | MED | 838 | 367,076 | 26,394 | 5,542 | 1,217 | WIN | C 47/47/8/0, H +2, CM +5, FTR +15, aiw -17 |
| HZ_MACHINE_AIDED_TRANSLATION | 116 | ATOM | MED | 838 | 389,881 | 22,805 | 8,153 | 2,610 | WIN | C 50/50/8/0, H +1, FTR +15, BH 1 |
| HZ_PLAIN_LANGUAGE | 127 | INFO | MED | 838 | 412,946 | 23,065 | 8,286 | 133 | WIN | C 53/53/0/0, H +1, CM -10 |
| **NEW** HZ_LANGUAGE_REVITALIZATION | 137 | INFO | EXT | 3,276 | 440,273 | 27,327 | 4,799 | -3,486 | WIN | C 56/57/8/0, H +1 |
| UNIVERSAL_TRANSLATOR | 148 | NANO | EXT | 3,276 | 472,687 | 32,414 | 5,414 | 614 | WIN | C 61/61/10/-3, H +1 |
| TELEPATHIC | 156 | TRAN | EXT | 3,276 | 543,717 | 71,030 | 7,649 | 2,235 | WIN | C 70/70/15/-10, H +2 |
| HZ_HABITAT_CREOLES | 170 | STEL | EXT | 3,276 | 616,101 | 72,384 | 8,492 | 843 | WIN | C 76/80/16/-5, H +1, OAM -10, BH 2 |
| XENOSEMIOTIC | 176 | STEL | EXT | 3,276 | 688,204 | 72,103 | 9,054 | 562 | WIN | C 82/90/20/-5, GP +5, H +1, DM +5, BP 20 |

### Language - AI view: 2 / 20 / 100-city AIs of the rung's era

| rung | 2 | 20 | 100 |
|---|---|---|---|
| NONVERBAL | -5 | -55 | -274 |
| NATIVE_LANGUAGE | 25 | 225 | 1,113 |
| TRADE_LANGUAGE | 38 | 314 | 1,533 |
| INTERPRETERS | 49 | 414 | 2,022 |
| HZ_SACRED_LANGUAGE | 67 | 660 | 3,293 |
| HZ_VERNACULAR | 59 STALL (< HZ_SACRED_LANGUAGE) | 577 STALL (< HZ_SACRED_LANGUAGE) | 2,876 STALL (< HZ_SACRED_LANGUAGE) |
| HZ_STANDARD_TONGUE | 64 STALL (< HZ_SACRED_LANGUAGE) | 625 STALL (< HZ_SACRED_LANGUAGE) | 3,121 STALL (< HZ_SACRED_LANGUAGE) |
| HZ_LANGUAGE_ACADEMIES | 63 STALL (< HZ_SACRED_LANGUAGE) | 634 STALL (< HZ_SACRED_LANGUAGE) | 3,171 STALL (< HZ_SACRED_LANGUAGE) |
| CODIFIED | 63 STALL (< HZ_SACRED_LANGUAGE) | 598 STALL (< HZ_SACRED_LANGUAGE) | 2,972 STALL (< HZ_SACRED_LANGUAGE) |
| HZ_AUXILIARY_LANGUAGE | 75 | 732 | 3,656 |
| WORLD_LANGUAGE | 76 | 730 | 3,634 |
| HZ_MULTILINGUALISM | 82 | 787 | 3,918 |
| HZ_MACHINE_AIDED_TRANSLATION | 113 | 1,110 | 5,538 |
| HZ_PLAIN_LANGUAGE | 111 STALL (< HZ_MACHINE_AIDED_TRANSLATION) | 1,109 | 5,550 |
| **NEW** HZ_LANGUAGE_REVITALIZATION | 98 STALL (< HZ_MACHINE_AIDED_TRANSLATION) | 924 STALL (< HZ_PLAIN_LANGUAGE) | 4,598 STALL (< HZ_PLAIN_LANGUAGE) |
| UNIVERSAL_TRANSLATOR | 100 STALL (< HZ_MACHINE_AIDED_TRANSLATION) | 944 STALL (< HZ_PLAIN_LANGUAGE) | 4,703 STALL (< HZ_PLAIN_LANGUAGE) |
| TELEPATHIC | 119 | 1,130 | 5,631 |
| HZ_HABITAT_CREOLES | 120 | 1,143 | 5,693 |
| XENOSEMIOTIC | 138 | 1,219 | 6,027 |

## Family

### Family - S16

| rung | col | era | upkeep | gold/turn | player value | d player | AI value | d AI | verdict | lines |
|---|---|---|---|---|---|---|---|---|---|---|
| HZ_KIN_BAND | 0 | PREH | - | 0 | 0 |  | 96 |  | start |  |
| HZ_MATRILINEAL_CLANS | 29 | ANCI | LOW | 3 | 86 | 86 | 179 | 83 | WIN | HE +1, GR -5 |
| HZ_PATRILINEAL_CLANS | 30 | ANCI | LOW | 3 | 15 | 15 | 108 | 12 | WIN | GP +5, GR -5 |
| HZ_FILIAL_DUTY | 41 | CLAS | LOW | 7 | 263 | 178 | 354 | 178 | WIN | C 0/0/1/0, GP +5, H +1, HE +1, GR -5, BH 1 |
| HZ_MARRIAGE_BY_CONSENT | 48 | MEDI | LOW | 9 | 309 | 44 | 464 | 108 | WIN | C 0/0/2/0, GP +5, H +1, HE +1, GR -8, aiw +4, BH 2 |
| HZ_COMPANIONATE_MARRIAGE | 69 | RENA | LOW | 11 | 419 | 106 | 572 | 106 | WIN | C 0/0/3/0, GP +10, H +2, HE +1, GR -8, aiw +4, BH 3 |
| **NEW** HZ_MARRIED_WOMENS_PROPERTY | 80 | INDU | LOW | 13 | 657 | 233 | 599 | 24 | WIN | C 2/1/3/0, GP +10, H +2, HE +1, GR -9, aiw +4, BH 3 |
| HZ_PROTECTED_CHILDHOOD | 95 | INDU | LOW | 13 | 1,023 | 218 | 668 | 70 | WIN | C 0/2/3/0, GP +10, H +2, HE +2, GR -10, aiw +4, BH 3 |
| **NEW** HZ_FAMILY_ALLOWANCES | 104 | ATOM | LOW | 17 | 1,205 | 73 | 695 | 25 | WIN | C 1/2/3/0, GP +12, H +2, HE +2, GR -10, aiw +5, BH 3 |
| HZ_PLANNED_FAMILIES | 119 | ATOM | LOW | 17 | 2,207 | 606 | 713 | 18 | WIN | C 2/3/3/0, GP +15, H +2, HE +2, GR -10, aiw +5, BH 3 |
| **NEW** HZ_PARENTAL_LEAVE | 124 | INFO | LOW | 21 | 2,757 | 532 | 759 | 44 | WIN | C 2/4/3/0, GP +15, H +3, HE +2, GR -11, aiw +5, BH 3 |
| HZ_BEANPOLE_FAMILIES | 137 | INFO | LOW | 21 | 4,042 | 64 | 823 | 64 | WIN | C 2/4/4/0, GP +15, H +3, HE +3, GR -12, aiw +5, BH 3 |
| **NEW** HZ_MULTIGENERATIONAL_HOMES | 144 | NANO | LOW | 24 | 5,571 | 928 | 853 | 26 | WIN | C 2/5/4/0, GP +17, H +3, HE +3, GR -13, aiw +5, BH 4 |
| HZ_HABITAT_NATALISM | 166 | TRAN | LOW | 30 | 5,440 | 22 | 876 | 22 | WIN | C 2/5/4/0, GP +20, H +3, HE +3, GR -15, aiw +5, BH 4 |
| HZ_GENERATIONAL_KINSHIP | 169 | STEL | LOW | 36 | 6,071 | 988 | 917 | 39 | WIN | C 3/6/5/0, GP +25, H +4, HE +3, ANG -5, GR -15, aiw +6, BH 4 |

### Family - L160

| rung | col | era | upkeep | gold/turn | player value | d player | AI value | d AI | verdict | lines |
|---|---|---|---|---|---|---|---|---|---|---|
| HZ_KIN_BAND | 0 | PREH | - | 0 | 0 |  | 966 |  | start |  |
| HZ_MATRILINEAL_CLANS | 29 | ANCI | LOW | 418 | 384 | 384 | 1,099 | 133 | WIN | HE +1, GR -5 |
| HZ_PATRILINEAL_CLANS | 30 | ANCI | LOW | 418 | -328 | -328 | 387 | -579 | n/a (vs default) | GP +5, GR -5 |
| HZ_FILIAL_DUTY | 41 | CLAS | LOW | 418 | 2,175 | 1,787 | 2,890 | 1,787 | WIN | C 0/0/1/0, GP +5, H +1, HE +1, GR -5, BH 1 |
| HZ_MARRIAGE_BY_CONSENT | 48 | MEDI | LOW | 418 | 2,520 | 341 | 3,878 | 985 | WIN | C 0/0/2/0, GP +5, H +1, HE +1, GR -8, aiw +4, BH 2 |
| HZ_COMPANIONATE_MARRIAGE | 69 | RENA | LOW | 418 | 3,589 | 1,063 | 4,947 | 1,063 | WIN | C 0/0/3/0, GP +10, H +2, HE +1, GR -8, aiw +4, BH 3 |
| **NEW** HZ_MARRIED_WOMENS_PROPERTY | 80 | INDU | LOW | 418 | 12,657 | 9,061 | 5,147 | 193 | WIN | C 2/1/3/0, GP +10, H +2, HE +1, GR -9, aiw +4, BH 3 |
| HZ_PROTECTED_CHILDHOOD | 95 | INDU | LOW | 418 | 17,282 | 4,625 | 5,801 | 655 | WIN | C 0/2/3/0, GP +10, H +2, HE +2, GR -10, aiw +4, BH 3 |
| **NEW** HZ_FAMILY_ALLOWANCES | 104 | ATOM | LOW | 418 | 18,600 | 1,310 | 6,056 | 247 | WIN | C 1/2/3/0, GP +12, H +2, HE +2, GR -10, aiw +5, BH 3 |
| HZ_PLANNED_FAMILIES | 119 | ATOM | LOW | 418 | 26,427 | 7,826 | 6,239 | 182 | WIN | C 2/3/3/0, GP +15, H +2, HE +2, GR -10, aiw +5, BH 3 |
| **NEW** HZ_PARENTAL_LEAVE | 124 | INFO | LOW | 418 | 33,231 | 6,797 | 6,624 | 377 | WIN | C 2/4/3/0, GP +15, H +3, HE +2, GR -11, aiw +5, BH 3 |
| HZ_BEANPOLE_FAMILIES | 137 | INFO | LOW | 418 | 33,814 | 583 | 7,207 | 583 | WIN | C 2/4/4/0, GP +15, H +3, HE +3, GR -12, aiw +5, BH 3 |
| **NEW** HZ_MULTIGENERATIONAL_HOMES | 144 | NANO | LOW | 418 | 40,436 | 6,612 | 7,409 | 193 | WIN | C 2/5/4/0, GP +17, H +3, HE +3, GR -13, aiw +5, BH 4 |
| HZ_HABITAT_NATALISM | 166 | TRAN | LOW | 418 | 40,512 | 65 | 7,485 | 65 | WIN | C 2/5/4/0, GP +20, H +3, HE +3, GR -15, aiw +5, BH 4 |
| HZ_GENERATIONAL_KINSHIP | 169 | STEL | LOW | 418 | 48,398 | 7,875 | 7,889 | 392 | WIN | C 3/6/5/0, GP +25, H +4, HE +3, ANG -5, GR -15, aiw +6, BH 4 |

### Family - AI view: 2 / 20 / 100-city AIs of the rung's era

| rung | 2 | 20 | 100 |
|---|---|---|---|
| HZ_KIN_BAND | 12 | 120 | 600 |
| HZ_MATRILINEAL_CLANS | 31 | 217 | 1,039 |
| HZ_PATRILINEAL_CLANS | 22 | 129 | 597 STALL (< HZ_KIN_BAND) |
| HZ_FILIAL_DUTY | 57 | 440 | 2,136 |
| HZ_MARRIAGE_BY_CONSENT | 84 | 573 | 2,738 |
| HZ_COMPANIONATE_MARRIAGE | 104 | 706 | 3,381 |
| **NEW** HZ_MARRIED_WOMENS_PROPERTY | 117 | 737 | 3,486 |
| HZ_PROTECTED_CHILDHOOD | 130 | 823 | 3,895 |
| **NEW** HZ_FAMILY_ALLOWANCES | 141 | 854 | 4,022 |
| HZ_PLANNED_FAMILIES | 143 | 876 | 4,135 |
| **NEW** HZ_PARENTAL_LEAVE | 162 | 931 | 4,346 |
| HZ_BEANPOLE_FAMILIES | 176 | 1,009 | 4,710 |
| **NEW** HZ_MULTIGENERATIONAL_HOMES | 195 | 1,042 | 4,808 |
| HZ_HABITAT_NATALISM | 221 | 1,064 | 4,808 |
| HZ_GENERATIONAL_KINSHIP | 237 | 1,114 | 5,006 |

## Urbanism

### Urbanism - S16

| rung | col | era | upkeep | gold/turn | player value | d player | AI value | d AI | verdict | lines |
|---|---|---|---|---|---|---|---|---|---|---|
| HZ_ORGANIC_GROWTH | 0 | PREH | - | 0 | 0 |  | 96 |  | start |  |
| HZ_TEMPLE_CITIES | 33 | ANCI | LOW | 3 | 74 | 74 | 152 | 56 | WIN | C 0/0/2/0, Y 1/1/1, CM -5 |
| HZ_HIPPODAMIAN_PLAN | 38 | CLAS | LOW | 7 | 202 | 126 | 251 | 105 | WIN | C 0/0/2/0, Y 1/2/2, HE +1, CM -5 |
| HZ_CHARTERED_TOWNS | 59 | MEDI | MED | 18 | 397 | 60 | 277 | 28 | WIN | C 2/0/2/0, Y 2/2/2, HE +1, CM -10 |
| HZ_GRAND_MANNER | 64 | RENA | MED | 23 | 540 | 127 | 298 | 29 | WIN | C 2/0/3/0, Y 2/3/3, HE +1, CM -10 |
| **NEW** HZ_IMPROVEMENT_COMMISSIONS | 76 | RENA | MED | 23 | 1,037 | 223 | 374 | 75 | WIN | C 2/1/3/0, Y 2/3/3, HE +2, CM -10 |
| HZ_GRAND_BOULEVARDS | 90 | INDU | HIGH | 54 | 1,579 | 124 | 506 | 140 | WIN | C 2/1/3/0, Y 2/4/3, H +1, HE +2, CM -10, aiw +2 |
| **NEW** HZ_FUNCTIONAL_CITY | 101 | ATOM | HIGH | 68 | 2,116 | 310 | 500 | 16 | WIN | C 2/2/3/0, Y 2/5/3, H +1, HE +2, DM -5, CM -10, aiw +1 |
| HZ_TOWN_AND_COUNTRY_PLANNING | 117 | ATOM | HIGH | 68 | 3,930 | 607 | 511 | 11 | WIN | C 2/2/3/0, Y 3/4/4, H +1, HE +2, DM -5, CM -15 |
| **NEW** HZ_TRANSIT_ORIENTED_DEVELOPMENT | 123 | INFO | HIGH | 82 | 4,079 | 192 | 580 | 91 | WIN | C 3/2/3/0, Y 3/4/4, H +1, HE +2, LCH +1, DM -5, CM -15 |
| HZ_COMPACT_CITY | 132 | INFO | HIGH | 82 | 5,095 | 24 | 604 | 24 | WIN | C 3/2/3/0, Y 3/5/4, H +1, HE +2, LCH +1, DM -10, CM -15 |
| HZ_HABITAT_ZONING | 144 | NANO | HIGH | 96 | 8,296 | 1,040 | 751 | 169 | WIN | C 3/3/3/0, Y 3/5/4, H +2, HE +2, ANG -5, LCH +2, DM -10, CM -15, OAM -10, aiw +2, SEC 1/0/0/0 |
| HZ_ARCOLOGICAL_PLANNING | 148 | NANO | HIGH | 96 | 9,861 | 2,281 | 795 | 214 | WIN | C 3/3/3/0, Y 3/6/5, H +2, HE +3, LCH +1, DM -10, CM -15, aiw +2, BH 2 |
| **NEW** HZ_TORUS_PLANNING | 165 | TRAN | EXT | 235 | 9,266 | 187 | 787 | 29 | WIN | C 4/3/3/0, Y 3/6/5, H +2, HE +3, ANG -5, LCH +2, DM -10, CM -15, OAM -10, aiw +7, SEC 1/1/0/0 |
| HZ_HABITAT_CLUSTERS | 168 | STEL | EXT | 280 | 9,499 | 907 | 791 | 50 | WIN | C 4/4/4/0, Y 4/8/5, H +3, HE +3, ANG -10, LCH +2, DM -10, CM -20, OAM -10, aiw +4, SEC 1/1/0/0, BH 4 |

### Urbanism - L160

| rung | col | era | upkeep | gold/turn | player value | d player | AI value | d AI | verdict | lines |
|---|---|---|---|---|---|---|---|---|---|---|
| HZ_ORGANIC_GROWTH | 0 | PREH | - | 0 | 0 |  | 966 |  | start |  |
| HZ_TEMPLE_CITIES | 33 | ANCI | LOW | 418 | 7,893 | 7,893 | 937 | -29 | WIN | C 0/0/2/0, Y 1/1/1, CM -5 |
| HZ_HIPPODAMIAN_PLAN | 38 | CLAS | LOW | 418 | 16,625 | 8,731 | 1,998 | 1,060 | WIN | C 0/0/2/0, Y 1/2/2, HE +1, CM -5 |
| HZ_CHARTERED_TOWNS | 59 | MEDI | MED | 838 | 19,101 | 2,476 | 1,774 | -224 | WIN | C 2/0/2/0, Y 2/2/2, HE +1, CM -10 |
| HZ_GRAND_MANNER | 64 | RENA | MED | 838 | 27,057 | 7,956 | 2,059 | 285 | WIN | C 2/0/3/0, Y 2/3/3, HE +1, CM -10 |
| **NEW** HZ_IMPROVEMENT_COMMISSIONS | 76 | RENA | MED | 838 | 34,233 | 7,176 | 2,816 | 757 | WIN | C 2/1/3/0, Y 2/3/3, HE +2, CM -10 |
| HZ_GRAND_BOULEVARDS | 90 | INDU | HIGH | 1,657 | 34,927 | 694 | 3,341 | 525 | WIN | C 2/1/3/0, Y 2/4/3, H +1, HE +2, CM -10, aiw +2 |
| **NEW** HZ_FUNCTIONAL_CITY | 101 | ATOM | HIGH | 1,657 | 41,687 | 6,760 | 3,520 | 179 | WIN | C 2/2/3/0, Y 2/5/3, H +1, HE +2, DM -5, CM -10, aiw +1 |
| HZ_TOWN_AND_COUNTRY_PLANNING | 117 | ATOM | HIGH | 1,657 | 49,644 | 7,957 | 3,646 | 126 | WIN | C 2/2/3/0, Y 3/4/4, H +1, HE +2, DM -5, CM -15 |
| **NEW** HZ_TRANSIT_ORIENTED_DEVELOPMENT | 123 | INFO | HIGH | 1,657 | 51,022 | 1,377 | 3,799 | 153 | WIN | C 3/2/3/0, Y 3/4/4, H +1, HE +2, LCH +1, DM -5, CM -15 |
| HZ_COMPACT_CITY | 132 | INFO | HIGH | 1,657 | 51,281 | 260 | 4,058 | 260 | WIN | C 3/2/3/0, Y 3/5/4, H +1, HE +2, LCH +1, DM -10, CM -15 |
| HZ_HABITAT_ZONING | 144 | NANO | HIGH | 1,657 | 60,162 | 8,881 | 6,842 | 2,783 | WIN | C 3/3/3/0, Y 3/5/4, H +2, HE +2, ANG -5, LCH +2, DM -10, CM -15, OAM -10, aiw +2, SEC 1/0/0/0 |
| HZ_ARCOLOGICAL_PLANNING | 148 | NANO | HIGH | 1,657 | 67,655 | 16,374 | 6,664 | 2,606 | WIN | C 3/3/3/0, Y 3/6/5, H +2, HE +3, LCH +1, DM -10, CM -15, aiw +2, BH 2 |
| **NEW** HZ_TORUS_PLANNING | 165 | TRAN | EXT | 3,276 | 69,432 | 1,777 | 7,050 | 209 | WIN | C 4/3/3/0, Y 3/6/5, H +2, HE +3, ANG -5, LCH +2, DM -10, CM -15, OAM -10, aiw +7, SEC 1/1/0/0 |
| HZ_HABITAT_CLUSTERS | 168 | STEL | EXT | 3,276 | 76,852 | 7,420 | 7,568 | 517 | WIN | C 4/4/4/0, Y 4/8/5, H +3, HE +3, ANG -10, LCH +2, DM -10, CM -20, OAM -10, aiw +4, SEC 1/1/0/0, BH 4 |

### Urbanism - AI view: 2 / 20 / 100-city AIs of the rung's era

| rung | 2 | 20 | 100 |
|---|---|---|---|
| HZ_ORGANIC_GROWTH | 12 | 120 | 600 |
| HZ_TEMPLE_CITIES | 18 | 187 | 934 |
| HZ_HIPPODAMIAN_PLAN | 31 | 315 | 1,576 |
| HZ_CHARTERED_TOWNS | 35 | 347 | 1,736 |
| HZ_GRAND_MANNER | 38 | 373 | 1,867 |
| **NEW** HZ_IMPROVEMENT_COMMISSIONS | 48 | 467 | 2,337 |
| HZ_GRAND_BOULEVARDS | 66 | 633 | 3,159 |
| **NEW** HZ_FUNCTIONAL_CITY | 63 | 626 | 3,132 |
| HZ_TOWN_AND_COUNTRY_PLANNING | 64 | 640 | 3,209 |
| **NEW** HZ_TRANSIT_ORIENTED_DEVELOPMENT | 74 | 707 | 3,203 |
| HZ_COMPACT_CITY | 76 | 738 | 3,363 |
| HZ_HABITAT_ZONING | 93 | 940 | 4,723 |
| HZ_ARCOLOGICAL_PLANNING | 99 | 989 | 4,824 |
| **NEW** HZ_TORUS_PLANNING | 99 | 985 | 4,938 |
| HZ_HABITAT_CLUSTERS | 99 | 989 | 4,964 |

## Doctrine

### Doctrine - S16

| rung | col | era | upkeep | gold/turn | player value | d player | AI value | d AI | verdict | lines |
|---|---|---|---|---|---|---|---|---|---|---|
| HZ_CUSTOMARY_WAR | 0 | PREH | - | 0 | 0 |  | 96 |  | start |  |
| HZ_HEROIC_WARFARE | 30 | ANCI | LOW | 3 | 84 | 84 | 177 | 81 | WIN | GG +10, UCP 10 |
| HZ_COMBINED_ARMS | 44 | CLAS | LOW | 7 | 93 | 13 | 184 | 13 | WIN | GG +10, XPB +10, UCP 30 |
| HZ_CHIVALRIC_WARFARE | 55 | MEDI | LOW | 9 | 134 | 43 | 225 | 43 | WIN | GG +15, XPB +10, CAPR +10, UCP 35 |
| HZ_DRILL_AND_VOLLEY | 68 | RENA | LOW | 11 | 182 | 50 | 271 | 50 | WIN | GG +20, XPB +15, CAPR +10, WW -5, UCP 35, BP 20 |
| **NEW** HZ_CORPS_SYSTEM | 79 | INDU | LOW | 13 | 187 | 7 | 275 | 7 | WIN | GG +20, XPB +15, CAPR +15, WW -5, UCP 40, BP 30 |
| HZ_MISSION_COMMAND | 91 | INDU | LOW | 13 | 193 | 6 | 280 | 6 | WIN | GG +20, XPB +20, CAPR +15, WW -10, UCP 40, BP 40 |
| HZ_DEEP_OPERATIONS | 100 | ATOM | LOW | 17 | 242 | 53 | 328 | 53 | WIN | GG +25, XPB +20, CAPR +15, WW -10, UCP 60, BP 40 |
| **NEW** HZ_FLEXIBLE_RESPONSE | 111 | ATOM | LOW | 17 | 243 | 1 | 345 | 17 | WIN | GG +25, XPB +20, CAPR +20, WW -12, aiw +1, UCP 60, BP 40 |
| **NEW** HZ_AIRLAND_BATTLE | 125 | INFO | LOW | 21 | 239 | 0 | 354 | 16 | WIN | GG +25, XPB +25, CAPR +20, WW -15, aiw +2, UCP 60, BP 38 |
| HZ_NETWORKED_FORCES | 135 | INFO | LOW | 21 | 241 | 2 | 357 | 2 | WIN | C 0/0/0/5, GG +25, XPB +25, CAPR +20, WW -15, aiw +2, UCP 60, BP 40 |
| HZ_SPACE_CONTROL | 144 | NANO | LOW | 24 | 278 | 40 | 392 | 40 | WIN | C 0/0/0/5, GG +30, XPB +30, CAPR +20, WW -15, aiw +2, UCP 60, BP 40 |
| **NEW** HZ_MULTI_DOMAIN_OPERATIONS | 150 | NANO | LOW | 24 | 295 | 17 | 408 | 17 | WIN | C 0/0/0/5, GG +32, XPB +32, CAPR +22, WW -17, aiw +2, UCP 60, BP 40 |
| HZ_DETERRENCE_BY_DENIAL | 161 | TRAN | LOW | 30 | 314 | 25 | 424 | 25 | WIN | C 0/0/0/5, GG +35, XPB +35, CAPR +25, WW -20, aiw +2, UCP 60, BP 40 |
| HZ_LIGHT_LAG_COMMAND | 170 | STEL | LOW | 36 | 328 | 20 | 435 | 20 | WIN | C 0/0/0/8, GG +35, XPB +40, CAPR +30, WW -25, aiw +2, UCP 75, BP 60 |

### Doctrine - L160

| rung | col | era | upkeep | gold/turn | player value | d player | AI value | d AI | verdict | lines |
|---|---|---|---|---|---|---|---|---|---|---|
| HZ_CUSTOMARY_WAR | 0 | PREH | - | 0 | 0 |  | 966 |  | start |  |
| HZ_HEROIC_WARFARE | 30 | ANCI | LOW | 418 | -320 | -320 | 394 | -572 | n/a (vs default) | GG +10, UCP 10 |
| HZ_COMBINED_ARMS | 44 | CLAS | LOW | 418 | -307 | 13 | 407 | 13 | WIN | GG +10, XPB +10, UCP 30 |
| HZ_CHIVALRIC_WARFARE | 55 | MEDI | LOW | 418 | -258 | 49 | 456 | 49 | WIN | GG +15, XPB +10, CAPR +10, UCP 35 |
| HZ_DRILL_AND_VOLLEY | 68 | RENA | LOW | 418 | -189 | 70 | 526 | 70 | WIN | GG +20, XPB +15, CAPR +10, WW -5, UCP 35, BP 20 |
| **NEW** HZ_CORPS_SYSTEM | 79 | INDU | LOW | 418 | -181 | 7 | 533 | 7 | WIN | GG +20, XPB +15, CAPR +15, WW -5, UCP 40, BP 30 |
| HZ_MISSION_COMMAND | 91 | INDU | LOW | 418 | -161 | 20 | 553 | 20 | WIN | GG +20, XPB +20, CAPR +15, WW -10, UCP 40, BP 40 |
| HZ_DEEP_OPERATIONS | 100 | ATOM | LOW | 418 | -103 | 59 | 612 | 59 | WIN | GG +25, XPB +20, CAPR +15, WW -10, UCP 60, BP 40 |
| **NEW** HZ_FLEXIBLE_RESPONSE | 111 | ATOM | LOW | 418 | -96 | 6 | 779 | 167 | WIN | GG +25, XPB +20, CAPR +20, WW -12, aiw +1, UCP 60, BP 40 |
| **NEW** HZ_AIRLAND_BATTLE | 125 | INFO | LOW | 418 | -87 | 9 | 949 | 170 | WIN | GG +25, XPB +25, CAPR +20, WW -15, aiw +2, UCP 60, BP 38 |
| HZ_NETWORKED_FORCES | 135 | INFO | LOW | 418 | -73 | 14 | 963 | 14 | WIN | C 0/0/0/5, GG +25, XPB +25, CAPR +20, WW -15, aiw +2, UCP 60, BP 40 |
| HZ_SPACE_CONTROL | 144 | NANO | LOW | 418 | -28 | 45 | 1,009 | 45 | WIN | C 0/0/0/5, GG +30, XPB +30, CAPR +20, WW -15, aiw +2, UCP 60, BP 40 |
| **NEW** HZ_MULTI_DOMAIN_OPERATIONS | 150 | NANO | LOW | 418 | -3 | 25 | 1,033 | 25 | WIN | C 0/0/0/5, GG +32, XPB +32, CAPR +22, WW -17, aiw +2, UCP 60, BP 40 |
| HZ_DETERRENCE_BY_DENIAL | 161 | TRAN | LOW | 418 | 34 | 37 | 1,070 | 37 | WIN | C 0/0/0/5, GG +35, XPB +35, CAPR +25, WW -20, aiw +2, UCP 60, BP 40 |
| HZ_LIGHT_LAG_COMMAND | 170 | STEL | LOW | 418 | 76 | 42 | 1,113 | 42 | WIN | C 0/0/0/8, GG +35, XPB +40, CAPR +30, WW -25, aiw +2, UCP 75, BP 60 |

### Doctrine - AI view: 2 / 20 / 100-city AIs of the rung's era

| rung | 2 | 20 | 100 |
|---|---|---|---|
| HZ_CUSTOMARY_WAR | 12 | 120 | 600 |
| HZ_HEROIC_WARFARE | 68 | 206 | 634 |
| HZ_COMBINED_ARMS | 81 | 217 | 631 |
| HZ_CHIVALRIC_WARFARE | 110 | 262 | 662 |
| HZ_DRILL_AND_VOLLEY | 143 | 313 | 702 |
| **NEW** HZ_CORPS_SYSTEM | 149 | 316 | 686 |
| HZ_MISSION_COMMAND | 153 | 322 | 700 |
| HZ_DEEP_OPERATIONS | 192 | 373 | 725 |
| **NEW** HZ_FLEXIBLE_RESPONSE | 194 | 394 | 829 |
| **NEW** HZ_AIRLAND_BATTLE | 194 | 408 | 900 |
| HZ_NETWORKED_FORCES | 195 | 410 | 909 |
| HZ_SPACE_CONTROL | 220 | 448 | 920 |
| **NEW** HZ_MULTI_DOMAIN_OPERATIONS | 230 | 467 | 942 |
| HZ_DETERRENCE_BY_DENIAL | 243 | 485 | 918 |
| HZ_LIGHT_LAG_COMMAND | 261 | 494 | 893 |

