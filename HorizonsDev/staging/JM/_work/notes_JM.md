# Batch JM - "the Measure" (round 14 thread: weights, measures, standards) - notes

Author `r14-th1`, 2026-12-05. Generator `_work\gen_jm.py` (ONE table; writer `_work\emit_jm.py`, a copy of JD's),
own checker `_work\verify_jm.py`, sources `_work\src\*.txt` (Wikipedia extracts, first line = URL, `_work\wfetch.py`);
primary texts fetched into the session scratchpad (Gutenberg KJV ebook 10; Avalon Project Magna Carta).
Output: `Modules\Horizons\Horizons_JM_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_JM_CIV4GameText.xml`,
`techs_JM.tsv`, `_work\art_JM.tsv` (6 tech icons, 13 building icons, 3 splashes).

Checks (2026-12-05): `validate_r14.py` -> `ERRORS: 0  WARNINGS: 0`; `cost_r14.py check` -> 13 ok, 0 PRICE / WEAK;
`names_r14.py --batch JM` -> 0 clashes (13 names claimed for JM); `verify_jm.py` -> ERRORS 0.

## 1. The list

Technologies (plan rows, unchanged): Standard Measures (46) > Steelyard Balance (47) > Assize of Measures (62) >
Quantum Standards (141) > Relativistic Geodesy (171) > Pulsar Timescale (183, Stellar). Effects column empty.

| Type | name | kind | tech (col) | iCost | effect | chain / gate |
|---|---|---|---|---|---|---|
| BUILDING_HZ_STANDARD_MEASURES_SHRINE | Standard Measures Shrine | REG | Standard Measures (46) | 280 | +2 gold, +1 culture | -> Weights and Measures Office at Assize |
| BUILDING_HZ_MENSA_PONDERARIA_OF_POMPEII | Mensa Ponderaria of Pompeii | WW | Standard Measures | 1680 | +4 gold, +2 culture, +1 trade route, +1 happy, Shrine / W&M Office +1 gold each, GP Merchant 2, tourism 1 | pop 5, Shrine in city; value 21.0 vs 13.4 (1.57 x) |
| BUILDING_HZ_STEELYARD_MAKER | Steelyard Maker | REG | Steelyard Balance (47) | 280 | +2 prod, +1 gold | -> Scale Works at Assize |
| BUILDING_HZ_PUBLIC_WEIGHERS_POST | Public Weigher's Post | REG | Steelyard Balance | 280 | +1 gold, +10% trade routes | -> Weigh House at Assize |
| BUILDING_HZ_WEIGH_HOUSE | Weigh House | REG | Assize of Measures (62) | 380 | +2 gold, +5% gold, +15% trade routes | chain end |
| BUILDING_HZ_HALLMARKING_HALL | Hallmarking Hall | REG | Assize | 380 | +3 gold, +1 culture, GP Merchant 1, crime -2 | - |
| BUILDING_HZ_WEIGHTS_AND_MEASURES_OFFICE | Weights and Measures Office | REG | Assize | 380 | +2 gold, +1 culture, +1 happy, crime -5 | chain end |
| BUILDING_HZ_SCALE_WORKS | Scale Works | REG | Assize | 380 | +2 prod, +1 gold, +2 research, education 1 | chain end |
| BUILDING_HZ_CAPSTONE_MEASURE | National Standards Laboratory | NW capstone | Assize | 760 | Weigh House / W&M Office / Hallmarking Hall +1 gold, Scale Works +1 research; +3 research, GP Engineer 1, education 3 | 2 Weigh House + 2 Scale Works, bForceNoPrereqScaling |
| BUILDING_HZ_ELECTRICAL_STANDARDS_LABORATORY | Electrical Standards Laboratory | REG | Quantum Standards (141) | 2865 | +8 research, +10% research, +5% production, education 6 | power |
| BUILDING_HZ_KIBBLE_BALANCE | Kibble Balance | WW | Quantum Standards | 17190 | +30 research, +15% research, ESL +2 research each, GP Scientist 3, education 10 | power, pop 12, ESL in city; value 72.5 vs 60.0 (1.21 x) |
| BUILDING_HZ_OPTICAL_CLOCK_NETWORK | Optical Clock Network | REG | Relativistic Geodesy (171) | 7805 | +20 research, +10% research, education 8 | power |
| BUILDING_HZ_PULSAR_TIMING_ARRAY | Pulsar Timing Array | REG | Pulsar Timescale (183) | 11355 | +30 research, +10% research, education 10 | power |

All Earth buildings on their plan technology; no re-home (Mensa c. 1st century BC on a Classical tech; Kibble 2019 on
an Information tech).

## 2. Decisions

1. Chains, no-food rule, empire-wide effects (only GBEC on the thread's own buildings in the wonders and the capstone,
   precedent: installed round-11 RK), capstone strength: as JD notes section 2. Capstone: tool bar 7.6 (own 760 only);
   inclusive bar (760 + 2 x 380 + 2 x 380 = 2280) = 1.5 x 6.71 x 2.28 = 22.9; value 25.6 = 1.12 x the inclusive bar.
2. Plan effect phrases changed: Optical Clock Network "better surveying (cheaper terraforming works)" and Pulsar
   Timing Array "deep-space craft navigate by it" have no honest local tag - both are research / education buildings;
   the texts tell the use. Electrical Standards Laboratory "+hammer % in electronics" = +5 percent production.
3. The two far-future buildings (Optical Clock Network, Pulsar Timing Array) are Earth buildings (MAPCATEGORY_EARTH):
   the plan puts them on Earth-tree techs and gives no space role; a space variant would need ROUND9 caps.
4. Plan facts NOT confirmed and therefore not used in any text: the Mensa Ponderaria's date "c. 20 BC" and "cavities
   recut to Roman standard" (no fetched page: en / it / de "Mensa ponderaria" are empty or missing, fr and en Temple of
   Apollo say nothing of a date); Assize of Measures "1266" (en Assize of Bread and Ale says only 13th century);
   Relativistic Geodesy "Bjerhammar 1985, first field tests 2018" and Pulsar Timescale "proposed 1991, demonstrated
   2012" (en Chronometric geodesy / Relativistic geodesy pages empty; nothing on the fetched pulsar pages). The plan
   row `why` texts keep them: the coordinator may wish to correct the plan's wording.
5. Tech quotes: five are KJV verses (Leviticus 19:35, Proverbs 11:1, Proverbs 20:10, Isaiah 40:12, Genesis 1:14),
   one is Magna Carta cl. 35 - honest epigraphs from primary documents, each verified verbatim in a fetched text
   (ellipses mark cuts). A reviewer wanting more variety could replace one with a sourced scientist's words.

## 3. Sources (fetched 2026-12-05; `_work\src\*.txt`)

- Standard Measures / Shrine: en Unit of measurement (= "Weights and measures": earliest uniform systems 4th-3rd
  millennia BC in Mesopotamia, Egypt, Indus; anthropic units); en Qin Shi Huang (Li Si; weights, measures, axles, Ban
  Liang coinage, script; 221 BC; Sima Qian's list); fr Mensa ponderaria (reference weights and measures near markets,
  for grain, salt and liquids; Assos, Pompeii, Tivoli; Murviel-les-Montpellier 2008; in the temple of Apollo).
- Mensa Ponderaria: en Temple of Apollo (Pompeii) (niche in the perimeter wall facing the forum, official measures
  against fraudulent shopkeepers; temple 2nd-century BC rebuild, town's most important religious building;
  excavation from February 1817) + fr Mensa ponderaria.
- Steelyard: en Steelyard balance (unequal arms, law of the lever, Near East 5,000 years, Greek craftsmen 5th-4th c.
  BC before Archimedes, Roman and Chinese c. 200 BC, statera < stater, British finds AD 100-400).
- Public Weigher's Post / Weigh House: en Weigh house (local authority, taxes, ancient Egypt, sovereign's right,
  staple right, Dutch monofunctional type from the 17th c., scales pushed out under a canopy, subtypes and towns).
- Assize of Measures: Magna Carta cl. 35 (Avalon translation, verbatim); en Assize of Bread and Ale (13th c., farthing
  loaf, licences / fines / manorial courts, first food law, Bread Acts 1822 and 1836, repealed 1863); en Hallmark
  (Constans c. 350, Paris statute 1260 Boileau, Edward I 1300 sterling 92.5 and leopard's head, Goldsmiths' Company
  1327, assay office in Goldsmiths' Hall 1478, assay master sworn each May -> date letter, oldest consumer protection).
- Capstone: en Physikalisch-Technische Bundesanstalt (Siemens, Helmholtz, budget approved 28 March 1887); en National
  Physical Laboratory (1900, Bushy House, Teddington, purpose quoted); en NIST (Office of Standard Weights and
  Measures 1830-1901, Bureau of Standards 1901).
- Quantum Standards / ESL / Kibble: en International Prototype of the Kilogram (Pt-10Ir, ~39 mm, made in London 1879,
  defined the kg from 1889, six sister copies, vault near Paris, K4 lost 41 micrograms over 110 years); en Josephson
  voltage standard (1962 Josephson at Cambridge, 4 K chip); en Quantum Hall effect (von Klitzing 1980 at Grenoble,
  RK-90 = 25812.807 ohm defined 1990, exact since 2019); en Kibble balance (Kibble 1975 at NPL, Mark I 1978-1988,
  NRC 2009, 9.1 ppb in 2017, renamed 2016, CGPM vote 16 Nov 2018, effective 20 May 2019); en 2019 revision of the SI.
- Relativistic Geodesy / Optical Clock Network: en Gravitational redshift (1.1e-16 per metre; Pound-Rebka 1959,
  definitive 1959-1965); en Optical clock (JILA strontium clock 2015, 2.1e-18, 2 cm, "close to useful for relativistic
  geodesy"; optical clocks well placed to become the new standard in the next few years).
- Pulsar Timescale / PTA: en Millisecond pulsar (PSR B1937+21, Backer et al. 1982, ~641 turns/s, stability comparable
  to atomic standards over decades); en Pulsar timing array (Hellings-Downs 1983, Foster-Backer 1990, PPTA 2005,
  NANOGrav data since 2005, EPTA 2009); en Pulsar clock (Gdansk, St Catherine's Church, 2011, pulsar-based timescale).

## 4. Doubts / for the coordinator

- Decision 4 (plan facts not confirmed). Capstone bar as in JD.
