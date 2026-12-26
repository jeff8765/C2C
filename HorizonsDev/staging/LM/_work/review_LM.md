# Review of batch LM (the Mirror) - r11-rev-t6, 2026-11-28, on the FINAL plan

All changes are in `_work\gen_lm.py` (marked `review r11-rev-t6`) and `_work\verify_lm.py`; the staged files are what
the generator writes. Original state copied to the scratchpad before the first change.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_lm.py` | 3 PROVISIONAL at hand-back | `plan source: plan`, no PROVISIONAL line; 12 buildings (8 REG incl. 3 orbital, 3 WW, 1 NW), 0 units, 60 text keys, 22 art rows, 1 re-home |
| `validate_r11.py` | ERRORS 11, WARNINGS 7 (the author's files on the final plan) | **ERRORS 0, WARNINGS 0** |
| `verify_lm.py` | (old prices; old capstone rule) | **0 problems** (now also: capstone within 0.97-1.10 x the rule; WW above 1.6 x the era median is a problem) |
| `names_r11.py --batch LM` | 0 clashes | **0 clashes** |

Plan cells: Gymnasia 46 (Classical), Barbering 59, Dentistry 60 (Medieval - decision 12: Dentistry keeps its true dates,
al-Zahrawi to Morton 1846; no text names its era), Physical Culture 91 (Industrial), Plastic Surgery 117 (Atomic),
Microgravity Fitness 151 (Nanotech). Spares not placed. Two of six technologies carry `iHealth:1` (= one third).

## 2. Rulings applied

- **Re-homes** (`rehome_check_r11.py` on the final plan):
  - Barber-Surgeon (round 8 MB unit) Battlefield Medicine new 64 -> Barbering new 59: **SAFE-EARLIER**, nothing
    stranded - KEPT. It also repairs the unit's window: its upgrade target, the live Surgeon, comes at Elixirs and
    Tonics (new 71) - 7 columns from Battlefield Medicine (under the 8-column rule), 12 from Barbering. The Doctor keeps
    its second target (Surgeon), so the earlier arrival hides nothing.
  - Plastic Surgery Clinic (core) Modern Health Care new 105 -> Plastic Surgery new 117: SAFE-LATER but 12 columns
    later; the author's own condition rejected 106 or later - **WITHDRAWN**.
- **Capstone** Royal Central Institute of Gymnastics: trimmed EXACTLY to `tools\capstone_plan.py`'s rule (investment
  = prerequisite wonders + own iCost; prerequisites are ordinary buildings): 1.5 x 1740 x Industrial median 5.63 / 1000
  = 14.7. Was about 42, now **14.4** (0.98 x): +1 research on every Palaestra, +1 gold on every Barber's Bathhouse, +1
  culture on every Gymnastics Hall. The player-wide "+1 happiness in every Gymnastics Hall", own +2 health / +3
  culture and education went. `bForceNoPrereqScaling 1` after `PrereqAmountBuildings` (round 8's CAPSTONE_BELL, CU):
  3 + 2 + 2 on the Giant map. Name: the historical institute (today GIH) - kept.
- **World Wonders** (value / need at the final prices): Gymnasium of Pergamon 16.6 / 13.4 (1.24 x), Wat Pho 32.3 /
  29.4 (1.10 x), Queen's Hospital, Sidcup 46.0 -> **53.6 / 53.0** (happiness 2 -> 3, research 2 -> 4; it fell under the
  Atomic median at its final price). No empire-wide line on any of them.
- **Three orbital buildings, 7 health in all** (decision 10): each is under the Nanotech cap (happiness + health <= 4),
  but one thread giving a megacity 7 health + 2 happiness is about twice what the other threads' space lines give.
  Trimmed to **5 health**: Resistive Exercise Bay 3 -> 2 health (+1 happiness, Athlete slot), Bone Density Clinic 2
  (research 10, Doctor slot), Short-Arm Centrifuge 2 -> 1 health (+1 happiness, pop-40 one-time gate). Sums now
  3 / 2 / 2 of 4; no percent modifier, no food.
- No units (unchanged).

## 3-4. Facts and quotations

Sources: helper report `research\factfetch\fetch_031_a311d19e35.md` (WAT PHO, SIDCUP, ...) and my fetches
(en.wikipedia raw: Harold Gillies, Henry Tonks, Peter Medawar, Barber, Ambroise Pare, Pergamon, Skylab).

| item | finding | text now |
|---|---|---|
| Microgravity Fitness quote (Hippocrates, Regimen) | NOT FOUND (report item 16b) | the confirmed Juvenal line: "You should pray for a sound mind in a sound body." (Satires X 356; report 16a) |
| Barbering quote (Pare) | en.wikipedia: "Je le pansai, Dieu le guerit" ("I bandaged him and God healed him"), his notes on Captain Rat, Piedmont 1537-1538 | "I bandaged him and God healed him."; source cell corrected |
| Tagliacozzi quote | report item 13's wording ("rebuild", no "of the face") | the text already had it; source cell records the check |
| Xenophon, Much Ado, Locke | confirmed (report items 16c, 16d, 16f - the Xenophon part used is the verbatim part) | unchanged |
| Wat Pho inscriptions | on GRANITE slabs; Memory of the World listing 21 February 2008 | "granite slabs"; "listed ... in 2008"; splash brief too; "near the Chao Phraya" (not found) removed |
| Varro / Pliny, 300 BC | NOT FOUND; en.wikipedia "Barber": from the Greek colonies of Sicily, 296 BC | "said to have come to Rome from the Greek cities of Sicily around 300 BC" |
| Tubed pedicle at Sidcup (tech pedia, Sidcup pedia) | NOT FOUND on the Gillies / Sidcup pages | removed |
| Henry Tonks at Sidcup | CONFIRMED (en.wikipedia "Henry Tonks": pastel drawings of facial injury cases for Gillies at Sidcup) | kept, reworded |
| "mirrors were kept from the wards", "many went through dozens", the wooden huts | not on the pages | removed |
| Sidcup opening | 18 August 1917 (Sidcup page) vs June 1917 (Gillies page) | "opened that year" (1917) - no day |
| Gibson and Medawar 1943 | NOT FOUND; Medawar page: wartime skin-graft research for the wounded, "father of transplantation" | "Peter Medawar's wartime research on skin grafts ... became the beginning of transplant immunology" |
| Sandow's "Great Competition" | name NOT FOUND; contest at the Royal Albert Hall 1901 with Conan Doyle as judge confirmed | "a contest of physiques in 1901"; GP note too |
| Pergamon "one of the largest", gymnasiarch inscriptions | not found; en.wikipedia "Pergamon": large gymnasium of the 2nd century BC, three terraces, boys' gymnasium below, roofed stadium, palaestra with a (Roman) lecture hall, Roman baths | "a great gymnasium, laid out on three terraces", roofed running track, Roman lecture hall and baths; strategy no longer "the greatest" |
| Skylab cycle ergometer and treadmill | page: a bicycle, and astronauts could jog around the water tank | rewritten to the page |
| Bone loss | "about 1 to 1.5 percent a month" (report 14) | already so |
| ARED installed 2009 | (report 14) | the text gives no date - nothing to correct |
| AGBRESA 2019 (Cologne) | NOT FOUND (report 15) | "Bed-rest studies on Earth have tested short daily rides" |
| the 2013 bisphosphonate study | not checked | rewritten without date or result |

## 5-7. Text rules, engine sense, art

ASCII, no percent sign, word windows (verifier prints them: all inside). No "leads to" / "grew out of" an arrow
neighbour (the "grew out of it" of the Tooth-Drawer's Booth is about trades, not technologies); no era names for its
own technologies (Barbering's "medieval Europe" is history, not the label). Museum-label tone for war wounds kept. Engine:
gates read against live neighbours (Trading Post / Shopping District chain of the live Barber Shop, the Hospital chain,
river gate for Wat Pho, one-time population gates); orbital buildings CISLUNAR + SOLAR_SYSTEM, hurry 10000. Art: 22
rows, briefs with shape, material and setting.

## Open / for the coordinator

- The Barber-Surgeon re-home changes round 8's staged MB unit line at install (`rehome_apply`), as the author wrote.
