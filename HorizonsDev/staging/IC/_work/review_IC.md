# Review of batch IC - Doctrine (reviewer r11-rev-c, 2026-11-28)

Ladder computation: `content\r11\review\ladder_r11.py` -> `LADDER_R11.md` / `LADDER_R11_tables.md`; pairing check
`content\r11\review\pairings_r11.py`.

## 1. Rebuild and re-check

| check | before (07:31, partial plan) | after (final plan) |
|---|---|---|
| `gen_ic.py` | wrote, 4 fallbacks; on the final plan it STOPPED (column order: Spacepower Doctrine 162 after Planetary Defenses 161) | writes; Deep Operations on Mechanized Warfare 100 (Operational Art dropped, decision 18), Space Control on Warmachines 144 (review) |
| `names_r11.py --batch IC` | 0 clashes | 0 clashes |
| `validate_r11.py staging\IC` | ERRORS 0, WARNINGS 0 | ERRORS 0, WARNINGS 6 (R11-F4 = the RW pairings, accepted by decision 14) |
| `verify_ic.py` | 3 problems (plan moved) | OK |

## 2. Changes (through `gen_ic.py`; `verify_ic.py` taught them)

1. **Upkeep LOW for every Doctrine civic** (was LOW / MEDIUM / HIGH). Doctrine's lines are flat in the engine's value
   (great generals, unit / building production lists; XP in borders and capture resistance count for nothing in peace),
   so no upkeep step pays in a large empire: in the player's 161-city game Chivalric Warfare and Deep Operations lost
   to the rung before; for the AI every rung from Chivalric Warfare on rated BELOW the effect-free default at 100
   cities (the stall IC's author found). With flat upkeep every rung dominates the one before: the player wins in both
   empires and the 2 / 20 / 100-city AI climbs the whole ladder (LADDER_R11.md). AI weights unchanged (0, then 2).
2. **Space Control kept on its fallback Warmachines (144, Nanotech).** The final plan put Spacepower Doctrine at 162,
   one column AFTER Deterrence by Denial's Planetary Defenses (161): the generator stopped. The plan's own fallback
   keeps one rung per era and the ladder in column order.
3. **RW pairings added (decision 14, the author's list)**, as `BuildingProductionModifiers` +20, each building on the
   civic's technology or an earlier one, all regular buildings of `staging\RW` by exact Type: Drill Ground (Drill and
   Volley), Kriegsspiel Room (Mission Command), Army Group Headquarters (Deep Operations; RW moved it to General
   Staff when Operational Art was dropped), Joint Operations Centre (Networked Forces, carried to Space Control so the
   ladder's building sum never falls), Orbital Command (Light-Lag Command - not Space Control: Orbital Command is on
   Spacepower Doctrine 162, after Space Control's 144). Building sums 20 / 40 / 40 / 40 / 40 / 40 / 60.
4. Deterrence by Denial pedia: the punishment / denial distinction was credited to Snyder "from memory"; no fetched
   page credits him (Wikipedia "Deterrence theory", "Glenn Snyder" read today). Reworded so that it no longer depends
   on the attribution: "Strategists distinguish two ways ... a pair ... Glenn Snyder examined in his book Deterrence
   and Defense of 1961" (the book itself is confirmed).

## 3. Ladder result

Player view: every rung beats the one before in both empires (smallest: Networked Forces +3 in S16; in L160 Heroic
Warfare is below the default - an Ancient flat-line rung at 11,117 citizens; every later rung beats the default there).
AI view: no stall at 2, 20 or 100 cities (before: a 100-city AI stayed at the default or Heroic Warfare). Under a war
plan great generals count a third and XP in borders counts; the order still holds because upkeep is equal.

## 4. Rulings, facts, texts, art

- Default Customary War: `TechPrereq NONE`, no upkeep, no anarchy, no effect tag; option file Type + Description. No
  bGlobal technology; nothing merged; dGG stays off (decision 14: the whitelist version stands).
- Facts (`factcheck_IC.md`, report `research\factfetch\fetch_043_aa1237357a.md`, RW's check): the couched lance is
  dated "in the eleventh and twelfth centuries" and the Bayeux Tapestry is not cited (it shows overarm grips); Charny
  "wrote on the questions of chivalry ... about 1352" (no Book of Chivalry attribution); de Gheyn without a year;
  Breitenfeld "shallow formations, firing in volleys"; Earth-Mars light time 3-22 minutes; Moltke 1871 (RW's check).
- Weapons and war told as a museum label; no text names its technology's era. Art: 11 briefs (shape, material,
  colours); the Chivalric Warfare picture of a couched lance is a knight, not the Tapestry.

## 5. Open

Re-run `gen_ic.py`, `verify_ic.py` and `pairings_r11.py` after RW's review (thread reviewers keep Types; a dropped RW
building makes `pairings_r11.py` report UNKNOWN).
