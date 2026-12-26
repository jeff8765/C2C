# Review of batch IE (reviewer r11-rev-c, 2026-11-28)

Brief: `content\r11\REVIEW_BRIEF_R11.md` + the coordinator's task (ladder test, validator note, pairings, rulings, AI,
facts). The ladder computation for all four ladder categories: `content\r11\review\ladder_r11.py` -> `LADDER_R11.md`
(summary + "for the install engineer") and `LADDER_R11_tables.md` (generated tables). Pairing check:
`content\r11\review\pairings_r11.py`.

## 1. Rebuild and re-check

| check | before (07:25, partial plan) | after (final plan, `TECH_PLAN_R11.final` 08:11) |
|---|---|---|
| `gen_ie.py` | 18 civics, 11 PROVISIONAL | 17 civics (Interspecies Accord dropped), 0 PROVISIONAL, 5 FALLBACK lines (below) |
| `names_r11.py --batch IE` | 0 clashes | 0 clashes |
| `validate_r11.py staging\IE` | ERRORS 14, WARNINGS 21 | ERRORS 0, WARNINGS 14 (after the tools engineer's fix) |
| `verify_ie.py` | ERRORS 2 (stale ladder after the plan moved), WARNINGS 4 | ERRORS 0, WARNINGS 2 (the swap; the dropped plan row) |

The validator's 14 errors before were the two tool defects the coordinator named (11 = the installed Horizons
categories Foreign Policy / Justice / Purpose read as new options; 3 = R11-LANG mixing today's `gx` with `x_new`). With
the tools engineer's fixed validator the batch ends ERRORS 0; the warnings are the language rungs' "above the sane"
commerce values (accepted by decision 1) and R11-F4 for the RL pairings (accepted by decision 14).

Final-plan placements (generator `LOUD:` lines): Standard Tongue 69, Auxiliary Language 94, Machine-Aided Translation
116, Habitat Creoles 170 on their plan technologies; fallbacks (the author's designed fallbacks, inside the windows):
Bretton Woods -> Applied Economics 100 (National Accounts 116 outside), Teleoperated Labor -> Military Robotics 134
(Telerobotics 151), Assisted Passage -> Railroad 80 (Mass Emigration dropped by the plan), Porto Franco -> Colonialism 64
(Free Ports 95), Spirit of Adventure -> Exoplanet Discovery 123 (Analog Missions 137).

## 2. What I changed (all through `gen_ie.py`; verifier rules adjusted where they encoded the old rule)

1. **Language rung on the other side of a neighbour stays on its technology** (decision 6.4's swap rule). `resolve()`
   sent such a rung to its fallback (Auxiliary Language would have gone to Telegraph 82 and lost its RL pairing). Now a
   Language rung keeps its plan technology wherever it lands (refused only at the same column as a live rung) and
   `ladder()` hands out values by position. **LOUD SWAP: Constructed Languages is at 94, after Compulsory Education 88:
   Codified takes 34/35 (6.4 read 38/38) and Auxiliary Language 38/38 (6.4 read 34/35).** Codified's value is the
   install engineer's (LADDER_R11.md).
2. **Interspecies Accord DROPPED** (decision 18). The final plan dropped Interspecies Communication; no remaining
   technology of the Tongue (RL: Lexicography 45, Standard Languages 69, Sign Languages / Decipherment 75, Constructed
   Languages 94, Machine Translation 116, Colony Dialects 170) lies between Plain Language (127) and Universal Translator
   (148), so no honest home keeps its place in decision 6.4's order. `gen_ie.py` has `fallback=None` (a brief trial
   on CN's Language Models was withdrawn); the ladder closes up: 17 rungs after Nonverbal, the value 56/57 leaves with
   the rung, no other value moves. 17 civics staged (55 -> 52 text keys, 17 art rows).
3. **AI traps removed from the new rungs (step 5).** The author made every new rung at least as good as the rung before
   in happiness; the AI values one face per city far above +3 percent gold / research (CvPlayerAI.cpp 14340-14437) and
   would have parked big AIs on Standard Tongue from column 69 to 115 (over Academies, Codified, Auxiliary, World
   Language, Multilingualism). Now: Standard Tongue happiness +1 -> 0 and its Hall of Glosses pairing dropped (a
   Classical building already in most cities; the Language Academy pairing stays); Machine-Aided Translation +2 -> +1
   (Plain Language's), Habitat Creoles +2 -> +1 (Pansemiotics'). Verifier rule N now says: a new rung's happiness may
   not exceed the NEXT rung's.
4. **Upkeep of a new rung = the NEXT rung's class**, so that the next (existing) rung stays a clean win for a large AI:
   Standard Tongue LOW -> MEDIUM (the plan's), Auxiliary Language MEDIUM -> HIGH (Codified / World Language),
   (Interspecies Accord, before it was dropped, MEDIUM -> EXTREME). In the player's two empires every rung still wins
   (LADDER_R11.md: the step costs 12-2,400 gold against 390-30,000 gold-equivalents of commerce).
5. Texts: Auxiliary Language's strategy no longer names its neighbour (the swap moved it); Interspecies Accord "whales
   and apes" -> "bees, whales and monkeys" (vervets are monkeys); Standard Tongue / Machine-Aided strategies match the
   new happiness; a double comma in Intergenerational Justice.

## 3. Ladder result (details LADDER_R11.md)

Player view: every Language rung beats the one before it in both empires (16 cities grown along the tree; 161 cities /
11,117 citizens). AI view: the new rungs no longer create stalls; the remaining Language stalls belong to existing rungs
(Sacred Language's state-religion happiness, Vernacular's weight -7, the MEDIUM -> EXTREME jump from Plain Language to
Universal Translator) - decision 1 kept those; the AI soak decides (decision 6.5). Not proposed as install changes: no
existing rung loses in the 160-city empire, and what-if runs showed that moving core upkeep only shifts the stalls.

## 4. Pairings (decision 14)

Language rungs name RL buildings by exact staged Type: Language Academy (Standard Tongue), Esperanto Society
(Auxiliary), Translation Bureau (Machine-Aided), Habitat Creole Society + Lingua Franca School (Creoles) - all present
in `staging\RL` today, all regular buildings, all on the rung's own technology. RL is NOT reviewed yet: re-run
`python content\r11\review\pairings_r11.py` after RL's review. The 13 other civics: no plan row names a thread, so no
pairing (none added).

## 5. Rulings, facts, texts, engine, art

- No tech-less civic, nothing merged, no bGlobal technology (validator R11-GLOBAL silent), properties carry AI weight
  2-3, `iInflation` absent; tags whitelisted (verifier B).
- Facts: the helper report (`research\factfetch\fetch_059_a300d79ad7.md`, also in `factcheck_IE.md`) is applied in the
  texts: assisted passage "more than a million between 1945 and 1972" (the scheme ended 1982 - not contradicted);
  Tristan da Cunha "a few settlers who stayed when a British garrison left in 1817" (no first-settler claim for Glass);
  Lunokhod by remote control; no Menekrates, no Colombia 2018, no Packaging Ordinance; Livorno late 1580s / 1593.
  Language facts are RL's (`staging\RL\_work\factcheck_RL.md`); the 2024 coda result is worded "may form".
- Era names: none of the texts calls its technology by an era name.
- Art: 18 briefs, each says what the button looks like (shape, material, colours); no brands.

## 6. Open

- Re-run `gen_ie.py`, `verify_ie.py`, `pairings_r11.py` and `ladder_r11.py` after RL's review.
- Install engineer: Codified 34/35 (swap), LADDER_R11.md.
