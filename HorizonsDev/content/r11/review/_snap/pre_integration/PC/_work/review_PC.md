# Review of batch PC - wonders of East and Central Asia (r11-rev-w1, 2026-11-28)

Brief: `content\r11\REVIEW_BRIEF_R11.md`; task: the three claims the author removed stay out; FAST stays with PC
(decision 10, "PC / RZ"). Every change went through `_work\gen_pc.py` (lines marked `review r11-rev-w1`); no
generated file edited by hand; no Type or art id changed.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_pc.py` | 20 WW + 4 NW; `FALLBACK: HZ_FAST_TELESCOPE stands on TECH_EXOPLANET_DISCOVERY` | 20 WW + 4 NW; no FALLBACK / PROVISIONAL line (the plan now holds TECH_HZ_MULTI_MESSENGER_ASTRONOMY) |
| `names_r11.py --batch PC` | 0 clash(es) | 0 clash(es) |
| `validate_r11.py staging\PC` (now with city names and space caps) | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 0 |
| `verify_pc.py` | VERIFY PC: ERRORS 0 WARNINGS 0 | VERIFY PC: ERRORS 0 WARNINGS 0 |

The newer validator found nothing new in PC. Note: the architect saved a new partial plan at 07:26 while this
review ran; a verifier run between that save and the next generator run reported FAST's price as stale - the
re-run of `gen_pc.py` fixed it (FAST: TECH_HZ_MULTI_MESSENGER_ASTRONOMY, cost_col 95, 15,750 hammers, Information,
value 3.73 against the median 3.49).

## 2. Rulings

- **Trans-Siberian Railway.** `iGlobalTradeRoutes` 1 (a trade route in every city) on an Industrial World Wonder:
  no live Industrial World Wonder does the same (scan of every installed building file; the only Industrial
  carrier is round 1's legacy National Wonder Interoceanic Canal Authority). Made LOCAL, as PA's Hejaz Railway:
  +2 trade routes, +50 percent trade route yield, production 4 -> 6, gold 6, Great Merchant 2; value 6.17 -> 5.88
  per 1,000 (Industrial median 5.63). Strategy text rewritten.
- **South-North Water Transfer** +1 health in all cities (Information): live precedents of the same era Proetomic
  Encyclopedia (+2) and CRISPR Toolkit (+1) - kept, named in the notes.
- **Value window.** All World Wonders between 1.03 x and 1.46 x their era's median (highest Hwaseong 1.45: city
  defence, which the model values high; FAST now 1.07).
- **Removed claims stay out**: the seoeol appointments at Kyujanggak, the settler numbers of the Trans-Siberian,
  the founding year 738 of the Hanlin Academy - none is in a text.
- **FAST** stays with PC on the Dome thread's Multi-Messenger Astronomy (one wonder per technology in this batch).

## 3. Facts

The author's fact check (`factcheck_PC.md`) re-checked every claim against two sources; no line REVIEW / VERIFY;
one detail was marked "from memory" in the notes. Re-read of all 24 texts for claims outside that table, checked
in helper report `content\r11\research\factfetch\fetch_060_a480de19e7.md`:

| wonder | claim | finding | text now |
|---|---|---|---|
| Kyujanggak | printed new editions "in newly cast metal type" (memory) | NOT FOUND on the Kyujanggak page | "printed new editions and debated policy" |
| | 1776, Changdeok Palace; Ganghwa branch 1782 | CONFIRMED | kept |
| FAST | "construction was declared complete on 25 September 2016" | page: first light 25 September 2016, fully operational January 2020 | "the telescope saw first light on 25 September 2016" |
| | "hundreds of new pulsars" | more than 1,000 by November 2024 | "more than a thousand new pulsars" |
| | 4,450 panels; Nan Rendong (d. 2017) | CONFIRMED | kept |
| Akademgorodok | institutes (mathematics, nuclear physics, hydrodynamics, cytology and genetics, economics); Lavrentyev first chairman | CONFIRMED | kept |
| | "known in the 1960s for a freer intellectual life" | page: freedom "during the early years", curtailed in the 1970s | "known in its early years for a freer intellectual life" |
| Shanghai Tower | city of about 25 million | CONFIRMED (24.9 million, 2023) | kept |
| Hong Kong-Zhuhai-Macao Bridge | "opened on 23 October 2018" | inaugurated 23 October, open to the public 24 October | "inaugurated on 23 October 2018" |
| | about 55 km; longest sea crossing; hours to under an hour | CONFIRMED (about 4 hours to 30-40 minutes) | kept |

## 4. Quotations

None (no technology quote or epigraph in a wonder batch).

## 5. Text rules

ASCII, no percent sign, no markup, no era names, no "leads to", Strategy texts without numbers. Living faiths
(Meiji Jingu, the Spring Temple Buddha, the Yasawi shrine, the Mogao and Yingxian Buddhist sites) are described
from their own self-descriptions and neutral references. No living private person (Nan Rendong d. 2017). Item
names: no company or living body - Kyujanggak (the historical royal library; today's institute at Seoul National
University is named only in the text), Hanlin Academy and Iwakura Mission (historical), Tanegashima Space Center
and FAST Radio Telescope (facilities named for their place and instrument, not for the operating agency).

## 6. Engine sense and art

Tags read against live use: `iSpaceProductionModifier` (12 live uses), `iBombardDefense` (67), the one-time
`ConstructCondition` population gate (Shanghai Tower), `bRiver` / `bWater`; no space building, no food or
population gift beyond the canal / water-transfer food yields of live irrigation wonders. Art: the briefs lacked
the "era; place;" start that ART_BRIEF_R11 4 asks for - FIXED in the generator (a `PLACE` table; the era is the
item's `era`, which `verify_pc.py` checks against the technology). Silhouettes differ (cliff of caves / canal with a
stone spur / dragon jar / shallow arch bridge / wooden pagoda / silver tree / unfinished portal with ribbed dome /
book and type / three portals / gate pavilion / brick mill hall / train in birch forest / torii in a forest /
rocket on a seaside pad / suspension bridge / dish in karst hills / bridge diving into an island / concrete
channel / twisting tower / standing Buddha; NWs brush and inkstone / pavilion by a pond / paddle steamer /
institute in birches). The Akashi Kaikyo Bridge and PA's Bosphorus Bridge are both two-tower suspension bridges
over a strait (different batches; their splash briefs differ in setting - typhoon strait and island vs a city of
domes and minarets).

## 7. Open - re-run after the plan is final

One item stands on a round-11 technology: FAST on TECH_HZ_MULTI_MESSENGER_ASTRONOMY (RZ; plan cost_col 95,
Information, new-grid column 132 in today's partial plan). When `TECH_PLAN_R11.final` exists: run `gen_pc.py` (no
FALLBACK line expected), `validate_r11.py staging\PC`, `verify_pc.py`; if the plan moves Multi-Messenger Astronomy
to another era, change FAST's `era` in the table (the verifier then checks the value against that era's median).
If the plan drops it, the generator falls back to TECH_EXOPLANET_DISCOVERY by itself.
