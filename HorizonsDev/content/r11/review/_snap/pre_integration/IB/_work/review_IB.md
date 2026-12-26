# Review of batch IB - Urbanism (reviewer r11-rev-c, 2026-11-28)

Ladder computation: `content\r11\review\ladder_r11.py` -> `LADDER_R11.md` / `LADDER_R11_tables.md`.

## 1. Rebuild and re-check

| check | before (07:29, partial plan) | after (final plan) |
|---|---|---|
| `gen_ib.py` | 4 fallbacks | all on plan technologies except Habitat Zoning (fallback by review, below) |
| `names_r11.py --batch IB` | 0 clashes | 0 clashes |
| `validate_r11.py staging\IB` | ERRORS 0, WARNINGS 0 | ERRORS 0, WARNINGS 0 |
| `verify_ib.py` | OK | OK |

## 2. Changes (through `gen_ib.py`; `verify_ib.py` taught the two review decisions)

1. **Renames (decision 14; display name and texts only, Types stay):** "Grand Boulevards" (vs the Street's building
   "Grand Boulevard") -> **"Great Renovation"**; "Habitat Clusters" (vs the improvement "Habitat Cluster") ->
   **"Orbital Megalopolis"** (its pedia now ends "... turns a swarm of settlements into one megalopolis in orbit").
   Head words checked against the name registry and every staged GameText name: "Renovation" and "Megalopolis" occur in
   no other item (names_r11: 0 clashes). Note for KZ: its guide text lists the old names - regenerate KZ after this.
2. **Habitat Zoning kept on its fallback Spin Gravity (144).** The final plan put Space Settlement Design at 165
   (Transhuman), 17 columns AFTER its Earth sidegrade Arcological Planning (148). As a later rung it would be a
   downgrade (yields 3/5/4 against 3/6/5, health 2 against 3; in the 161-city empire 60,162 against 67,655). The plan's
   own fallback keeps the Earth / orbital pair in one era (144 / 148, Nanotech) as the civics plan designed it; Orbital
   Megalopolis (168) beats both in every line. RY's Space Settlement Design keeps its own content.

No pairing with the Street (RY) was added: decision 14 allows it, the author proposed it only "if wanted", and every
+happy line on a thread building would have to be carried up the ladder (see IE: such lines make AI traps).

## 3. Ladder result

Player view: every rung beats the one before in the 16-city and the 161-city empire (commerce and yield lines pay every
upkeep step; Orbital Megalopolis' EXTREME upkeep = 3,276 gold at 161 cities against ~9,000 gold-equivalents more).
AI view (2 / 20 / 100 cities, each rung against all earlier rungs at its own era): no stall.

## 4. Rulings, facts, texts, art

- Default Organic Growth: `TechPrereq NONE`, no upkeep, no anarchy, no effect tag; option file Type + Description.
  No bGlobal technology; nothing merged; no tech-less civic elsewhere.
- Facts (`factcheck_IB.md`, report `research\factfetch\fetch_048_ab559ca20f.md`): bastides "between 1222 and 1372";
  Haussmann: "how much their poorer people gained or lost by it is argued to this day" (no flat displacement claim);
  Catalhoyuk "before 7000 BC"; Uruk tablets "late fourth millennium BC"; Island Three "several kilometres across";
  the Tokyo Bay pyramid without the living company's name. Unchecked general items (Fez medina, locators, Vallingby
  station) are standard and kept.
- Texts: ASCII, pedia 120-146 words, strategies without digits; no text names its technology's era.
- Art: 11 briefs with shape, material and setting; the two renamed civics keep their (still fitting) pictures.
