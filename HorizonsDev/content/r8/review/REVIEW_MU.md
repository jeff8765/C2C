ACCEPTED (after fixes, 2026-11-15 00:33) - the BLOCKER and the 3 FIX are applied: Cacos -> Modern Sniper (x88), Mapuche Lancer -> Cavalry (x65), Aragvian Highlander and Kosynierzy -> Trench Infantry (x78); every MU target now sits at a later column (my edge scan); hz_validate 0 / 0, validate_r8 0 errors / 1 warning (cost, explained), verify_mu 0 errors / 1 note

# Review of batch MU (18 culture units for the pack's civilizations)

Reviewer: r8-rev-units. Read: `notes_MU.md`, `_work\gen_mu.py` (table), `_work\diff_out.txt` (spot), staged XML, all 18
pedia texts. Checker: `content\r8\review\_work\r8-rev-units\units_check.py` (output `out_MU.txt`) plus a scan of the
live culture units' gates (`Modules\Cultures\Cultures_Cultural_CIV4UnitInfos.xml`). Engine read: `CvCity::canTrain`
(`CvCity.cpp` 2367 ff., the test at 2301) and `CvCity::allUpgradesAvailable` (2026-2130).

Runs: `hz_validate` 0 / 0; `validate_r8` 0 errors / 1 warning (Kosynierzy cost against a column median inflated by
heroes - explained in the notes); `verify_mu` 0 errors / 1 note (Scythian unit with its wonder - intended);
`names_r8 --batch MU` 0 clashes; my checker 0 problems.

## The engine rule behind findings 1-4

A city cannot train a unit when ALL of that unit's upgrade targets are available to it (`CvCity::canTrain`, `CvCity.cpp`
2301: `if (!bIgnoreUpgrades && allUpgradesAvailable(eUnit) != NO_UNIT) return false`; a target counts as available
when the city can train it or one of ITS upgrades, 2026-2130). The city build list calls canTrain with
`bIgnoreUpgrades` false. So a unit whose only upgrade target comes at the same or an earlier column, with gates the
city meets as well, never shows in the build list.

## Findings

1. **BLOCKER - Cacos can never be trained.** `UNIT_HZ_CACOS` (Guerrilla Warfare, x80) upgrades only to
   `UNIT_GUERRILLA` (also Guerrilla Warfare, x80). The Guerrilla's gates (Rebel Camp, Ammunition, Firearms -
   `XML\Units\U_Land_CIV4UnitInfos.xml`) are exactly the Cacos' gates minus the Haitian culture bonus, so in every city
   that could train the Cacos the Guerrilla is trainable and the Cacos is hidden; once the Guerrilla obsoletes, its own
   upgrade (Modern Sniper) takes over the same role. **Do:** let the Cacos upgrade to the Guerrilla's successor,
   `UNIT_MSNIPER` (x88), instead of the Guerrilla (or move the unit to an earlier technology and keep the Guerrilla as
   target). Say in the help that it becomes a modern sniper.
2. **FIX - Mapuche Lancer is hidden wherever gunpowder is at hand.** `UNIT_HZ_MAPUCHE_LANCER` (Cavalry Tactics, x59)
   upgrades only to `UNIT_DRAGOON` (Cavalry Tactics, x59; horse trainer, horse, firearms, sulphur). In any city with
   firearms and sulphur - most cities of a Renaissance empire - the Dragoon is trainable and the Lancer disappears from
   the list. **Do:** upgrade to `UNIT_CAVALRY` (x65, the Dragoon's own successor).
3. **FIX - Aragvian Highlander upgrades backwards in time.** `UNIT_HZ_ARAGVIAN_HIGHLANDER` (Military Tradition, x65)
   upgrades only to `UNIT_RIFLEMAN` (Rifling, x63; firearms + ammunition). Wherever the Rifleman can be trained the
   Highlander is hidden, i.e. almost always. **Do:** upgrade to `UNIT_TRENCH_INFANTRY` (x78, the Rifleman's successor),
   or put the unit on a technology before x63 and keep the Rifleman.
4. **FIX - Kosynierzy, the same.** `UNIT_HZ_KOSYNIERZY` (Nationalism, x64) upgrades only to `UNIT_RIFLEMAN` (x63).
   **Do:** upgrade to `UNIT_TRENCH_INFANTRY` (x78) or the pack's `UNIT_HZ_BOLT_ACTION_RIFLEMAN` (x67), or move the
   technology before x63.
5. **NOTE - gates (the coordinator's first check).** All 18 carry, as `<BonusType>` (an AND gate), exactly the bonus
   of their culture's live unit: Vietnamese = Vietcong, Chola = Kallarani, Nubian = Kushite Archer, Swahili = Siyu
   Warrior, Kongolese = Pombos, Phoenician = Bireme, Armenian = Nakharar, Georgian = Monaspa Guard, Hungarian = Hussar,
   Venetian = Galliot, Hun = Tarkan, Mapuche = Ironwood Clubman, Haitian = Haitian Rebel, Colombian = Search Bloc,
   Scythian = Horse Archer, Tibetan = Dob Dob, Polish = Winged Cavalry, Beninese = Benin War Bow. No unit is trainable
   without its culture. Moving the clone's own `BonusType` into a one-child `<And>` TrainCondition keeps that gate
   (`CvCity::isPlotTrainable`). `iInstanceCostModifier` 15, EARTH only, no ObsoleteTech, as the live culture units.
6. **NOTE - the two deliberate gate changes** are right and harmless: Mapuche Lancer without the Lancer's sulphur /
   firearms (they fought without gunpowder; horse and horse trainer kept); Kosynierzy without the Pikeman's bronze /
   iron wares (remounted farm scythes); both keep the culture gate. With finding 2 / 4 fixed they become usable.
7. **NOTE - play.** Each unit is its clone plus a small edge in the live culture convention (about +1 strength, +5
   percent cost): Viet Minh Artillery 42 / 1,060 (Artillery 40 / 1,030), Velaikkarar 11 / 255 (Swordsman 10 / 240),
   Fedayi 27 / 570 (Partisan 24 / 540), British Legion 27 / 430 (Rifleman 26 / 402), Stradiot 15 / 350 three moves,
   Cacos weaker and cheaper than the Guerrilla. Nothing stronger than its column. AI-trainable roles on all 18.
8. **NOTE - history (all 18 texts read; facts of living peoples checked in full).** Correct: Dien Bien Phu (Castor
   20 November 1953, 13 March - 7 May 1954, Piroth, Geneva ten weeks later); Velaikkara slab at Polonnaruwa and Mahinda
   V 1017-18; Makuria 642 and 651/652, al-Baladhuri's "pupil smiters", the baqt with Qalidurut; mtepe sewn with coir,
   the Periplus on Rhapta, Faza, the 2003 replica; Kongo's adargueiros, Mbanza Kongo / Sao Salvador, Mbwila 29 October
   1665; Herodotus 3.136 at Sidon; armenian fedayi 1880s-1920s, Sasun 1894 / 1904; Krtsanisi 11 September 1795, the
   1959 monument and 2008 canonisation; Matthias Corvinus 1458-1490, Breadfield 1479, Vienna 1485, dispersal 1492;
   stradioti in Friuli from about 1475, Fornovo 1495, Edward Hall; Ratiaria and Naissus in the early 440s and Priscus
   (paraphrased, attributed); Lautaro, Tucapel 1553, Curalaba 1598; the Cacos, Peralte (1 November 1919), Batraville
   (20 May 1920), occupation 1915-1934; the British Legions from 1817, Boyaca 7 August 1819, Carabobo 1821 and Ferrier;
   Scythian scale armour and Solokha; Chang'an 763 and the Zhol pillar, the Tongdian (paraphrased, attributed);
   Raclawice 4 April 1794, Glowacki, the Panorama (1894, Wroclaw); Esigie 1504-1550, Idia, Idah 1515-1516, FESTAC 1977.
   Living peoples are described with respect and from their own history. No quotation in quotation marks. ASCII only.
9. **NOTE - for the coordinator** (from the notes): the live define `ART_DEF_UNIT_PARTISAN_AFRICAN` points at a NIF that
   does not exist (`Art/Units/African_Sparth/partisan/africanrebel.nif`) - a live problem, not MU's.

Re-check after the fixes: the four upgrade targets, the help texts that name the target, verify / validators.
