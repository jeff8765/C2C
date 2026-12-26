# Batch RT - the Tomb (round 11 "Grandeur", thread of death, burial and remembrance)

Author `r11-rt`, 2026-11-28. Generator `_work\gen_rt.py` (one table; every XML / tsv / json file is written from it;
machinery copied from `staging\RD\_work\gen_rd.py`), checker `_work\verify_rt.py`, fact check `_work\factcheck_RT.md`.
Run from `HZ`:

    python staging\RT\_work\gen_rt.py        prints PROVISIONAL lines for technologies the plan does not hold yet
    python staging\RT\_work\verify_rt.py     quotas, prices, values, space caps, texts, sources
    python tools\validate_r11.py staging\RT  ERRORS: 0
    python tools\names_r11.py --batch RT     0 clashes
    python tools\rehome_check_r11.py --table staging\RT\rehome_RT.tsv

STATUS 2026-11-28 (REVIEWED by r11-rev-t3 on the FINAL plan, see `_workeview_RT.md` - it overrides the tables below where they differ): Remembrance was dropped by the plan; its War Memorial, Soldiers' National Cemetery and the capstone sit on Garden Cemeteries; Terracotta Army re-home withdrawn; capstone trimmed to the rule; Jerome and Cromwell quotations replaced. Original status: complete and PROVISIONAL for four technologies. validate_r11 ERRORS 0 (10 warnings, all "not in
the plan yet"); verify_rt 0 problems; names 0 clashes.

## State of the technology plan (read this first)

`TECH_PLAN_R11.tsv` held three of the seven RT technologies when this batch was written: Mausolea (CLASSICAL, new
column 44, cost_col 40, OR Mosaic Working, required by Architecture), Catacomb Burial (CLASSICAL, 46, cost_col 40, OR
Collegia, required by Papacy), Parish Registers (RENAISSANCE, 65, cost_col 53, OR Jurisprudence, AND Printing Press,
required by Statistics). Garden Cemeteries and Remembrance (Industrial, provisional cost_col 67), Ancient DNA
(Information, 92) and Digital Afterlife (Nanotech, 105) come from the draft with PROVISIONAL prices. The spare
Palliative Care is not placed and has no content. Re-run the generator when the plan is final; no text names a
neighbouring technology (THREAD_NOTES 3), so nothing else needs to change unless a technology is dropped (the
generator then stops: move its buildings to the nearest RT technology and delete its TECHS entry).

## What I made

Three of seven technologies carry a whitelist effect: Catacomb Burial `iHealth:1`, Garden Cemeteries `iHealth:1`,
Remembrance `iHappiness:1`.

| name | Type | class | technology | effect |
|---|---|---|---|---|
| Necropolis | BUILDING_HZ_NECROPOLIS | REG | Mausolea | +1 happiness, +2 culture, tourism +2 |
| Mausoleum of Augustus | BUILDING_HZ_MAUSOLEUM_OF_AUGUSTUS | WW | Mausolea | +4 culture (doubles), +2 happiness, every Necropolis +1 happiness (player-wide), Great Artist 2, tourism 5; pop 6, river, Necropolis |
| Columbarium | BUILDING_HZ_COLUMBARIUM | REG | Catacomb Burial | +1 happiness, +1 culture, disease -5 |
| Catacomb of Callixtus | BUILDING_HZ_CATACOMB_OF_CALLIXTUS | WW | Catacomb Burial | +4 culture (doubles), +2 happiness, every Columbarium +1 happiness (player-wide), Great Prophet 2, disease -5, tourism 4; pop 6, Columbarium |
| Parish Chest | BUILDING_HZ_PARISH_CHEST | REG | Parish Registers | +2 research, +1 culture, crime -5, education +3 |
| Rural Cemetery | BUILDING_HZ_RURAL_CEMETERY | REG | Garden Cemeteries | +1 happiness, +1 health, +2 culture, disease -8, tourism +2 |
| Mount Auburn Cemetery | BUILDING_HZ_MOUNT_AUBURN_CEMETERY | WW | Garden Cemeteries | +5 culture (doubles), +2 happiness, +2 health, every Rural Cemetery +1 happiness (player-wide), Great Artist 2, disease -10, tourism 5; pop 9, Rural Cemetery |
| War Memorial | BUILDING_HZ_WAR_MEMORIAL | REG | Remembrance | +1 happiness, +2 culture, war weariness -15 percent (city) |
| Soldiers' National Cemetery | BUILDING_HZ_SOLDIERS_NATIONAL_CEMETERY | WW | Remembrance | +5 culture (doubles), +2 happiness, war weariness -20 percent in all cities, Great Statesman 3, tourism 5; pop 9, War Memorial |
| Imperial War Graves Commission | BUILDING_HZ_CAPSTONE_TOMB | NW capstone | Remembrance | every War Memorial +1 happiness +2 culture, every Necropolis +2 culture, every Rural Cemetery +1 gold +2 culture; war weariness -15 percent in all cities; +4 culture, +2 happiness, Great Statesman 2, tradition TOMB; needs 3 Necropoleis, 2 Rural Cemeteries, 2 War Memorials |
| Forensic Identification Laboratory | BUILDING_HZ_FORENSIC_IDENTIFICATION_LAB | REG | Ancient DNA | +1 happiness, +5 research, crime -10 |
| Habitat Memorial Archive | BUILDING_HZ_HABITAT_MEMORIAL_ARCHIVE | REG orbital | Digital Afterlife | +2 happiness, +10 culture, +2 research |
| Recomposition Hall | BUILDING_HZ_RECOMPOSITION_HALL | REG orbital | Digital Afterlife | +2 health, +1 happiness, +3 gold, disease -10 |

Counts: ordinary 8 (= T + 1; 6 Earth, 2 orbital), World Wonders 4 (= round(7 / 2), one each on Mausolea, Catacomb
Burial, Garden Cemeteries, Remembrance), National Wonder 1 (the capstone, on Remembrance = 5th of 7), units 0. Nothing
obsoletes (no XR folding needed), nothing adds food or population. Values (verify_rt, `wonder_rebalance.value()`):
Augustus 20.7 / need 13.4, Callixtus 21.2 / 13.4, Mount Auburn 48.0 / 26.0 (provisional column), Soldiers' National
Cemetery 33.6 / 26.0 (provisional), capstone 73.9 / 46.1 (1.5 x Industrial median x investment 5,460 = own 1,540 +
3 x 280 + 2 x 770 + 2 x 770). These move when the plan fixes the columns - re-run the verifier.

Empire-wide effects and their live precedents (THREAD_NOTES 9): `iGlobalWarWearinessModifier` -20 (Soldiers' National
Cemetery) and -15 (capstone): 25 live buildings use the tag, values -10 (15x), -20 (7x), -25 (9x). The
`BuildingHappinessChanges` lines (+1 per own thread building) follow RD's Innocenti / capstone.

**Capstone tradition**: `PROMOTION_HZ_TRADITION_TOMB` is staged by NA (`traditions_NA.tsv`: 5 percent chance to heal
hurt units on the plot after a victory); the generator found it and emits the `FreePromoTypes` block.

**Capstone display name**: "Imperial War Graves Commission" is the historical name (1917-1960) of a body that exists
today under another name (THREAD_NOTES 6: the historical name of a body that no longer exists under it).

### Space buildings and the round-9 caps (ROUND9_GUIDE 5, by hand; verify_rt checks them)

Both on Digital Afterlife (Nanotech), map categories exactly CISLUNAR + SOLAR_SYSTEM, hurry 10000, conquest 66,
ratings 1/1/1/1, cost = rule_REG.

| building | flat commerce (cap 40) | production (cap 10) | happiness + health (cap 4) | percent modifiers | food / per-citizen |
|---|---|---|---|---|---|
| Habitat Memorial Archive | 12 (2 research + 10 culture) | 0 | 2 + 0 | none | none |
| Recomposition Hall | 3 gold | 0 | 1 + 2 = 3 | none | none |

The Recomposition Hall gives no food on purpose (space rule), although the soil feeds the gardens in the text.

### Units: none

The scout's ideas do not survive the honesty test or the engine: a Fossor (catacomb digger) would be a worker clone
with nothing to build that a worker cannot; a Tomb Guard is a ceremonial post, not a unit that fights or works; a
Graves Registration Unit's real job (recovering and recording the dead) has no engine mechanic (nothing happens to
a unit's body), and a medic clone named for it would misdescribe it. The coordinator allowed 0-1; I take 0.

## Re-homes (`rehome_RT.tsv`, 5 rows, priority order) and candidates refused

All five: `tools\rehome_check_r11.py --table` (2026-11-28): Maussollos, Royal Tomb, Terracotta Army SAFE-LATER;
Genealogy Center SAFE-EARLIER; Pere Lachaise "cannot be answered" (Garden Cemeteries not placed). TOGETHER: nothing
waits longer, one thing becomes usable earlier. All PROVISIONAL until `TECH_PLAN_R11.final`. d on the new grid:

| # | Type | from (new col) | to | d | note |
|---|---|---|---|---|---|
| 1 | BUILDING_MAUSOLEUM_OF_MAUSSOLLOS (WW) | Calendar 38 | Mausolea 44 | +6 | the namesake of the technology |
| 2 | BUILDING_ROYAL_TOMB (NW) | Calendar 38 | Mausolea 44 | +6 | civic gates unchanged |
| 3 | BUILDING_TERRACOTTA_ARMY (WW) | Monarchy 32 | Mausolea 44 | +12 | only a World Wonder may move 10+ |
| 4 | BUILDING_PERE_LACHAISE_CEMETERY (WW) | Medicine 84 | Garden Cemeteries ? | about -2 to -12 | draft: Garden Cemeteries is required by Modern Sanitation (83) |
| 5 | BUILDING_GENEALOGY_CENTER (REG) | Archeology 71 | Parish Registers 65 | -6 | University gate kept |

Refused, with the reason (do not propose them again):
- **Taj Mahal** - FORBIDDEN: `Assets\Python\EntryPoints\CvRandomEventInterface.py` lines 2629 / 2647 name
  `BUILDING_TAJ_MAHAL` (rehome_check_r11 says FORBIDDEN too). It also would be d = -28 to Mausolea.
- **Tomb of Cyrus** - FORBIDDEN: `Assets\Python\CvEventManager.py` line 246 names `BUILDING_TOMB_OF_CYRUS`.
- **Catacombs** (core, Engineering) - NOT a burial building: its pedia is about secret passages, it needs a Castle or
  Star Fort and obsoletes into the Imperial Fortress. The scout's re-home onto Catacomb Burial would be wrong.
- **Mausoleum, Graveyard** (core ordinary, Scriptures new 31) - d = +13 to Mausolea; the acceptance rule allows
  d >= 10 only for World Wonders.
- **Funerary Services** - an XR target (`content\balance\replace\targets.tsv`): never another merge entry.
- **Ancient DNA Laboratory** (pack, TB) - needs a Cloning Laboratory in the city; moving it to Ancient DNA would change
  nothing until that building's technology (later), so the row would only add risk.
- **Capuchin Crypt** (Divine Right 64) - could go to Parish Registers (d = +1, SAFE-SAME) but the subject (a bone
  chapel, memento mori) is not parish record keeping; left where it is.

## The two Mughal tombs PB left free (Humayun's Tomb, Gol Gumbaz)

Neither fits a technology of this thread in its era: the Tomb has no Medieval or Renaissance burial-architecture step
(Mausolea is Classical, column 44; a tomb of 1570 or 1656 there would be an anachronism of 1,500 years), and Parish
Registers (Renaissance) is about record keeping. They are still free in `names_r11.py`. For other batches: put them
on a live Renaissance technology near the Taj Mahal's Nationalism (e.g. Divine Right or a live architecture
technology), batch PB or a later wonder wave.

## For other batches

- Events (EA EB EC): the Body Snatchers and the Anatomy Act (1832); the Unknown Warrior (1920); Day of the Dead (Mexican,
  UNESCO intangible heritage 2008, from its own sources); "Honour the Fallen" after a war.
- Spare Palliative Care (St Christopher's Hospice 1967) belongs to the Remedy or the Cradle if a later round places it.
- A "Garden Cemetery" tile improvement (WN) would duplicate the Rural Cemetery building; not recommended.

## Sources

Per item; every date and name in the texts. Fact check: `_work\factcheck_RT.md`.

- Mausolea (technology): Arrian, Anabasis 6.29 after Aristobulus (Chinnock 1884) for the Cyrus inscription and for
  Alexander finding the tomb plundered and ordering its repair (as quoted in Wikipedia "Tomb of Cyrus"); Pliny, Natural History 36.30-31 and the
  Wikipedia articles "Mausoleum at Halicarnassus", "Tomb of Cyrus", "Mausoleum of the First Qin Emperor", "Castel
  Sant'Angelo" (completed AD 139).
- Necropolis: Twelve Tables, table X ("hominem mortuum in urbe ne sepelito neve urito", Cicero, De Legibus 2.58);
  Wikipedia "Necropolis", "Kerameikos", "Banditaccia", "Saqqara", "Appian Way".
- Mausoleum of Augustus: Suetonius, Augustus 100-101 (the mausoleum, the bronze pillars of the Res Gestae); Strabo
  5.3.8 (description); Wikipedia "Mausoleum of Augustus" (begun 28 BC, Marcellus 23 BC, Colonna fortress, Correa
  amphitheatre, Augusteo concert hall, reopened 2021).
- Catacomb Burial (technology): Hippolytus, Refutation of All Heresies 9.12 (Zephyrinus puts Callixtus over the
  cemetery); quote (review): the Greek tomb inscription "Fabian, Bishop, Martyr" (Wikipedia "Pope Fabian"), replacing an unverifiable Jerome translation; Wikipedia "Catacombs of Rome" (discovery on
  the Via Salaria, 31 May 1578), "Collegium (ancient Rome)".
- Columbarium: Wikipedia "Columbarium" and "Columbarium of Pomponius Hylas"; CIL XIV 2112 (Lanuvium burial club, AD 136)
  for monthly dues.
- Catacomb of Callixtus: Hippolytus 9.12; Wikipedia "Catacomb of Callixtus" (Appian Way, Crypt of the Popes, St Cecilia,
  de Rossi 1854, size).
- Parish Registers (technology): quote (review): John Graunt, Natural and Political Observations (as quoted in Wikipedia "John Graunt"); Cromwell's injunctions of 5 September 1538 (Gee and Hardy, Documents Illustrative of
  English Church History, 1896, no. LXIII); Council of Trent, session 24 (1563), decree Tametsi; Wikipedia "Parish
  register", "Bills of mortality" (weekly from 1603), "John Graunt" (Natural and Political Observations, 1662); civil
  registration France 1792, England and Wales 1 July 1837 (Births and Deaths Registration Act 1836).
- Parish Chest: the 1538 injunction ("one sure coffer with two locks"); Canterbury constitutions of 1597 (registers
  copied onto parchment); W. E. Tate, The Parish Chest (Cambridge 1946).
- Garden Cemeteries (technology): Wikipedia "Pere Lachaise Cemetery" (opened 21 May 1804, Brongniart, Frochot), decree
  of 23 Prairial year XII (12 June 1804) on burials; "Mount Auburn Cemetery"; "Kensal Green Cemetery" (1833), "Glasgow
  Necropolis" (1833), "Highgate Cemetery" (1839); Chadwick, A Supplementary Report on the Results of a Special Inquiry
  into the Practice of Interment in Towns (1843); Metropolitan Burial Act 1852; A. J. Downing, "Public Cemeteries and
  Public Gardens", The Horticulturist, July 1849. Quote: title page of Loudon (1843).
- Rural Cemetery: Wikipedia "Rural cemetery"; Mount Auburn and Laurel Hill / Green-Wood articles.
- Mount Auburn Cemetery: Wikipedia "Mount Auburn Cemetery" (Massachusetts Horticultural Society, Bigelow 1825, Dearborn,
  consecration 24 September 1831, about 72 acres, model for Laurel Hill 1836 and Green-Wood 1838, arboretum).
- Remembrance (technology, DROPPED by the final plan; its texts are gone, kept here for the moved buildings): Wikipedia "The Dead of Antietam" (Brady's gallery, October 1862, Gardner's photographs);
  Act of 17 July 1862 (national cemeteries); "Gettysburg Address"; "Commonwealth War Graves Commission" (charter
  21 May 1917); "Tomb of the Unknown Warrior" (11 November 1920); "Tomb of the Unknown Soldier (France)" (28 January
  1921); Geneva Convention of 27 July 1929 (wounded and sick), article 4. Quote: Binyon, The Times, 21 September 1914.
- War Memorial: Wikipedia "War memorial", "Two-minute silence" (11 November 1919).
- Soldiers' National Cemetery: Wikipedia "Gettysburg National Cemetery" (William Saunders, state plots, dedication
  19 November 1863, Everett two hours, transfer to the War Department 1872); text of the Gettysburg Address.
- Imperial War Graves Commission: Wikipedia "Commonwealth War Graves Commission", "Fabian Ware" (Red Cross mobile unit
  1914), Kenyon report "War Graves: How the Cemeteries Abroad Will Be Designed" (1918), "Stone of Remembrance"
  (Kipling's words from Ecclesiasticus 44:14), "Menin Gate" (unveiled 24 July 1927).
- Ancient DNA (technology): Higuchi et al., "DNA sequences from the quagga, an extinct member of the horse family",
  Nature 312 (1984) 282-284; Green et al., Science 2010 (Neanderthal draft genome); Krause et al. / Reich et al., Nature
  2010 (Denisova); Wikipedia "Exhumation and reburial of Richard III of England" (found 2012, identified 4 February 2013).
- Forensic Identification Laboratory: Wikipedia "International Commission on Missing Persons" (DNA-led identification
  after the Yugoslav wars, Srebrenica); "Fromelles (Pheasant Wood) Military Cemetery" (2010, DNA identifications of
  First World War soldiers).
- Digital Afterlife (technology): GDPR (Regulation (EU) 2016/679) recital 27; Bundesgerichtshof, judgment of 12 July 2018,
  III ZR 183/17 (digital inheritance); C. Ohman and D. Watson, "Are the dead taking over Facebook?", Big Data and Society
  (2019); Wikipedia "Digital death", "Griefbot".
- Habitat Memorial Archive: literature on digital remains as above (extrapolation; stated in the text).
- Recomposition Hall: Washington State Senate Bill 5001 (signed 21 May 2019, in force 1 May 2020), "natural organic
  reduction"; Wikipedia "Human composting" (some weeks). Extrapolation stated in the text.
