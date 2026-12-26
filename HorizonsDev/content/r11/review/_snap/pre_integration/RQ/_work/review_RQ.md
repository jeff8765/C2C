# Review of batch RQ (the Quest) - round 11, r11-rev-t5, 2026-11-28

Plan FINAL. Generator `gen_rq.py` (pre-review copy `gen_rq.py.pre_review`), verifier `verify_rq.py`
(`verify_rq.py.pre_review`).

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_rq.py` | `PROVISIONAL: TECH_HZ_CREWED_OUTER_PLANET_EXPEDITIONS` | no PROVISIONAL line; 12 buildings, 2 units, 62 texts, 23 art rows |
| `names_r11.py --batch RQ` | 0 clashes | 0 clashes |
| `validate_r11.py staging\RQ` | ERRORS 2 WARNINGS 5 (unknown tech x2, R9-M3 Callisto gate, 4 orphan text keys) | ERRORS 0 WARNINGS 1 (the accepted R9-M3 Callisto gate) |
| `verify_rq.py` | ERRORS 1 WARNINGS 2 (Bathysphere below the Atomic median) | ERRORS 0 WARNINGS 2 (capstone on technology 2 of 5 - ruled acceptable; the balloon's upgrade - checked below) |

`gen_rq.py` now compares its table with the plan only once the marker exists (a dropped draft row has no texts).

## 2. The dropped technology (Crewed Outer-Planet Expeditions) and the rulings

- Its four texts are gone (the Nansen quotation with them). The thread's latest remaining technology is **Analog
  Missions** (Information, x 137, cost column 98); no space city exists that early. The two Jovian buildings (Callisto
  Base Camp, Telepresence Station) moved there as buildings that WAIT: each also carries `TechTypes` =
  `TECH_DEEP_SPACE_COLONIES` (live, x 153, Transhuman, cost column 111) - the technology from which deep-space
  (outer-system) colonies exist (ROUND9_GUIDE 2; the earliest Jovian-only live buildings, FutureBuildings5's, also
  wait at x 139). So the buildings appear in the pedia under Analog Missions but cannot be built before Deep Space
  Colonies. **Price** = the rule at cost column 111 (REG 5055; the generator's `cost()` takes the most advanced of
  PrereqTech and the AND technologies); **caps** = Transhuman ordinary (commerce 35 of 60, production 10 of 15,
  health 2 of 5, one percent of 3, 1 of 2 slots) - `verify_rq.py` now caps a waiting building by its later era.
  Analog Missions' Strategy names them "once Deep Space Colonies opens the outer system". Honest: Analog Missions is
  exactly the rehearsal for such outposts, and nothing is judged against Information-era caps.
- **Callisto terrain gate** kept (decision 13; live FB5 Callistan Staging Yard and BY use the same). The validator's
  R9-M3 warning for it is the accepted one.
- **Capstone** International Polar Commission stays on Polar Exploration (ruling); trimmed to the capstone rule EXACTLY by `tools\capstone_plan.py`'s model (investment = own iCost + the iCost of prerequisite WONDERS, `capstone_scan.py`; a thread capstone's prerequisites are ordinary buildings, so investment = own 1740): target 1.5 x 1740 x 5.63 / 1000 = **14.69**; was 45.04 (the author's 39.0 counted the prerequisite buildings), now **15.00** (1.02): every Polar Institute and Hyperbaric Chamber +1 research (its prerequisites) and 1 Great Scientist point remain; the lines on the four other thread buildings, own research / culture and education were removed; Strategy and hint say so. `bForceNoPrereqScaling 1` added (see RR's review). The name is the historical body (1879-1880s, no longer exists).
- **Epigraphs**: Paul Bert's title page (1878) and the Excelsior III plaque (confirmed on Wikipedia "Project
  Excelsior", which cites Stratocat 2010) are kept and marked "Honest epigraph" in `techs_RQ.tsv` and notes 8.
- **Stratospheric Balloon** window on the final grid: Stratospheric Ballooning x 115 (after the order repair) ->
  Recon Drone (Unmanned Air Vehicles) x 123 = 8 columns: meets the rule exactly. The Drone also needs a Secret Army
  Base the balloon does not, so in practice longer. Research Submersible: no upgrade target.
- **Bathysphere** was 4.18 per 1,000 against the Atomic median 5.24 (verifier ERROR): research 12 -> 17 and every Deep
  Submergence Laboratory +2 -> +3 research; value 53.2 against 53.0 needed (1.00 x). Capanna 1.58 x, Fram 1.30 x
  (Industrial) - inside 1.6.
- World Wonder quota with T = 5: round(2.5) - the thread keeps its three (one per technology, none on Analog
  Missions); the verifier rounds half up.
- No re-homes; no empire-wide line without precedent (only per-thread-building research on the capstone and wonders).

## 3. Facts and quotations

Sources: the helper reports `research\factfetch\fetch_026/029/030_a3c18d79cd.md` (Margherita Hut etc.) and pages I
fetched (Wikipedia raw text: Margherita Hut, Callisto (moon), Sphinx Observatory, Project Excelsior, Georg von
Neumayer, Karl Weyprecht; Wikiquote William Beebe).

| item | finding | change |
|---|---|---|
| Capanna Regina Margherita: 4,554 m, Punta Gnifetti, opened 18 August 1893 with the Queen, prefabricated and carried up by mule and men, Mosso, Istituto Mosso 1907, weather station 1899, new hut 1980 | all confirmed (Margherita Hut page; the helper had found no Mosso date - the text gives none) | none |
| Fram, Bathysphere, Zenith 1875, Piccard 1931, Explorer II 1935, Excelsior III 1960, Genetrix, Alvin, Trieste, analog stations (Mars-500, MDRS, HI-SEAS, Concordia, Biosphere 2), SPRI / AARI 1920, IPY 1882-83 (11 nations, 12 + 2 stations) | confirmed by the helper report | none |
| International Polar Commission 1879 by Neumayer and Weyprecht; Graz address 18 September 1875 | confirmed (Neumayer, Weyprecht pages) | none |
| HOPE 2003: Callisto chosen, propellant, low radiation, remote exploration of Europa, crewed mission possible in the 2040s; flux about 300 times lower than at Europa | confirmed (Callisto page; the helper had these only from a summary) | none (the 2040s sentence left with the dropped technology's pedia) |
| Sphinx Observatory 1949 K-meson plates | confirmed | none |
| Eads Bridge deaths | the page disagrees with itself (15 / 12) | the text gives no number (already) |
| Beebe, Half Mile Down (1951) p. 148 | wording confirmed on Wikiquote | none |
| Cherry-Garrard (Introduction p. xvii), Byrd (Alone ch. 2) | confirmed (helper) | none |
| Analog Habitat: FMARS "the first of its kind" | contradicts Biosphere 2 (1991) named in the Analog Missions pedia | "One of the first built for Mars" |

Era words: none name an era. No "leads to" / "grew out of" claims; the plan's arrows into Pressure Physiology,
Polar Exploration and Analog Missions are LAYOUT arrows and no text names them.

## 4. Engine sense, art

Space buildings: JOVIAN (named world, allowed), hurry 10000, ratings 1/1/1/1, conquest 66, no food, no per-citizen
tag, one percent modifier on the Telepresence Station only; `TechTypes` sits right after `PrereqTech` (schema order).
Art briefs: one line each; the two space buildings differ (ice-banked modules on a plain / a control room with
screens). The dropped technology's icon row is gone.

## 5. Open

- Coordinator: `bForceNoPrereqScaling` (same note as RR).
- Validator after the review: `ERRORS: 0  WARNINGS: 1` (R9-M3, accepted); re-run on the final files after the capstone trim:
  same result; `verify_rq.py` ERRORS 0 WARNINGS 2 (both explained above).
