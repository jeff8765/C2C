# Batch JI - "the Instrument" (round 14 thread: scientific instrument makers) - notes

Author `r14-th3`, 2026-12-05. Generator `_work\gen_ji.py` (ONE table; writes through `_work\emit_r14t.py`, which holds
no names, numbers or texts; never hand-edit the XML). Own checker `_work\verify_r14t.py JI`. Source pages (plain
text, fetched 2026-12-05) in `_work\src\`; fetch helpers `_work\fetch.py` (API; answered 429 under load) and
`_work\fetch2.py` (ordinary /wiki/ pages). Lookup helper `_work\q.py`.

## 1. The list

Technologies (texts only; rows are the plan's): TECH_HZ_INSTRUMENT_WORKSHOPS (Medieval, col 61, cost_col 49),
TECH_HZ_DIVIDING_ENGINE (Renaissance, col 80, cost_col 60), TECH_HZ_MASS_SPECTROMETRY (Atomic, col 106, cost_col 76),
TECH_HZ_CHROMATOGRAPHY (Atomic, col 112, cost_col 81), TECH_HZ_SCANNING_PROBE_MICROSCOPY (Information, col 129,
cost_col 87). No tech effects (all `effects` empty).

| Type | name | kind | tech | iCost | gates | effect |
|---|---|---|---|---|---|---|
| BUILDING_HZ_ASTROLABISTS_WORKSHOP | Astrolabist's Workshop | REG | Instrument Workshops | 380 | Brass or Bronze Wares | +2 research, sea xp +1, education 2; obsolete at Dividing Engine into the Precision Instrument Works |
| BUILDING_HZ_SUNDIAL_MAKER | Sundial Maker | REG | Instrument Workshops | 380 | - | +2 gold, +1 culture, tourism 1 |
| BUILDING_HZ_COMPASS_MAKERS_SHOP | Compass Maker's Shop | REG | Instrument Workshops | 380 | coastal | +1 gold, +10 percent trade route yield; obsolete at Dividing Engine into the Precision Instrument Works |
| BUILDING_HZ_REGIOMONTANUSS_WORKSHOP | Regiomontanus's Workshop | WW | Instrument Workshops | 2280 | pop 6; Astrolabist's Workshop or Precision Instrument Works | +6 research, +2 culture, +10 percent research, every Astrolabist's Workshop +1 research, GP Scientist 2, education 8, tourism 2 |
| BUILDING_HZ_OPTICIANS_SHOP | Optician's Shop | REG | Dividing Engine | 580 | Glassware | +1 gold, +2 research, +1 health, education 2 |
| BUILDING_HZ_DIVIDING_ROOM | Dividing Room | REG | Dividing Engine | 580 | Brass or Bronze Wares | +2 research, +5 percent research, Engineer slot, education 3 |
| BUILDING_HZ_BALANCE_MAKER | Balance Maker | REG | Dividing Engine | 580 | Brass or Bronze Wares | +2 gold, +2 research, education 2 |
| BUILDING_HZ_PRECISION_INSTRUMENT_WORKS | Precision Instrument Works | REG | Dividing Engine | 580 | - | +2 production, +3 research, Engineer slot, sea xp +1, education 3; successor of the two above |
| BUILDING_HZ_DOLLOND_OPTICAL_SHOP | Dollond Optical Shop | WW | Dividing Engine | 3480 | pop 8; Optician's Shop | +2 gold, +4 research, +2 culture, every Optician's Shop +1 research, GP Scientist 2, education 6 |
| BUILDING_HZ_CAPSTONE_INSTRUMENT | Instrument Makers' Quarter | NW (capstone) | Dividing Engine | 1160 | 2 Sundial Makers + 2 Precision Instrument Works, bForceNoPrereqScaling | every Precision Instrument Works +1 research; +1 research; education 3 |
| BUILDING_HZ_MASS_SPECTROMETRY_LABORATORY | Mass Spectrometry Laboratory | REG | Mass Spectrometry | 1130 | power; Laboratory | -6 gold, +6 research (+2 with Radiometric Dating), Scientist slot, education 5, crime -5 |
| BUILDING_HZ_CHROMATOGRAPHY_LABORATORY | Chromatography Laboratory | REG | Chromatography | 1410 | power; Laboratory | -6 gold, +5 research (+2 with DNA Sequencing), +1 health, education 5, disease -6 |
| BUILDING_HZ_PROBE_MICROSCOPY_SUITE | Probe Microscopy Suite | REG | Scanning Probe Microscopy | 1845 | power; Laboratory | -8 gold, +6 research (+4 with Nanotechnology), +5 percent research, Scientist slot, education 6 |

All 13 names claimed for JI with `names_r14.py --mine JI` (13 free, 0 clashes); `--batch JI`: 0 clashes.

## 2. Numbers and decisions

- Prices: `cost_r14.py check` = 13 x `ok`, 0 PRICE / WEAK. World Wonders: Regiomontanus 19.4 against 15.3 (1.27 x the
  Medieval median), Dollond 18.4 against 14.2 (1.30 x). Capstone: 7.5 against 7.1 (1.5 x 4.07 x 1160 / 1000; its
  prerequisites are ordinary buildings, so the investment is its own price) = the rule within 6 percent.
- Capstone gate as round 11's RK: `PrereqAmountBuildings` 2 Sundial Makers + 2 Precision Instrument Works (neither ever
  obsoletes, both at or before the capstone's technology) + `bForceNoPrereqScaling` 1; no tradition promotion, no
  Python (round 14 has neither).
- Chains: Astrolabist's Workshop and Compass Maker's Shop take `ObsoleteTech` TECH_HZ_DIVIDING_ENGINE +
  `ObsoletesToBuilding` / `ReplacementBuildings` BUILDING_HZ_PRECISION_INSTRUMENT_WORKS (the in-thread form of the
  live Mathematical Instrument Maker). Regiomontanus's Workshop lists the chain in `PrereqOrBuildings` (Astrolabist's
  Workshop, Precision Instrument Works).
- Changed from the plan's phrases (for cause): Dividing Room "cheaper observatories" dropped - `BuildingProductionModifiers`
  is used by live modules but is not an element of the BuildingInfo schema's element list that the emitter writes
  from, so an Engineer slot stands in; "cheaper survey units" dropped (no units in round 14). Compass Maker's Shop
  "+trade by sea" = coastal gate + trade route modifier. Mass spectrometry "dating and forensics" = crime -5 and a
  TechCommerceChange at Radiometric Dating (which the plan makes require Mass Spectrometry); Chromatography the same
  at DNA Sequencing; the Probe Microscopy Suite "+research in nanotechnology" = TechCommerceChange at Nanotechnology.
- Atomic labs gated on the core Laboratory (never obsoletes) and power, as the live Radiocarbon Laboratory and
  Electron Microscope Suite.
- Neighbours checked (no copy of a live building): Mathematical Instrument Maker (Logarithms), Optical Instrument Maker
  (Achromatic Lenses), Navigation Instrument Works, Electron Microscope Suite, Leeuwenhoek's Microscopes.
- Wonder dates against decision 12: Regiomontanus 1471 at a Medieval tech, Dollond 1750 / 1758 at a Renaissance tech:
  neither more than one era before its technology - both stay on their thread technologies.
- Living persons: Gerd Binnig (born 1947) is named in the SPM tech text as the Nobel laureate (a public scientist, not a
  private person); the company laboratory is described as "a research laboratory near Zurich" (no company name).
- Dollond & Aitchison (the later firm) is not named; the wonder is the eighteenth-century shop.

## 3. Coordinator

- Nothing to decide. Plan rows all present (5 techs, 10 ordinary, 2 WW, capstone).

## 4. Sources (fetched 2026-12-05; files in `_work\src`)

- TECH_HZ_INSTRUMENT_WORKSHOPS: Wikipedia "Astrolabe" (Islamic azimuth scales), "A Treatise on the Astrolabe" (1391,
  son Lowys aged ten; the quoted prologue line), "Compass" (1190, dry compass c. 1300, card, 32 points),
  "Regiomontanus" (instruments for Vitez and Matthias Corvinus). Quote: Chaucer as quoted on the "A Treatise on the
  Astrolabe" page.
- TECH_HZ_DIVIDING_ENGINE: Wikipedia "Dividing engine" (transversals, Nunes, Vernier 1631, Hindley c. 1739, Duc de
  Chaulnes 1765-68, Ramsden tangent screw, Board of Longitude no-patent condition), "Jesse Ramsden" (Description 1777).
  Quote: en.wikiquote.org "William Thomson, 1st Baron Kelvin" (lecture of 3 May 1883, Popular Lectures vol. I, p. 73).
- TECH_HZ_MASS_SPECTROMETRY: Wikipedia "Mass spectrometry" (Goldstein 1886, Thomson 1913, neon isotopes, Dempster 1918,
  Aston 1919), "Francis William Aston" (Cavendish, 212 isotopes, whole number rule, Nobel 1922). Quote: Nobel citation,
  nobelprize.org /prizes/chemistry/1922/summary/.
- TECH_HZ_CHROMATOGRAPHY: Wikipedia "Mikhail Tsvet" (1900, calcium carbonate, 30 Dec 1901, print 1905, Willstaetter
  failure), "Chromatography" (bands green / orange / yellow, name), "Archer Martin" (amino acids, wool institute,
  gas chromatography with A. T. James, Nobel 1952), "Paper chromatography" (1943). Quote: nobelprize.org
  /prizes/chemistry/1952/summary/.
- TECH_HZ_SCANNING_PROBE_MICROSCOPY: Wikipedia "Scanning tunneling microscope" (1981, Nobel 1986), "Atomic force
  microscopy" (Binnig, Quate, Gerber 1986; commercial 1989), "Gerd Binnig", nobelprize.org /prizes/physics/1986/.
  Quote: Feynman transcript, zyvex.com/nanotech/feynman.html (saved as `src\feynman_plenty_zyvex.html`).
- BUILDING_HZ_ASTROLABISTS_WORKSHOP: "Astrolabe" (mater, plates, rete, alidade; mariner's version).
- BUILDING_HZ_SUNDIAL_MAKER: "Sundial" (wall dials on churches, town halls, four-sided towers; portable, ring, altitude
  dials; one latitude).
- BUILDING_HZ_COMPASS_MAKERS_SHOP: "Compass" (Song navigation by 1088 / 11th century, Europe 1190, floating needle,
  dry pivot c. 1300, card of 32 points, gimbals - general).
- BUILDING_HZ_REGIOMONTANUSS_WORKSHOP: "Regiomontanus" (1471 Nuremberg, Bernhard Walther, first scientific printing
  press, Peuerbach's Theoricae novae 1472, comet of 1472, Sixtus IV, died Rome 6 July 1476).
- BUILDING_HZ_OPTICIANS_SHOP: "Glasses" (Pisa or Florence by about 1290; Giordano da Pisa sermon 23 February 1306;
  Venice), "Achromatic lens".
- BUILDING_HZ_DIVIDING_ROOM: "Dividing engine", "Jesse Ramsden", "Theodolite" (Ramsden's dividing to within a second
  of arc).
- BUILDING_HZ_BALANCE_MAKER: "Analytical balance" (Joseph Black, mid-18th century; enclosure with doors).
- BUILDING_HZ_PRECISION_INSTRUMENT_WORKS: "Jesse Ramsden" (199 Piccadilly 1773, sextant rights bought by the Board of
  Longitude 1777, foreman Matthew Berge, death 1800), "Theodolite" (great theodolite 1787).
- BUILDING_HZ_DOLLOND_OPTICAL_SHOP: "John Dollond" (Huguenot silk-weaver's son, joined Peter 1752, 1757 achromat,
  Copley Medal 1758, optician to George III 1761), "Peter Dollond" (shop 1750, triple lens 1763, patent defended,
  Cook and Nelson, over one and a half centuries).
- BUILDING_HZ_CAPSTONE_INSTRUMENT: "Jesse Ramsden" (married Sarah Dollond 1765, share in the patent as dowry,
  Piccadilly 1773, Berge), "Dividing engine" (Troughton's copy).
- BUILDING_HZ_MASS_SPECTROMETRY_LABORATORY, BUILDING_HZ_CHROMATOGRAPHY_LABORATORY, BUILDING_HZ_PROBE_MICROSCOPY_SUITE:
  the pages of their technologies (methods described in general terms; no dates or numbers beyond them).
