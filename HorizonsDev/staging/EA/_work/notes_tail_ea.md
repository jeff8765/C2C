## Checks (last run)

- `python tools\names_r11.py --batch EA`: 0 clashes.
- `python tools\validate_r11.py staging\EA`: ERRORS 0, WARNINGS 9 (R11-K1: nine story technologies are still only in
  the draft - Ranching, Postal Reform, Self-Determination, Consumer Protection, Supply Chains, Spacepower Doctrine,
  Telerobotics, Intergenerational Representation, Founder Populations; accepted by decision 9).
- `python staging\EA\_work\verify_ea.py`: VERIFY_EA OK (V1-V11: counts, one costless choice, forbidden tags, eras and
  ranks, two per thread, gateways, text keys, art rows).
- `python staging\EA\_work\gen_ea.py`: self-check OK (texts ASCII, placeholders, body 55-95 words, news 8-30 words,
  button <= 14 words, gold envelope).

## Doubts and open items

- **Eras move with the plan.** Nine story technologies are not yet placed. The generator reads every era from the plan
  at run time; if the architect moves one of them to another era, the trigger's Type (`E<nn>`) changes and the
  verifier reports the era count. Then the reviewer moves the story to a thread technology of the intended era (or
  swaps two stories) in `gen_ea.py` and re-runs; `stories_EA.tsv` follows.
- **Era feel.** Some stories are dated well before their technology's era (Norway 1905 and the Poison Squad 1902 at
  Atomic-era technologies, the Dardanelles Gun gift of 1866 at a Renaissance technology). The technology decides the
  era (decision 11); the episodes are what those technologies produced.
- **VERIFY** (one item): the wording of Krugman's First Fundamental Theorem (E10 Bazaar) - the paper's PDF is a scan
  the helper could not read; the content is well known and the popup paraphrases it loosely.
- Two facts rest on a page summary rather than the page text (helper's note): Herodotus' seven rainless years and the
  lot among brothers (Wikisource Rawlinson); Haakon's own words about the referendum (not used in the popup).
- Thorgeir lay under a fur cloak (Wikipedia says "fur blanket"; Islendingabok's word is a cloak): the popup says
  "cloak".
- Museum-label tone: the Necklace swindle names no punishment; Callisthenes' death is left out; the 1807 casualties
  of the Dardanelles Gun are left out.

## For other batches

- WM / WN: none.
- JB (projects): "Penny Post" is RU's own idea; a "Hygienic Table Trials" food-safety programme could be a small
  Consumer Protection project.
- EB / EC: the dropped candidates above are all told already - do not take them. Still free (searched): Samuel
  Johnson touched for the King's Evil by Queen Anne (1712, Court Society) and
  the Mass Emigration story of Annie Moore at Ellis Island (1 January 1892) - all fresh in the pack.
- LG (pacer): `stories_EA.tsv` holds the 20 rows; ranks 0 and 1 per era, eras 1-10.

## What the coordinator must decide

- Nothing blocking. If the plan moves a story technology out of its draft era, approve the reviewer's swap.

## Review (r11-rev-m2, 2026-11-28) - details in `_work\review_EA.md`

- On the FINAL plan: Spacepower Doctrine moved to the Transhuman era, so the war-game vignette keeps E08 on the live
  TECH_ORBITAL_FLIGHT. All other EA technologies are plan rows of their story's era.
- REPLACED: the Hawkwood fresco (batch ID's Condottieri civic already tells it) by the Covenant of Sempach (1393) on
  the thread's TECH_HZ_PIKE_SQUARES (`EVENTTRIGGER_HZ_EA_E03_COVENANT_OF_SEMPACH`).
- Krugman VERIFY: the theorem's wording could not be read, so the popup no longer states it. Founder Populations
  vignette: the figures that repeated the thread's own text were replaced by the 50/500 rule.
- Art briefs: no flags (Norway) and no inscription (Mandsaur).
