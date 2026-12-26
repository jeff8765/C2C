# Batch DF - the Great Filters (round 8 "Crescendo") - notes

Author `r8-df`, 2026-11-15. Brief: `content\r8\AUTHOR_BRIEF_R8.md` (Destinies), guide 5.1 / 5.7, `staging\DA\notes_DA.md`
sections 3-4, `content\r8\PYTHON_SPEC_R8.md` 3, `content\r8\DECISIONS_R8.md`. `SRC` = `HZ\engine\c2c\Sources`.

## 1. Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_DF_CIV4BuildingInfos.xml` | 6 ordinary buildings, The Long Vigil (NW), 2 markers of the offer, 12 lesson buildings |
| `Modules\Horizons\Horizons_DF_CIV4EventTriggerInfos.xml` | the offer + 12 warnings + 12 trials (25 triggers) |
| `Modules\Horizons\Horizons_DF_CIV4EventInfos.xml` | 2 + 12 + 36 choices (50 events) |
| `XML\GameText\Modules\Horizons\Horizons_DF_CIV4GameText.xml` | 160 keys, the five technologies' four texts included |
| `filters_DF.tsv` | the table batch DA's `_work\gen_da_data.py` reads (format of notes_DA 4); checked with DA's own reader |
| `techs_DF.tsv`, `art_DF.tsv` (52 pictures), `hints_DF.json` | as guide 1.4 / 14 |
| `_work\gen_df.py` | THE table; everything above is written from it (`python gen_df.py`) |
| `_work\verify_df.py` | the batch's rules (below); last run: `verify_df: 0 errors, 0 warnings` |

`python content\r8\tools_wip\validate_r8.py staging\DF`: **ERRORS: 0 WARNINGS: 0**. `names_r8.py --batch DF`: every
name and Type free. No `rehome_DF.tsv`, no `gp_names_DF.tsv` (not asked of a destiny batch; the subjects' buildings
are new).

## 2. How it works (hooks of batch DA, unchanged)

* **Offer** `EVENTTRIGGER_HZ_DF_OFFER` - `iWeight -1`, not recurring, the capital (`bPickCity` + `BUILDING_PALACE`),
  `PythonCanDo hzFilterOffer` (Atomic gateway known, neither marker owned). Choice 1 grants
  `BUILDING_HZ_FILTERS_ACCEPTED` "The Filters Faced" (always possible); choice 2 grants `_DECLINED` "The Filters
  Declined" behind `PythonCanDo hzFilterCanDecline` (humans only, so every AI accepts). No callback: DA reads the
  ACCEPTED marker's build year.
* **Warning k** `EVENTTRIGGER_HZ_DF_WARN_<X>` - `iWeight -1`, not recurring, no city, `PythonCanDo hzFilterWarn`; one
  choice without any effect, `PythonCallback hzFilterRecord`. The body ends with "The crisis itself will come in about
  ten turns" (DA `TRIAL_DELAY = 10`, checked by verify_df) and the readiness line generated from the table.
* **Trial k** `EVENTTRIGGER_HZ_DF_TRIAL_<X>` - `iWeight -1`, not recurring, the capital, `PythonCanDo hzFilterTrial`.
  1 "We were ready - ..." `PythonCanDo hzFilterCanReady`, grants the lesson; 2 "Whatever it takes - ..." `iGold` <0 with
  `bGameSpeedScale`, grants the same lesson; 3 "Endure it - ..." a passing loss in the capital, no lesson. All three
  `PythonCallback hzFilterRecord`. No trigger has tech, obsolete or population conditions: DA alone paces them.
* **Leak rule** (ROUND5_GUIDE 9): "endure" carries only `iHurryAnger` (1-3), `iMaxPillage` (asteroid only, `iMinPillage`
  0) and a one-time Preparedness drain (-100..-300, `Properties`, YP block 4) - `CvCity::canApplyEvent`
  (`SRC\CvCity.cpp` 18509-18581) refuses none of these, `CvPlayer::canDoEvent` (`CvPlayer.cpp` 21419-21719) neither, so a
  trial always has a choice. "Ready" can only be refused if the capital already holds the lesson (18544-18551):
  impossible, each lesson belongs to one non-recurring trial. The price choice is greyed when unaffordable
  (21449-21452; `CvDLLButtonPopup.cpp` 2357-2367 shows it greyed). Population is never touched.
* **AI** (`CvPlayerAI::AI_eventValue`, `CvPlayerAI.cpp` 20615-21155): a granted building with `iCost -1` is worth
  300 x hammer percent (20716-20731), gold at face value (20670), hurry anger negative (20846). So an AI takes "ready"
  when it can, otherwise pays (prices 2,000-12,000 x speed against 30,000 x speed), and endures only when broke.
* Lessons and markers: `iCost -1`, no `PrereqTech`, `bNeverCapture`, `bNukeImmune`, the eight Sol map categories (the
  capital may be anywhere), no `ObsoleteTech`. Their effects are the player-wide building tags of round 6's spirits
  (`CvPlayer::processBuilding`, `CvPlayer.cpp` 7518-7555 for war weariness, health, happiness).

## 3. The twelve crises (era order = k)

Prices: Atomic 2,000, Information 4,000, Nanotech 6,000, Transhuman 9,000, Stellar 12,000 gold (speed-scaled).
Preparedness asked: Atomic / Information 100 ("Watchful"), later 300 ("Prepared") - YP's level bounds.

| k | era | crisis | ready if any of | endure | lesson (granted by ready / price) |
|---|---|---|---|---|---|
| 1 | Atomic | Nuclear brinkmanship | Signals Intelligence; capstone SHADOW; 4 Bomb Shelters; prep 100 | anger 2 | Direct Communications Link: -10 percent war weariness |
| 2 | Atomic | A pandemic | Modern Health Care; capstone BELL; Centers for Disease Control; prep 100 | anger 2, prep -200 | Pathogen Surveillance Network: +1 health everywhere |
| 3 | Information | The geomagnetic superstorm | Space Weather Forecasting; BELL; 2 Radiation Storm Shelters; prep 100 | anger 2, prep -200 | Storm-Hardened Grid: +3 percent production |
| 4 | Information | The rogue algorithm | E-Government; SHADOW | anger 2 | Market Circuit Breakers: +3 percent gold |
| 5 | Nanotech | The collision cascade | Orbital Debris Remediation; SHADOW; 2 Orbital Debris Sentinel Nets; prep 300 | anger 1, prep -200 | Orbital Debris Accord: +1 trade route |
| 6 | Nanotech | The engineered pathogen scare | Habitat Biosecurity; BELL; 2 Biocontainment Citadels; prep 300 | anger 2, prep -200 | Biosafety Accord: +1 health |
| 7 | Nanotech | The tipping point | Solar Geoengineering; Carbon Capture; BELL; Civilian Climate Corps; prep 300 | anger 2, prep -200 | Tipping Point Watch: +2 percent food |
| 8 | Transhuman | The asteroid | Planetary Defenses; Directed-Energy Deflection; WALL; 2 Planetary Defense Commands; prep 300 | anger 1, up to 3 improvements pillaged | Airburst Safety Code: +1 happiness |
| 9 | Transhuman | The mind that would not stop | Value Alignment; SHADOW | anger 3 | The Off-Switch Compact: +3 percent research |
| 10 | Transhuman | The habitat blowout | WALL; BELL; 3 Hull Integrity Watches; prep 300 | anger 2, prep -300 | Habitat Safety Convention: -5 percent maintenance |
| 11 | Stellar | The replicator accident | Replicator Safeguards; WALL; Nanite Defuser; prep 300 | anger 2, prep -200 | Broadcast Architecture Rule: -10 percent hurry cost |
| 12 | Stellar | The long quiet | Existential Security; BELL; The Lunar Ark | anger 3 | Charter of the Last Term: +5 percent culture |

The guide's list is kept whole; its item "an ozone or climate tipping point" is the climate one (k7) - see 6.
Every alternative names a plan or live technology, a fixed capstone Type, or a LIVE building (verify_df rule;
coordinator 2026-11-15) - DF's own buildings and the Vigil make nobody ready. The texts name the capstones with the
display names staged by CR / CU / CH (read by the generator at each run; a fallback phrase if a name disappears).

**The player's game** (Transhuman era): the offer comes once; crises 1-4 are skipped (two ages behind); 5-7 come
while the Galactic gateway is unknown, then 8-10, then 11-12 after the Galactic gateway: at most 8 crises, one at a
time, each two popups at least 25 + 10 turns apart. Losses fall on the capital only.

## 4. Buildings

| name | class | technology | effect |
|---|---|---|---|
| Mind Containment Vault | ordinary, any world | Value Alignment (cost col 118) | +30 research, +10 espionage |
| Far-UVC Lamp Network | ordinary, any world | Habitat Biosecurity (118) | +3 health, -30 disease, Preparedness 5 |
| Habitat Microbiome Lab | ordinary, space only (hurry 10000) | Habitat Biosecurity (118) | +2 health, +15 research, Preparedness 5 |
| Debris Capture Yard | ordinary, orbital only (hurry 10000) | Orbital Debris Remediation (119) | +25 production, +15 gold, Preparedness 5 |
| Replicator Containment Facility | ordinary, any world | Replicator Safeguards (125) | +30 production, +5 percent production, Preparedness 10 |
| Red Team Office | ordinary, any world | Existential Security (129) | +20 research, +20 espionage, Preparedness 5 |
| The Long Vigil | National Wonder (20,310) | Existential Security (129) | needs the Wall and Bell capstones (count 1, no scaling); +1 happiness everywhere, +30 research, +30 culture, Preparedness 10, +10 research on every Red Team Office and Mind Containment Vault |
| The Filters Faced / The Filters Declined | markers | - | none (record the offer's answer) |
| 12 lessons | granted | - | table in 3 |

Preparedness sources (2 / 5 / 10, behind `USE_PREPAREDNESS`) are DF's under R8-B10; the Replicator Containment
Facility and the Vigil take the large size (late city-scale system / National Wonder, YP block 1).

## 5. Technologies (texts; the weave tool writes the XML)

Value Alignment, Habitat Biosecurity, Orbital Debris Remediation, Replicator Safeguards, Existential Security:
`techs_DF.tsv` (no direct effects). Pedias 120-200 words, written so they do not depend on the arrow the tree draws.

## 6. Decisions and deviations

1. **Overlaps removed (DECISIONS_R8 5)** after a search of every staged batch: the ozone story (JA's Montreal Protocol
   project, CC's Atmospheric Chemistry) -> the crisis is the climate tipping point, the pandemic moved to the Atomic
   era; "Office for Future Generations" is DK's (same name; the subject is also the live FW wonder "Commissioner for Future
   Generations") -> Red Team Office (RAND's red teams, Israel's Ipcha Mistabra of 1973: told by no live or staged
   text - the only grep hits were "Kipchak" and "hundred teams"); CN's AI Safety Institute
   -> the Mind Containment Vault (boxing, not testing institutes); CR's Laser Ablation Station -> the Debris Capture
   Yard (nets, harpoons, magnets); CR's Impact Warning Office (IAWN) -> the asteroid lesson is the Airburst Safety
   Code; CU's Space Weather pedia (Carrington, 1972, Quebec 1989) -> the storm uses October 2003 and July 2012; CU's
   Existential Risk Studies (Russell-Einstein manifesto) -> the offer quotes Einstein's telegram of 1946; CP's Bioethics
   (Asilomar 1975) -> the pathogen texts use the Biological Weapons Convention only; CU / YP (SOLAS 1914) -> the habitat
   lesson uses Apollo 1 and the Sokol suits; CN (Wiener 1960) -> Value Alignment quotes I. J. Good; CR / CU and the
   live Cosmic Perspective already quote Sagan's Pale Blue Dot -> Existential Security quotes Bostrom and the last
   lesson is Drake's L; CR / DG / VB tell DART -> the asteroid trial explains deflection without it; CH / DS / VB tell
   Kessler and Iridium -> the cascade warning uses Kosmos 1408 (2021), the tech pedia keeps Kessler (its plan note).
2. The trial picks the CAPITAL, never a space city: a trial that cannot fire would block every later crisis
   (DA's warn rule waits for it). The habitat and belt crises therefore land their loss on the capital and say so.
3. "Endure" grants no lesson (guide 5.7: the bonus "if the trial was passed").
4. The Vigil is no readiness alternative (coordinator); it needs both capstones, which are alternatives of eight
   crises (WALL: 8, 10, 11; BELL: 2, 3, 6, 7, 10, 12).

## 7. Open / for the bench (DA's probes P7, P8 cover the Python)

* A lesson or marker in a captured capital is lost (`bNeverCapture`); a civilization that loses ACCEPTED and DECLINED
  is offered the choice again (harmless: DA keeps the record).
* `prep>=n` works only if YP's property is readable from Python (DA probe P7); otherwise the other alternatives stand.
* The Lunar Ark (k12) and the Nanite Defuser (k11) are World Wonders: only one civilization can use them.
* Readiness of Atomic crises by technology may be common in a fast game (Signals Intelligence, Modern Health Care are
  mid-Atomic); that is intended - the price and the endure choices carry the drama for the unready.

## 8. Sources (all fetched 2026-11-14/15 unless marked "plan note" = the architect's TECH_PLAN_R8 row, scout-checked)

* Quotations: I. J. Good, "Speculations Concerning the First Ultraintelligent Machine", Advances in Computers 6
  (Wikiquote, I. J. Good: sentence incl. "provided that the machine is docile enough to tell us how to keep it under
  control"); Outer Space Treaty Art. IX (Wikisource); Kessler and Cour-Palais 1978 abstract (NASA NTRS 19780057167);
  Drexler, Engines of Creation ch. 11 (Freitas and Merkle, KSRM 6.3.1); Bostrom 2013 abstract (existential-risk.com);
  Einstein telegram 24 May 1946, NYT 25 May 1946 (Wikiquote, Albert Einstein).
* Wikipedia: Moscow-Washington hotline (20 June 1963 Geneva, 30 August 1963, teleprinters, one-time pad, the pangram);
  Cuban Missile Crisis (U-2 14 October, 16-28 October, B-59 / Arkhipov 27 October, Radio Moscow 28 October);
  Influenza pandemic (1918, 1957, 1968); 2002-2004 SARS outbreak (about 30 countries, contained 5 July 2003);
  COVID-19 pandemic (PHEIC 30 January, pandemic 11 March 2020, vaccines from December 2020); GISRS (1952, 127
  countries); Halloween solar storms 2003 (largest GOES flare, safe modes, ISS shelter, polar flights, Swedish outage
  about an hour); Carrington Event (23 July 2012 near miss by about nine days); FERC Order 779 (16 May 2013, two
  stages; ferc.gov / Federal Register via search); Black Monday 1987 (22.6 percent; program trading contested);
  Trading curb (Brady task force, circuit breakers 1988); 2010 flash crash (2:32 pm, about 36 minutes, about one
  trillion dollars, 75,000 E-Mini contracts, single-stock pauses); Knight Capital (1 August 2012, 440 million dollars,
  about 45 minutes); Kosmos 1408 (15 November 2021, about 1,500 fragments, seven crew sheltered in Soyuz MS-19 and
  Crew-3); 2007 Chinese ASAT test (about 860 km, more than 3,000 fragments); Kessler syndrome; RemoveDEBRIS (launch
  2 April 2018, net 16 September 2018, harpoon 8 February 2019); ELSA-d (22 March 2021, docking test 25 August 2021);
  Laser broom (Phipps, ORION 1990s, 2011/2012 paper); Biological Weapons Convention (10 April 1972, 26 March 1975, 189
  parties May 2025); Tipping points in the climate system (IPCC definition, 2008 list, 2022 assessment: Greenland,
  West Antarctic, coral reefs, boreal permafrost at 1.5 C; critical slowing down); Tunguska event (30 June 1908,
  several million trees); 99942 Apophis (27 December 2004, 1 in 37, Torino 4, ruled out by precovery images,
  31,600 km on 13 April 2029); Chelyabinsk meteor (18 m, 400-500 kt, 1,491 treated, mostly glass); AI capability
  control (boxing, oracles, two 2012 papers, Orseau and Armstrong 2016); I. J. Good (Bletchley Park with Turing,
  1965, intelligence explosion); Soyuz 11 (crew, valve, only deaths in space); Spektr (25 June 1997, hatch, cables);
  Apollo 1 (27 January 1967, crew, pure oxygen, plug hatch; Block II hatch under five seconds, 60/40 mix, materials);
  Sokol space suit (after Soyuz 11, Soyuz 12 on 27 September 1973); Fermi paradox (1950 lunch, Konopinski, Teller,
  York); Great Filter (Hanson 1996, revised 1998); Drake equation (1961, Green Bank, L); Red team (RAND, Ipcha
  Mistabra 1973); Biosphere 2 (1991-1993, 20.9 to 14.5 percent, concrete); Far-UVC (222 nm, KrCl, Columbia 2018);
  Ultraviolet germicidal irradiation (254 nm, harmful to skin and eyes); Mir (moulds behind panels and in the
  air-conditioning, the smell).
* Plan notes (not re-fetched): Bostrom 2014, Russell 2019, corrigibility 2015, debate 2018 (Value Alignment);
  sewage surveillance of COVID-19 and the mirror-bacteria warning in Science, December 2024 (Habitat Biosecurity;
  the latter also seen on jcvi.org / thebulletin.org via search); Foresight Guidelines 1999-2000 and Freitas 2000
  (also KSRM 5.11, fetched); Ord's "existential security" (The Precipice, 2020).
* Not used because unverifiable or owned elsewhere: Sagan's "technological adolescence", Wiener 1960 (CN), Asilomar
  (CP), SOLAS (CU, YP), Carrington / Quebec (CU), DART (CR, DG, VB), IAWN / PDCO (CR), Montreal Protocol (JA, CC, DC).

## 9. Revert

Delete `Assets\Modules\Horizons\Horizons_DF_*` and `Assets\XML\GameText\Modules\Horizons\Horizons_DF_CIV4GameText.xml`;
DA's tables skip missing Types. A save holding lessons or markers then loses those buildings (module content gone).
