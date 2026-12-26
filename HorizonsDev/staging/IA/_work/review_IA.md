# Review of batch IA - Family (reviewer r11-rev-c, 2026-11-28)

Ladder computation for all four ladder categories: `content\r11\review\ladder_r11.py` -> `LADDER_R11.md` /
`LADDER_R11_tables.md`; pairing check `content\r11\review\pairings_r11.py`.

## 1. Rebuild and re-check

| check | before (07:26, partial plan) | after (final plan) |
|---|---|---|
| `gen_ia.py` | 4 civics on fallbacks | all 10 on their plan technologies (Child Protection 95, Family Planning 119, Gerontology 137, Spaceborn Childhood 166, Worldship Societies 169) |
| `names_r11.py --batch IA` | 0 clashes | 0 clashes |
| `validate_r11.py staging\IA` | ERRORS 0, WARNINGS 11 | ERRORS 0, WARNINGS 11 (all R11-F4 = the six RD Types, accepted by decision 14) |
| `verify_ia.py` | 1 problem | OK |

The one problem was an era label: the final plan puts Spaceborn Childhood at 166, Transhuman (the civics plan said
Nanotech). Decision 12 accepts the architect's era moves: the generator's label is now TRANSHUMAN and the verifier
prints a NOTE instead of a problem for a plan-era difference. No text calls the technology by an era name.

## 2. Changes (through `gen_ia.py`; `verify_ia.py`'s upkeep rule follows)

**Upkeep LOW for every Family civic** (was LOW to the Classical era, MEDIUM from Marriage by Consent on). Reason
(decision 14, LADDER_R11.md): in the player's 161-city / 11,117-citizen empire one upkeep step costs 420 gold a turn
(Chieftain), and the Family lines that grow between two rungs (great people, a culture point, growth) are worth less
than that in the engine's own units; Marriage by Consent lost to Filial Duty there (d -79). Any MEDIUM step anywhere
in the ladder fails either that test or the author's own "happiness to spare" case (verify_ia), so the category's
upkeep is flat; every rung then dominates the one before line by line and wins in every case. The AI weights 4-6 stay
(they make the climb robust; <= 10). The civics stay cheap - upkeep is an AI lever (ENGINE_FACTS_R7_CIVIC 3).

## 3. Ladder result

Player view: every rung beats the one before in the 16-city and the 161-city empire. Note: Patrilineal Clans (GP +5,
growth) is below the effect-free Kin Band at 11,117 citizens (an Ancient rung at that scale; no class below LOW
exists). AI view (2 / 20 / 100 cities): the climb is clean from Kin Band to Generational Kinship; the only weak point is
the Ancient pair: a 100-city AI rates Patrilineal Clans level with Kin Band (597 / 600) and always prefers Matrilineal
Clans (health counts per city, great people barely) - small AIs with matching leader flavours take Patrilineal. Kept:
the pair is a sidegrade (decision 15 accepted the great-people line) and anarchy 1 stops flip-flopping.

## 4. Rulings

- Health / happiness against the best live civic of the era (`ladder_r11` reader over the live XML): Industrial
  Protected Childhood H +2 / HE +2 vs best live 1 / 1; Information Beanpole H +3 / HE +3 vs 2 / 2 - one point above,
  never more than one: no cut needed (decision 15's trigger is "more than one point").
- bGlobal: no Family civic is on a religion-founding technology (35 bGlobal techs read from the core + Horizons tech
  files; Filial Duty already moved to Philosophy).
- Default Kin Band: `TechPrereq NONE`, no upkeep, no anarchy tag, no effect tag. Option file Type + Description only.
  No tech-less civic elsewhere; nothing merged.
- Pairings (decision 14, IA <-> RD): six RD Types named, all present in `staging\RD` by exact Type today. Two arrive a
  few columns after their civic (Birthing House 43 for Filial Duty 41, Foundling Wheel 55 for Marriage by Consent 48)
  - inside the civic's era, the line works once built; kept. RD is not reviewed yet: re-run `pairings_r11.py` after
  RD's review (gen_ia drops an RD name that is no longer staged and prints RD-PENDING).

## 5. Facts and texts

Three helper reports (`research\factfetch\fetch_042`, `fetch_047`, `fetch_054`) are applied as `factcheck_IA.md`
lists: France's birth rate "began to fall in the late eighteenth century, much earlier than in the rest of Europe"
(no "first country"); no Bengtson coinage, no ISS mouse embryos, no Smith 14,000-44,000. Textbook items left by the
author (gens name from the father, novus homo, Aeneas and Anchises, Exodus 20:12 KJV) are standard and correctly put.
Kinship, marriage and family planning are told evenly (Minangkabau, Akan, Haudenosaunee; Catholic, Islamic law;
faiths that teach against contraception; the coercive campaigns stated as facts). ASCII, no percent sign, pedia
113-142 words, strategies without digits. Art: 11 briefs describe shape, material and setting.

## 6. Open

Re-run `gen_ia.py`, `verify_ia.py`, `pairings_r11.py`, `ladder_r11.py` after RD's review.
