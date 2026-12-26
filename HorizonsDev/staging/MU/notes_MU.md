# Batch MU (round 8 "Crescendo") - culture units for the pack's civilizations

Author: r8-mu, 2026-11-14. Guide section 6 row MU; ENGINE_FACTS_R8_UNITS sections 1-3, 7, 10, 11.1.

## Files

* `Modules\Horizons\Horizons_MU_CIV4UnitInfos.xml` - 18 units (no merge file: no live unit is touched)
* `Modules\Horizons\Horizons_MU_CIV4ArtDefines_Unit.xml` - 18 art defines (live models, new buttons)
* `XML\GameText\Modules\Horizons\Horizons_MU_CIV4GameText.xml` - 54 keys (name, pedia, help)
* `art_MU.tsv` - 18 `icon` requests (`hz_<key>.dds`)
* `_work\gen_mu.py` (the one table), `_work\verify_mu.py` (checker), `_work\diff_mu.py` -> `_work\diff_out.txt`
  (every tag that differs from the clone source)

Last runs: `hz_validate.py staging\MU` -> `ERRORS: 0 WARNINGS: 0`; `verify_mu.py` -> `18 units, 18 art defines,
54 text keys; ERRORS: 0 NOTES: 1`; `validate_r8.py` -> `ERRORS: 0 WARNINGS: 1` (Kosynierzy cost against a
inflated column median, accepted by the reviewer). The verify note: Scythian Scale Rider's tech Aristocracy sits one column before the
Scythian culture wonder's Mounted Archery, so the unit simply appears together with the wonder - intended).

## How the units are gated (the live culture-unit convention, READ in `Modules\Cultures\Cultures_Cultural_CIV4UnitInfos.xml`)

* `<BonusType>` = the culture bonus, exactly as on the culture's live unit (verify_mu checks that a live culture unit
  and a live culture wonder's `ExtraFreeBonuses/FreeBonus` use the same bonus). The bonus comes from the world-unique
  wonder `BUILDING_CULTURE_<X>` and is tradeable (UNITS 7.1).
* The clone's own `<BonusType>` (an AND gate: iron wares, horse, sulphur, ammunition, prime timber, firearms) is not
  lost: it moves into `<TrainCondition><And><Has>GOM_BONUS ...</Has></And></TrainCondition>`. TrainCondition is
  evaluated in `CvCity::isPlotTrainable` (`SRC\CvCity.cpp` 1997-2003) in addition to `PrereqBonuses`; a one-child
  `<And>` reads as its child (`SRC\BoolExpr.cpp` 112-124). The `<And>` root is used because every live UnitInfo
  TrainCondition has it (the validator rejects a bare `<Has>` root, although the engine would read it, BoolExpr.cpp 354).
* `<iInstanceCostModifier>15</iInstanceCostModifier>` after Type (all 404 live culture units), no `ObsoleteTech`, no
  `SupersedingUnits` (none of the live culture units has them; SupersedingUnits would force-obsolete the unit,
  `CvCity::isSupersedingUnitAvailable`, CvCity.cpp 2009-2022). Building gates of the clone are kept.
* Replacing nothing: no live unit lists an MU unit anywhere; MU units are leaves you train (no upgrade edge INTO them,
  like the live culture units); each upgrades OUT to a live general unit.
* `MapCategoryTypes` EARTH on all 18 (inherited from the clones, checked).
* Texts: units carry a `<Help>` (pack convention) that states the culture gate and the other resource / building gates.

Deliberate gate changes (two):
1. **Mapuche Lancer** - the Lancer clone needs sulphur AND (horse AND firearms); the Mapuche fought without gunpowder,
   so the gate is the culture bonus plus `TrainCondition` horse only (and the clone's horse-trainer building).
2. **Kosynierzy** - the Pikeman clone's `PrereqBonuses` (bronze or iron wares) is dropped: the scythemen's weapon was a
   remounted farm tool; the culture bonus is the only resource gate.

## The units (name, civ, class, technology / column / era, effect)

| Type | name | civ (culture bonus) | clone | tech (col, era) | str / cost / moves | upgrades to | free promotions added | one line |
|---|---|---|---|---|---|---|---|---|
| UNIT_HZ_VIET_MINH_ARTILLERY | Viet Minh Artillery | Vietnam (VIETNAMESE) | UNIT_ARTILLERY | LOGISTICS (82, Atomic) | 42 / 1060 / 1 | Mobile Artillery | Woodsman I, Guerilla I | field artillery hard to dislodge from forest and hill positions |
| UNIT_HZ_VELAIKKARAR | Velaikkarar | Chola (CHOLA) | UNIT_SWORDSMAN | VASSALAGE (44, Med) | 11 / 255 / 1 | Heavy Swordsman | City Garrison I | sworn guard swordsman, attack and garrison |
| UNIT_HZ_MAKURIAN_ARCHER | Makurian Archer | Nubia (NUBIAN) | UNIT_LONGBOWMAN | FEUDALISM (45, Med) | 8 / 250 / 1 | Arquebusier | Drill I, City Garrison I | early longbowman with first-strike chance, wall defender |
| UNIT_HZ_MTEPE | Mtepe | Swahili (SWAHILI) | UNIT_COG | RUDDER (45, Med) | 5 / 270 / 4 | Fluyt | - | faster coastal transport (cargo 4) |
| UNIT_HZ_KONGO_SHIELDBEARER | Kongo Shieldbearer | Kongo (KONGOLESE) | UNIT_HEAVY_SWORDSMAN | METALLURGY (55, Ren) | 14 / 330 / 1 | Musketman | Shock | late sword-and-shield shock infantry |
| UNIT_HZ_PHOENICIAN_ROUND_SHIP | Phoenician Round Ship | Phoenicia (PHOENICIAN) | UNIT_GALLEY | SHIP_BUILDING (34, Cla) | 4 / 185 / 3 | Cog | - | cargo ship, cargo 4 (galley 3) |
| UNIT_HZ_FEDAYI | Fedayi | Armenia (ARMENIAN) | UNIT_PARTISAN | MILITARY_SCIENCE (67, Ind) | 27 / 570 / 2 | Guerrilla | Guerilla I, II | irregulars, very strong in hills |
| UNIT_HZ_ARAGVIAN_HIGHLANDER | Aragvian Highlander | Georgia (GEORGIAN) | UNIT_MUSKETMAN | MILITARY_TRADITION (65, Ren) | 23 / 400 / 1 | Trench Infantry | Guerilla I, City Garrison I | hill and city musket defender (+COUNTER AI) |
| UNIT_HZ_BLACK_ARMY_HANDGUNNER | Black Army Handgunner | Hungary (HUNGARIAN) | UNIT_ARQUEBUSIER | GUNPOWDER (54, Ren) | 15 / 330 / 1 | Musketman | City Garrison I | arquebusier one column early, garrison (+CITY_DEFENSE AI) |
| UNIT_HZ_STRADIOT | Stradiot | Venice (VENETIAN) | UNIT_LIGHT_CAVALRY | LEADERSHIP (55, Ren) | 15 / 350 / 3 | Dragoon | Flanking I | fast light horse, withdrawal 40 |
| UNIT_HZ_HUNNIC_SIEGE_TOWER | Hunnic Siege Tower | Huns (HUN) | UNIT_SIEGE_TOWER | SIEGE_WARFARE (39, Cla) | 9 / 270 / 2 | Bombard | - | siege tower that keeps up with a steppe army |
| UNIT_HZ_MAPUCHE_LANCER | Mapuche Lancer | Mapuche (MAPUCHE) | UNIT_LANCER | CAVALRY_TACTICS (59, Ren) | 18 / 420 / 3 | Cavalry | Woodsman I | lancer without gunpowder |
| UNIT_HZ_CACOS | Cacos | Haiti (HAITIAN) | UNIT_GUERRILLA | GUERRILLA_WARFARE (80, Ato) | 46 / 950 / 2 | Modern Sniper | Woodsman I | cheaper, weaker guerrilla of the WWI years |
| UNIT_HZ_BRITISH_LEGION | British Legion | Gran Colombia (COLOMBIAN) | UNIT_RIFLEMAN | RIFLING (63, Ren) | 27 / 430 / 1 | Trench Infantry | Combat I | veteran rifleman that also attacks (+ATTACK AI) |
| UNIT_HZ_SCYTHIAN_SCALE_RIDER | Scythian Scale Rider | Scythia (SCYTHIAN) | UNIT_HORSE_ARCHER | ARISTOCRACY (34, Cla) | 9 / 230 / 2 | Cuirassier | Combat I | armoured horse archer |
| UNIT_HZ_TIBETAN_MAIL_LANCER | Tibetan Mail Lancer | Tibet (TIBETAN) | UNIT_HEAVY_PIKEMAN | ARMOR_CRAFTING (49, Med) | 11 / 280 / 1 | Musketman | Hillsman | mailed heavy spear, double move in hills |
| UNIT_HZ_KOSYNIERZY | Kosynierzy | Poland (POLISH) | UNIT_PIKEMAN | NATIONALISM (64, Ren) | 15 / 260 / 1 | Trench Infantry | - (+50 vs siege) | cheap levy, deadly to guns (+ATTACK AI) |
| UNIT_HZ_IYOBAS_GUARD | Iyoba's Guard | Benin (BENINESE) | UNIT_MACEMAN | DIVINE_RIGHT (56, Ren) | 13 / 320 / 1 | Musketman | City Garrison I | queen mother's foot guard (+CITY_DEFENSE AI) |

Columns are `tech_tree_r8.tsv` iGridX; every technology is live and enabled (verify_mu checks `hz_refs.json`). Each
technology lies at or after its culture wonder's technology (checked; only the Scythian note above). Era fit: Vietnam's
culture wonder needs Steel (x71), so a medieval Vietnamese unit would have been unusable until the Industrial era; hence
the Atomic-era subject (Dien Bien Phu, 1954).

Costs and strengths: clone value adjusted to the column and to the unit's edge, in the live culture convention (about
+5 percent cost, +1 strength over the generic peer, e.g. Sacred Band 115 vs Spearman 110, Kallarani 270/10 vs Swordsman
240/10). The column medians of `cost_levels_r8.tsv` are polluted by heroes and space units in several columns (x45 1240,
x54 1640, x63 2140), so the clone and its live neighbours were used instead: cost per strength stays on the line of the
neighbours (e.g. Kosynierzy 15/260 = Musketman 20/342 per point; Cacos 46/950 = Guerrilla 60/1250). `iPower` scaled with
strength. Every other tag difference from the clone is listed in `_work\diff_out.txt`.

Name changes during the work: "Medjay" was taken by batch MA (UNIT_HZ_MEDJAY) -> Nubia got the Makurian Archer;
"Gaulos" is an installed Phoenician city name (TXT_KEY_CITY_NAME_HZ_PHOENICIA_GAULOS, batch AP) -> Phoenician Round
Ship; "Hajduk" and "Llanero" exist as live culture units, so Hungary and Gran Colombia got other subjects.

Art: every define is a verbatim copy of a live define (new Type and Button only). Sources: ARTILLERY,
HEAVY_SWORDSMAN_INDIA, LONGBOWMAN_NUBIA, COG, SWORDSMAN_AFRICAN, GALLEY_MEAST, PARTISAN_MEAST, MUSKETMAN_MEAST,
ARQUEBUSIER, LIGHT_CAVALRY, SIEGE_TOWER, LANCER_SOUTH_AMERICA, HAITIAN_REBEL (the Haitian culture's own unit art),
ENGLISH_REDCOAT, SAKA_CATAPHRACT, HEAVY_PIKEMAN_MONGOL, PIKEMAN_RUSSIAN, MACEMAN_AFRICAN. `ART_DEF_UNIT_PARTISAN_AFRICAN`
was tried for the Cacos and rejected: its NIF (`Art/Units/African_Sparth/partisan/africanrebel.nif`) does not exist
(validator) - a live define pointing at a missing model; worth telling the coordinator.

## Review r8-rev-units (2026-11-15), applied

A city cannot train a unit when ALL its upgrade targets are available to it (`CvCity::canTrain`, CvCity.cpp 2301;
`allUpgradesAvailable` 2026-2130). Four targets sat at the same or an earlier column and would have hidden the unit:
Cacos -> Guerrilla (x80, blocker: the Cacos could never be trained) now -> Modern Sniper (x88); Mapuche Lancer ->
Dragoon (x59) now -> Cavalry (x65); Aragvian Highlander -> Rifleman (x63) and Kosynierzy -> Rifleman (x63) now ->
Trench Infantry (x78). verify_mu now checks that every upgrade target's technology lies at a later column than the
unit's. No help text named a target, so no text changed.

## Unsure / for the coordinator

* AI: all 18 have AI-trainable UnitAIs (none human-only). As with every culture unit the AI only trains them when it
  owns or imports the culture resource (rare).
* Old saves: nothing to do; new units are save-safe (UNITS 3.2 trap 10). Uninstall in a save that holds one of these
  units needs a tombstone (same trap).
* Majapahit (Javanese culture exists live - UNITS 7.2 lists it) and Shawnee are left to batch WC as the brief says.
* Nothing was run in the game.

## Sources (every fact in the pedia texts)

Fetched 2026-11-14.
* Viet Minh Artillery - Wikipedia "Battle of Dien Bien Phu": operations began 20 November 1953 (Operation Castor),
  purpose to cut supply lines into Laos, fortified airhead, old Japanese airstrip; Viet Minh artillery "far exceeded
  French expectations"; guns moved "through difficult terrain up the rear slopes of the mountains", tunnels,
  "well-constructed and camouflaged casemates"; thousands of porters; Piroth "committed suicide with a grenade";
  battle 13 March - 7 May 1954; Geneva Accords "ten weeks after the battle"; Giap commanding.
* Velaikkarar - siddham.network OB03083 "Polonnaruva Velaikkara Slab" (erected by the Velaikkara community; Tamil
  with a Sanskrit verse; Vijaya-Bahu I's charities incl. the Tooth-relic temple; commitments to guard the temple and
  relics; no date in the text, Wickremasinghe 1137-1153); search summary of Epigraphia Indica vol. 18 (term not
  satisfactorily explained; Velaikkaras part of Rajendra Chola I's expeditionary forces, powerful in northern Sri Lanka
  after the capture of Mahinda V in 1017-18). Regiment names in Chola inscriptions: Epigraphia Indica (same search).
* Makurian Archer - Wikipedia "Second Battle of Dongola" (651/652, Abdallah ibn Sa'd, King Qalidurut, Makurian
  victory, the baqt, trade for six centuries); search results on "First battle of Dongola" (642; al-Baladhuri's
  "pupil smiters", the archer asking where to place the arrow, eye wounds). Al-Baladhuri is a ninth-century historian.
* Mtepe - Wikipedia "Mtepe" (sewn with coir and wooden pegs, flexible, models in Fort Jesus Mombasa, Zanzibar replica
  2003); search summary (Faza main building site, up to 20 a year early 20th c., type vanished mid-1930s, Science
  Museum Group Lamu model 1901-1930, London); Periplus of the Erythraean Sea sec. 15-16, Schoff translation, Fordham
  Ancient History Sourcebook ("sewed boats"; Rhapta "has its name from the sewed boats").
* Kongo Shieldbearer - Wikipedia "Kingdom of Kongo", Military structure: mass levy of archers; sword-and-shield nobles,
  no armour, "fidalgos and adargueiros"; about 1000 per army; large garrison in the capital; 1583 Mbamba longswords
  "similar to those of the Slavonians"; musketeer corps after the 1580s; Mbwila 29 October 1665, Antonio I killed by
  the Portuguese of Angola; Sao Salvador = M'banza-Kongo.
* Phoenician Round Ship - Wiktionary "gaulos" (Phoenician merchant ship; probably from Phoenician; Herodotus 3.136,
  6.17, 8.97); Herodotus 3.136, Macaulay translation (Project Gutenberg 2707): at Sidon they "manned two triremes" and
  "filled a large ship of burden with all manner of goods"; Mariners' Museum "Phoenician Ships" via search (round hull,
  large rectangular sail, oars; no Phoenician ship recovered intact); Wikipedia "Cadiz" (founded as Gadir by
  Phoenicians from Tyre). Tyre, Sidon, Byblos, Carthage, cedar and purple dye: standard facts of the Phoenicia article
  (not re-fetched).
* Fedayi - Wikipedia "Armenian fedayi" (definition, Hamidian massacres, autonomy / independence parties, 1880s-1920s,
  commanders Arabo, Aghbiur Serob, Andranik, Kevork Chavush, Sasun 1894 and 1904, decline after 1904, resisted until
  April 1918); Wikipedia "Fedayi" disambiguation (fedayeen = "those who sacrifice themselves").
* Aragvian Highlander - Wikipedia "300 Aragvians" (Krtsanisi 11 September 1795; Agha Muhammad Khan; aging Heraclius
  II; pledged to fight to the death; under Prince Royal Vakhtang; last stand gave the king a means of retreat;
  Tbilisi sacked; 1959 monument, metro station; canonised 2008).
* Black Army Handgunner - Wikipedia "Black Army of Hungary" (Matthias Corvinus; 1458-1494; infantry kinds, pavises;
  about one in four with an arquebus, gunpowder price; 1481 description, handgunners "set behind the shield-bearers at
  the start of the battle"; Breadfield 1479; Vienna 1485; 1485 parade about 28,000; dispersed 1492).
* Stradiot - Wikipedia "Stradioti" (Balkan mercenaries, mostly Albanian, Greek officers, South Slavs, Peloponnese;
  Venice from c. 1475 in Friuli; weapons incl. crossbows and later firearms; Fornovo 1495; Edward Hall's description;
  recruited until the mid-18th century; two etymologies).
* Hunnic Siege Tower - Wikipedia "Siege of Naissus (442)" redirect / Attila campaign text ("battering rams and rolling
  siege towers" against Ratiara and Naissus; dated 443 there, 441-443 in other sources - written "early 440s");
  Priscus via the same article and the Fordham sourcebook ("we found the city deserted, as though it had been sacked";
  "the ground adjacent to the bank was full of the bones of men slain in war"). Naissus as Constantine's birthplace:
  standard fact (not re-fetched).
* Mapuche Lancer - Wikipedia "Mapuche military" (Lautaro; by 1553 Mapuche cavalry; after 1600 mounted infantry and the
  malon; by the 1620s two thirds fought mounted as lancers on the wings); Wikipedia "Arauco War" (Lautaro page to
  Valdivia, first Mapuche cavalry corps, Tucapel 1553 and Valdivia's death, Curalaba 1598 stopped the Spanish advance).
* Cacos - Wikipedia "Cacos (military group)" (bands after 1804, name from the Hispaniolan trogon and the hiding quote,
  US invasion 28 July 1915, Peralte killed 1 November 1919, Batraville 20 May 1920, Marines until 1934); Wikipedia
  "Charlemagne Peralte" (commander of the Port-de-Paix region, escape September 1918, Marines disguised as Cacos,
  the photograph that made him a martyr, Cacos defeated November 1915).
* British Legion - Wikipedia "British Legions" (recruiting from May 1817 in London; over seven thousand volunteers,
  Napoleonic veterans from Britain and Ireland, Germans, local recruits; "Albion Legion"; Boyaca 7 August 1819, Sandes'
  Rifles Battalion bayonet charge on royalist artillery, Order of the Liberator; Carabobo 1821, Thomas Ilderton
  Ferrier killed, "the saviours of my country").
* Scythian Scale Rider - Wikipedia "Scythians" (scale armour borrowed from West Asia c. 680-600 BC, used by the
  aristocracy; Pontic steppe 6th-3rd c. BC); search summary of worldhistory.org "Scythian Warfare" (plates of bone,
  bronze or iron sewn onto leather) and Minerva "Treasures of the Scythian kings" (Solokha: man near the main chamber
  in scale armour, perhaps the king's armour-bearer).
* Tibetan Mail Lancer - Wikipedia "Tibetan Empire" (Du You's Tongdian as quoted there: "The men and horses all wear
  chain mail armor", it "envelops them completely, leaving openings only for the two eyes", longer and thinner lances,
  "must dismount and array themselves in ranks"; Chang'an late 763, fifteen days; Lhasa Zhol Pillar c. 764).
* Kosynierzy - Wikipedia "Kosynierzy" (first in 1794; uprisings 1830-31, 1846, 1863-64); Wikipedia "Battle of
  Raclawice" (4 April 1794; about 2,000 peasants with scythes and pikes; Kosciuszko's call to take the artillery;
  Glowacki smothered the fuse with his hat; rewards: nobility, freedom, land, standard-bearer; Panorama about 15 x 114
  m, 1894, Wroclaw).
* Iyoba's Guard - Wikipedia "Kingdom of Benin", Military (Oba, Iyase and Ezomo; Metropolitan Regiment; Royal Regiment
  as bodyguard; the Iyoba's own regiment; village regiments); Wikipedia "Idia" (first Iyoba, title instituted by
  Esigie, reigned 1504-1550; raised an army against Arhuaran; Idah war 1515-1516 and the credit she received; ivory
  mask in the British Museum, emblem of FESTAC 1977).

No quotations of named authors are used in the texts except the paraphrased Tongdian (Du You) and Priscus passages,
both attributed in the text; Herodotus is paraphrased.
