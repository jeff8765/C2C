# Batch KT - the Earthworks thread (round 12 "Worldwright", Act I) - notes (agent r12-kt, 2026-12-01)

22 technologies woven into the main tree (14 Earth, 8 Sol), from `content\r12\plan\techs.tsv` (CONTENT_PLAN_R12 B,
DECISIONS_R12 11). Nothing under `Assets` was touched; the game was not started.

## Files

| file | what |
|---|---|
| `_work\gen_kt.py` | THE generator: one table (`TECHS`) with every name, advisor, flavour, effect, text, quotation source and icon brief; `python gen_kt.py` writes the files below and runs the batch's checks; `--check` only checks |
| `XML\GameText\Modules\Horizons\Horizons_KT_CIV4GameText.xml` | 88 keys: `TXT_KEY_TECH_HZ_<N>`, `_PEDIA` (143-186 words), `_QUOTE` (`"..." - Author`, <= 220 characters), `_STRATEGY` (one sentence, no numbers) |
| `_work\techs_KT.tsv` (+ copy `techs_KT.tsv` at the batch root) | the weave's author table (`type advisor flavors effects quote_source`, read by `content\r12\weave\techweave.py emit` from the ROOT copy) plus name, era, column, row, cost, OR, AND, required_by copied from `TECH_PLAN_R12.tsv` |
| `_work\art_KT.tsv` (+ copy `art_KT.tsv` at the root) | 22 icon requests `hz_tech_<name>` in round 11's format, one clear object on a plain ground, 64 px |
| `_work\factcheck_KT.md` | every quotation and fact with the fetched source |
| `content\r12\plan\tech_types_KT.tsv` | the published Type list (type, name, column, row, era) - fixed, do not rename |
| `content\r12\weave\` | the weave of generation r12 (`WEAVE_R12.md` = the report) |

There is no module XML in this batch: the tech entries are the weave's (`content\r12\weave\out`, batch TX's file
`Horizons_TX_CIV4TechInfos.xml` + the core patch), exactly as round 11's threads.

## Effects (3 of 22, whitelist)

River Regulation and Soil Mechanics `iWorkerSpeedModifier:5`; Ship Canals `iGlobalForeignTradeModifier:5` - as the plan.

## Decisions I took (the brief: "choose the nearest legal one and record it")

1. Cells: 12 of the plan's columns kept; 10 moved to the nearest legal cell, four of them into another era
   (Windmill Drainage Medieval, Building with Nature and Albedo Modification Atomic, Solid-State Greenhouse Transhuman;
   precedent DECISIONS_R11 12: a tech's era is judged by its neighbours, the texts keep their true dates). Reasons per tech:
   `content\r12\weave\WEAVE_R12.md` section 3 and `weave_src_r12.py`.
2. Ten techs take over an installed arrow (form a); their new dependents are partly odd as history (Steam Dredging ->
   Refining, Ship Canals -> Artillery, River Basin Planning -> Conglomerates, Desert Reclamation -> Recycling) because the
   tree has no clean cell left in those columns. They are layout requirements; no text claims a link.
3. Installed pack techs gain an AND icon (8 AMENDMENTS: Frontier Settlement, Canal Locks, Enclosed Docks, Nitrogen
   Fixation, Green Revolution, Earthquake Engineering, Space Law, Solar Geoengineering) - the plan's chosen dependents.
   This is new in round 12: the weave tool was taught it (rule `frozen` accepts only appended round-12 Types).
4. Strategy texts name the later batches' items by the plan's working names (Flood Reservoir, Marib Dam, Empolder, Polder,
   Water Board, Dike of Nezahualcoyotl, Naviglio Grande, Barge Canal, Beemster Polder, Mud Mill, Bedford Level, The Upper
   Rhine Correction, Land Fill, Manchester Ship Canal, Cut Ship Canal, Kiel Canal, Gezira Scheme, Cut and Fill, Aswan High
   Dam, Hydraulics Laboratory, Suction Dredger, Grand Coulee Dam, River Basin Authority, Green the Desert, All-American
   Canal, The Sand Motor, Grand Survey of the Inner Planets, The Coming Martian Spring, Life Detection Survey, Thaw Ground,
   The Ecopoiesis Trials, Sow Lichen, A Sky for the Moon, The Great Freeze-Out). If KA / KB / KS / KU rename one or move it
   off its technology, edit `TECHS[...]['strategy']` and re-run gen_kt.py, then `techweave.py emit` + `verify`.
5. Quotations: 13 of the plan's ideas could not be verified exactly, would quote living authors, or have no named author;
   each was replaced by a real, exactly worded, public-domain (or short) quotation that fits (`factcheck_KT.md`).

## For other batches

- KB / KS / KU price by `cost_col` from `content\r12\TECH_PLAN_R12.tsv`; nine cost columns differ from the plan
  (WEAVE_R12.md 4.1), most of all Albedo Modification 106 -> 85 and Solid-State Greenhouse 109 -> 120.
- KS: The Coming Martian Spring sits on Albedo Modification, now column 118 (Atomic) - see WEAVE_R12.md 4.2.
- The re-home of The Super-Greenhouse Works goes 169 -> 159 (d = -10).

## Checks run

`python gen_kt.py` OK (ASCII, lengths, no numbers in strategies, 0 key clashes against 2,078 live and staged
`TXT_KEY_TECH_HZ_` keys). `python tools\validate_r11.py staging\KT`: 1 ERROR and 88 WARNINGS that come only from round 11's
tool not knowing round 12 - R11-F1 "KT is not a batch of BATCHES_R11.tsv" (round 12's registry is `content\r12\
BATCHES_R12.tsv`) and "text key is not referenced by any staged info file" x 88 (the referencing tech entries are the
weave's emitted module file, not a staged file); plus notes that its reference files predate the round-11 install. Round
12's own validator (r12-tools) is not written yet.
