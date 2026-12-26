# Review of batch ZN (round 14, infill F6 Nanotech / Transhuman, 5 Earth + 11 space) - reviewer r14-rev-f, 2026-12-05

Method as in `..\..\ZL\_work\review_ZL.md`; live texts by `..\..\ZJ\_work\rev_live.py`, fact extracts
`_work\rev_facts_zn.out` (checks `rev_checks_zn.txt`); the one-off edit script `_work\rev_edit_zn.py`; verifier
`..\..\ZI\_work\verify_infill.py ZN`. The batch was not finished when my review began and was taken up when its notes
and a clean validation appeared.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_zn.py` | 16 buildings | 16 buildings |
| `names_r14.py --batch ZN` | 0 clashes | 0 clashes |
| `validate_r14.py` | `ERRORS: 0  WARNINGS: 0` | `ERRORS: 0  WARNINGS: 0` |
| `cost_r14.py check` | 0 PRICE / WEAK | 0 PRICE / WEAK |
| `verify_infill.py ZN` | 0 FAIL | 16 plan rows, 16 buildings, 0 FAIL |

## 2. Duplicates of live buildings (read against the texts of the same-tech neighbours, not only their numbers)

| new (space) | live building, same tech | change |
|---|---|---|
| Zero Boil-Off Tank Farm | Propellant Transfer Bay (fuel depot of the habitat; its text names the boil-off problem) | add-on: `PrereqInCityBuildings BUILDING_HZ_PROPELLANT_TRANSFER_BAY` |
| Digital Continuity Office (data embassy) | State Data Exchange (its text keeps copies of the registries on other worlds) | add-on of `BUILDING_HZ_STATE_DATA_EXCHANGE` |
| Future Generations Office | Generations Chamber (trustees of the unborn; the same air pollution -15 line) | add-on of `BUILDING_HZ_GENERATIONS_CHAMBER` |
| Genetic Diversity Registry | Settler Exchange (keeps genetic variety; its records of descent are the registry's work) | add-on of `BUILDING_HZ_SETTLER_EXCHANGE` |

Kept, overlap noted: Ancient DNA Clean Lab vs Forensic Identification Laboratory (archaeology vs identifying the
missing); Biomining Leach Heap vs Regolith Bioreactor (metals vs biomass and oxygen); Landing Beacon Array vs Lander
Berth (guidance vs docking); Habitat Mock-up Hall vs Habitat Planning Office; Gene Drive Monitoring Station (field)
vs Containment Insectary (laboratory); Key Management Vault vs Security Operations Center; Remote Surgery Theatre vs
Teleoperation Deck (space); Community Land Trust vs Harbour Commons Board; Low-Gravity Paediatric Clinic vs Habitat
Gamete Bank; Spirulina Bioreactor vs Habitat Fish Deck.

## 3. Strength, space rules, chains

Author's caps table (notes section 3) holds: no food, no growth, no per-citizen effects in space, one percent line
(maintenance -5) as the guide's ordinary value; the four add-ons stack on their gate buildings but each stays at or
below it. No chains; the four gates are live space buildings that never obsolete.

## 4. Facts

Checked in the saved pages: Lindbergh operation (7 September 2001, New York to Strasbourg, 68-year-old woman,
cholecystectomy, 45 minutes), ancient DNA (1984, Berkeley, quagga), environmental DNA (Greenland, 2 million years,
2022), Wales Act (29 April 2015, seven goals), data embassy (2007 attacks, 20 June 2017 Estonia-Luxembourg), SVMF
(Building 9, 1:1), MELiSSA (1989, Arthrospira), founder effect (Mayr 1942), HSM (tamper, FIPS 140), community land
trust (New Communities 1969, Albany), gene drive, propellant depot boil-off, ILS, biomining (ISS rare-earth experiment),
spirulina (Aztecs, Texcoco, tecuitlatl), radiation, spaceflight osteopenia. No change needed. Living persons: the
telesurgery team and the land-trust founders are not named (author's choice, kept).

## 5. Text rules and art

ASCII, no percent sign, no ':' in names, no brands (the launch vehicle left out by the author). 16 art rows,
silhouettes differ. Nothing to fix.

## 6. Open (coordinator)

Nothing beyond the overlaps noted in section 2.
