# Round 11 ladder test (decision 14) - civics reviewer r11-rev-c, 2026-11-28, on the FINAL plan

Computation: `ladder_r11.py` (model, engine lines and assumptions in its docstring) -> `LADDER_R11_tables.md` (one
table per category and empire, plus the AI view). Re-run it after any civics generator run:
`python content\r11\review\ladder_r11.py` (`--whatif` = with proposed install changes; none are proposed today).

## Method in short

- COST = the engine's civic upkeep, `CvPlayer::getSingleCivicUpkeep` (CvPlayer.cpp 14375-14414): `max(0, (pop - 8) x
  P/100) + max(0, (cities - 1) x C/100)`, LOW 6/20, MEDIUM 12/40, HIGH 24/60, EXTREME 48/80 (`CIV4UpkeepInfo.xml`,
  offsets in `GlobalDefines.xml`), x the handicap's `iCivicUpkeepPercent` (the player plays Chieftain = 60; an AI pays
  Noble 100 x Chieftain's `iAICivicUpkeepPercent` 120).
- GIVES = the engine's own conversion of civic lines into gold-per-turn units, `CvPlayerAI::AI_civicValue`
  (CvPlayerAI.cpp 13084-15248), with ONE change for the human player: gold and research percent lines (and the commerce
  yield percent) are priced at the empire's real output per point. A rung WINS when this "player value" beats the best
  rung of the previous group, both rated by the empire at the new rung's column.
- Empires: **S16** = the player's game (16 cities, 59 citizens, 681 beakers at Spinning = 6.3 turns per technology;
  SAVE_FRONTIER.md) grown along the tree (research follows the technology cost of the column, capped at 16/161 of the
  last game; cities of the era's average size; commerce modifier +25 to +295); **L160** = the last game (161 cities,
  11,117 citizens, 3.25 million beakers and +639,000 gold a turn, modifier +400 assumed; handicap assumed Chieftain -
  at Noble every upkeep is x 1.67, which changes no verdict). Upkeep of one civic in L160: LOW 418, MEDIUM 838,
  HIGH 1,657, EXTREME 3,276 gold a turn.

## Results (player view: every later rung must win in both empires)

| category | rungs | upkeep along the ladder | S16: smallest win | L160: smallest win | AI view (2 / 20 / 100 cities) |
|---|---|---|---|---|---|
| Language | 17 + Nonverbal | - - LOW LOW LOW LOW MED MED HIGH HIGH HIGH MED MED MED EXT EXT EXT | +65 | +22,015 | new rungs make no stall; stalls of EXISTING rungs remain (below) |
| Family | 10 + Kin Band | LOW all along (was LOW -> MEDIUM) | +15 | +341 (Patrilineal vs default: n/a) | climbs; Patrilineal = default at 100 cities |
| Urbanism | 10 + Organic Growth | LOW LOW MED MED HIGH HIGH HIGH HIGH HIGH EXT (unchanged) | +60 | +1,637 | climbs, no stall |
| Doctrine | 10 + Customary War | LOW all along (was LOW -> MEDIUM -> HIGH) | +3 (Networked Forces) | +13 (Heroic Warfare vs default: n/a) | climbs, no stall (before: a 100-city AI never left the default) |

"n/a": in L160 an ANCIENT rung whose lines are flat (great people / generals, production lists) is worth less than the
LOW upkeep at 11,117 citizens (no class below LOW exists); that empire is not in the Ancient era - every later rung
of the same category beats the default there.

**What was LOSING before the review and how it was cured (upkeep first, as the brief says):**
- Family: Marriage by Consent lost to Filial Duty in L160 (the LOW -> MEDIUM step, 420 gold, against a culture point
  and growth): every Family civic is now LOW; IA's own "happiness to spare" check then also passes.
- Doctrine: Chivalric Warfare (LOW -> MEDIUM) and Deep Operations (MEDIUM -> HIGH) lost in L160; for the AI every
  rung from Chivalric Warfare on rated below the effect-free default at 100 cities (IC's author saw the stall): every
  Doctrine civic is now LOW - the 100-city AI now climbs the whole ladder. Doctrine's lines are flat in the engine's
  eyes, so no upkeep step can ever pay in a large empire.
- Language: no rung lost in the player view, but IE's new rungs were AI traps (more happiness than the next existing
  rung; lower upkeep): fixed in IE (happiness, upkeep = the next rung's class, Hall of Glosses pairing dropped).
- Urbanism: none lost; Habitat Zoning would have become a LATER, weaker rung on the final plan (165 > Arcological
  Planning 148) - kept on its fallback Spin Gravity 144 (pair in one era).

**Language AI stalls that remain (existing rungs, decision 1 kept them; the AI soak decides, decision 6.5):** Sacred
Language's state-religion happiness tops Vernacular (weight -7), Standard Tongue, Academies and Codified for AIs of
every size; Universal Translator (EXTREME) rates below Plain Language (MEDIUM) until Telepathic. What-if runs showed
that moving core upkeep classes only shifts these stalls, so no core upkeep change is proposed.

## The four ladders, one line each (final plan; Language G/R = decision 6.4 by column order)

- **Language** (17 rungs after Nonverbal 0/0): Native 6/6 < Trade 13/13 < Interpreters 19/19 < Sacred 22/23 < Vernacular
  25/26 < Standard Tongue 28/29 (NEW, 69) < Academies 31/32 < **Codified 34/35** < **Auxiliary Language 38/38** (NEW, 94)
  < World Language 44/44 < Multilingualism 47/47 < Machine-Aided Translation 50/50 (NEW, 116) < Plain Language 53/53 <
  Universal Translator 61/61 < Telepathic 70/70 < Habitat Creoles 76/80 (NEW, 170) < Pansemiotics 82/90.
  Interspecies Accord DROPPED (decision 18: no remaining Tongue technology between Plain Language 127 and Universal
  Translator 148); its value 56/57 leaves with it, no other value moves.
- **Family**: Kin Band < Matrilineal / Patrilineal Clans (29/30, pair) < Filial Duty 41 < Marriage by Consent 48 <
  Companionate Marriage 69 < Protected Childhood 95 < Planned Families 119 < Beanpole Families 137 < Habitat Natalism 166
  < Generational Kinship 169; all LOW.
- **Urbanism**: Organic Growth < Temple Cities 33 < Hippodamian Plan 38 < Chartered Towns 59 < Grand Manner 64 < Great
  Renovation 90 < Town and Country Planning 117 < Compact City 132 < Habitat Zoning 144 / Arcological Planning 148 (pair)
  < Orbital Megalopolis 168.
- **Doctrine**: Customary War < Heroic Warfare 30 < Combined Arms 44 < Chivalric Warfare 55 < Drill and Volley 68 <
  Mission Command 91 < Deep Operations 100 < Networked Forces 135 < Space Control 144 < Deterrence by Denial 161 <
  Light-Lag Command 170; all LOW.

## For the install engineer

1. **LOUD SWAP - Codified gets 34/35, not decision 6.4's 38/38.** Constructed Languages landed at column 94, after
   Compulsory Education (88): Auxiliary Language (new) takes position 9 (38/38), Codified position 8 (34/35). Apply
   with the second version of `tools\language_ladder.py`: `CIVIC_CODIFIED` CommerceModifiers 34/35/5/0 (installed
   today: 30/30/5/0). Culture / espionage, upkeep and everything else as decision 1.
2. All other existing rungs take exactly decision 6.4's values: Vernacular 25/26, Language Academies 31/32, World
   Language 44/44, Multilingualism 47/47, Plain Language 53/53, Universal Translator 61/61, Telepathic 70/70,
   Pansemiotics 82/90 (pack civics through `gen_ti.py` / `gen_vb.py`). The dropped Interspecies Accord changes none.
3. No upkeep change of an existing rung is needed: in the 161-city empire every existing rung still wins (smallest
   margin +22,015 gold-equivalents against an upkeep step of at most 2,438 gold).
4. IA (Family) and RD, IB and nothing else, IC and RW, IE and RL, ID and RF / RG install and remove together (civics
   name their buildings; `pairings_r11.py` checks every name: 0 errors today, before the thread reviews).
