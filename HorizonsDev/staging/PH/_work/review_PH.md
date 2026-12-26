# Review of batch PH (wonders of the Solar System) - r11-rev-w2, 2026-11-28

Brief: `content\r11\REVIEW_BRIEF_R11.md`. All fixes made in `_work\gen_ph.py` and re-generated; `notes_PH.md` (new
section 7, the value reason) and `_work\factcheck_PH.md` (reviewer section) extended by hand.
`TECH_PLAN_R11.final` does NOT exist yet; every PH technology is live (core or round 7/8), see section 7.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_ph.py` | 24 written, no PROVISIONAL line | same |
| `names_r11.py --batch PH` | 0 clashes | 0 clashes |
| `validate_r11.py staging\PH` | ERRORS 0 WARNINGS 6 (Earth Ring R9-M1 + R9-C2; R11-WORDS on the 4 National Wonders, 132-138 words) | ERRORS 0 WARNINGS 2 (the two Earth Ring lines, both ruled acceptable) |
| `verify_ph.py` | errors 0, warnings 1 (Earth Ring megastructure price) | same |

**The space caps (R11-SPACE)**: this was the first real run of the caps on PH. The validator applies round 9's price (R9-C1/C2),
shape (R9-S1..S6) and effect rules (R9-E1..E16 with the per-era caps, R9-P1, R9-GB1/GB2, R9-K2, R9-W6) to every
off-Earth building (`validate_r11.py --rules`) and found NOTHING beyond the two Earth Ring lines; named-world categories are
reported as allowed notes (decision 10). Checked by hand too: one percent modifier at most per building (Liquid
Mirror, Float Railway, Fission Yard, Orion, Panspermia, Photon Rocket, Collider: 10 each); +1 trade route on two
wonders only; one per-citizen line (Moon Museum, culture 0.5, the round-9 exception for culture); no food, no
population, no free units or techs.

## 2. Rulings (decision 10 PH + general)

- Named-world categories (LUNAR 4, MARTIAN 3, VENUSIAN 1, TITANIC 1) - allowed; each thing belongs to that world.
  Never GALACTIC, no colony core: confirmed.
- **Earth Ring**: CISLUNAR alone without a terrain gate - allowed ("near-Earth only"); its 1.25 x megastructure
  price is the round-9 megastructure exception. The two remaining validator warnings are exactly these.
- **Word windows**: the 20 World Wonders are real proposals (90-160 allowed; 120-143 words). The 4 National Wonders
  are institutions, judged by the 60-110 window: trimmed to 106-110 words (Darian Calendar, Office of Planetary
  Protection, Moon Tree Grove, Planetary Gazetteer).
- **Value window**: Transhuman 1.03-1.41 x, Stellar 1.01-1.22 x the core median. The seven **Nanotech** wonders are
  2.8-4.1 x the core Nanotech median (1.64) - kept, with the reason now written in `notes_PH.md` section 7: the core
  Nanotech median is a dip between Information 3.49 and Transhuman 5.50; capping at 2.6 would make them worse per
  hammer than Information-era Earth wonders; they sit at 1.03-1.50 x the pack's installed Nanotech space wonders
  (median 4.53; Aragoscope 5.24, Von Braun's Wheel 5.45, Canadarm 5.96, Selenopolis 6.36). **For the coordinator**
  (see the hand-back): accept this reason, or rule that Nanotech wonders be trimmed to 2.6 per 1,000 (that halves
  them).
- **Empire-wide effects** and live precedents of the same era: `iGlobalHappiness 1` - Common Heritage Fund
  (Nanotech: Oberth's Mirror, Grand Skyhook Terminus +1), Gravity Tractor (Transhuman: Shipwrights' Crown +1, Great
  Lightsail Regatta +2), Earth Ring (Stellar: Chamber of Hulls, Earth Shepherds +1, many +2); `iGlobalHealth 1` -
  Martian Magnetic Shield (Transhuman: Friedlander SkyShade +1, Vernadsky Biosphere +2), Office of Planetary
  Protection (Transhuman, same), Super-Greenhouse Works and Earth Ring (Stellar: Snow Line Aqueduct +1, Earth
  Shepherds +2).
- Capstone, unit, re-home rulings: none in this batch.

## 3. Facts (the 8 single-source rows and the memory rows of `factcheck_PH.md`)

Checked by page fetches (English Wikipedia, USGS planetary names, 2026-11-28, verbatim text):

| claim | finding | text now |
|---|---|---|
| LCRT: "In 2020 Bandyopadhyay ... proposed to NIAC"; 1 km dish in a 3-5 km crater | Phase II 2021 confirmed, Phase I year and "PI" not on the page; 1 km in a crater "over 3 km"; > 10 m waves; DuAxel rovers | "In the early 2020s Saptarshi Bandyopadhyay and his colleagues at JPL, supported by NIAC, worked out a dish about a kilometre across ... in a far-side crater more than three kilometres wide by robot rovers" |
| Electric sail: "In 2004 Janhunen published in JPP"; tethers 20 km; ESTCube-1 2013 | page: conceptualised 2006 (cites the 2004 JPP paper); 20 km confirmed; ESTCube-1 (May 2013) carried the test, which FAILED | "In the 2000s ... proposed"; "ESTCube-1 carried a first tether test in 2013, though the test failed" |
| Moon Agreement 5 December 1979, in force 11 July 1984, common heritage, regime, equitable sharing; no great space power a party; Pardo 1 November 1967 | 1979 + 1984 + heritage + regime + sharing + parties + Pardo CONFIRMED; the day 5 December and "about to become feasible" only in the summarised part | "endorsed by the General Assembly in 1979"; "govern their use by an international regime" |
| Titan: TSSM 2008-2009 carried a balloon | CONFIRMED (hot-air balloon + lake lander); radioisotope heating is in the title of the authors' 2007 IEEE paper (author's source) | kept |
| 'Oumuamua 19 October 2017, Pan-STARRS; Borisov August 2019, amateur; Lyra; Comet Interceptor 2019, waits parked | CONFIRMED; "within weeks" for Lyra not dated | "Soon after the first" |
| Planetary protection: COSPAR 1958; Viking baked more than a day before leaving in 1975; Apollo three weeks' quarantine | COSPAR year differs (page: 1959 "newly formed"); Viking 30 h at 112 C (still more than a day); quarantine confirmed, 21 days not on the page | no year for COSPAR; "heat-treated for more than a day before they left for Mars"; "the first astronauts back from the Moon were kept in quarantine" (and trimmed to 106 words) |
| Gravity tractor: Lu and Love, Nature, November 2005, 20 t, canted exhaust; asteroid "a few hundred metres across" | all CONFIRMED except the size (the worked example is about 100 m) | size dropped |
| Orion: 1958 San Diego, Taylor, Dyson; Ulam and Everett 1955; ARPA then Air Force; Point Loma 1959; PTBT 1963; "work stopped in 1965" | CONFIRMED except the end: the page says cancelled in 1964 (other accounts 1965) | "the work stopped in the middle of the decade" |
| Super-greenhouse: Lovelock and Allaby 1984 "imagined factories"; Gerstell et al. PNAS 2001; Marinova, McKay, Hashimoto 2005 | book + CFCs confirmed (the page ties it to CFCs delivered by rockets, not factories); Gerstell CONFIRMED; Marinova not found | "imagined warming Mars with chlorofluorocarbons"; "later studies calculated ..." (no names) |
| Saenger: photon rocket theory "in 1953"; mirror flaw; rocket planes in the 1930s | 1930s CONFIRMED; the pages give his photon-rocket work as 1956 (the author cites a 1953 paper): disputed | "In the 1950s"; "pass through any known mirror" |
| Gazetteer: WGPSN "since 1973"; USGS gazetteer; Venus women / goddesses; Mercury artists, musicians, writers; Io fire / thunder gods; Mars scientists and towns | all CONFIRMED except the 1973 year (not found) | year dropped (and trimmed to 109 words) |

Everything the author marked confirmed with two sources stands. Names of living scientists appear only as the
authors of their published proposals (the round's rule for real proposals); the Moon Museum names its organiser
Forrest Myers for the same reason.

## 4. Text rules

ASCII (the generator refuses anything else; S&#228;nger as an entity), no percent, no markup; no text ends on
"leads to"; era words: "the Stellar era" appears on three Stellar-era technologies (Earth Ring, Moon Museum, Photon
Rocket) - all on live Stellar technologies, so no plan can contradict them. Project Orion's text gives no weapon
detail (museum-label rule).

## 5. Engine sense

Each entry read against a live round-9 space World Wonder (`BUILDING_HZ_FIFTEEN_HOUR_WEEK`): same shape - cost
ratings 2/0/1/3, `iHurryCostModifier 10000`, `iAsset 20`, `iConquestProb 100`, `bNukeImmune`; National Wonders 1/0/0/1
(count and materials 0, PRIMER 4.2), `bNeverCapture`, `iAsset 10`. Map categories: orbital = exactly CISLUNAR +
SOLAR_SYSTEM; named worlds alone; the Earth Ring CISLUNAR. Tags all live-used; specialists and great people live types;
prices = rule_WW / rule_NW at cost_col (Earth Ring 1.25 x). No food, no population.

## 6. Art requests

48 rows, all with shape, material and setting. Three icons sharpened so that silhouettes differ: the Lunar
Liquid-Mirror Telescope is now a low side view of a silver pool with a tall mast (it read like the top-down crater
radio dish); Project Orion stands upright on its plate; Saenger's Photon Rocket lies horizontal with a sideways beam
(both read like the Umbrella Ships' disc-on-a-ship).

## 7. Open / to re-run after the plan is final

- Every PH technology is live: 18 priced from `content\r7\cost_columns.tsv`, 6 from round-8 rows of the plan
  (`TECH_HZ_ARTIFICIAL_MAGNETOSPHERES`, `_COMET_HARVESTING`, `_HABITAT_BIOSECURITY`, `_LIVING_HERITAGE`,
  `_PLANETARY_SUNSHADES`, `_EMBRYO_COLONIZATION`; earlier rounds' rows are frozen). Re-run `gen_ph.py` +
  `validate_r11.py staging\PH` after the final plan only as a check (no price should move). Photon Rocket (1.02 x)
  and Circumlunar Collider (1.01 x) sit just above the Stellar median: look again if the medians are re-tuned.
