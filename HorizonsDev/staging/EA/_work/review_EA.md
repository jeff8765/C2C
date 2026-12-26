# Review of batch EA (stories, ranks 0 and 1) - reviewer r11-rev-m2, 2026-11-28

Brief: `content\r11\REVIEW_BRIEF_R11.md` + the coordinator's task (stories EA EB EC). Shared engine scan for all
sixty stories: `content\r11\review\stories_scan_r11.py` (rules S1-S13 in its docstring).

## Before / after

- Before (first run, plan partial): validator `ERRORS: 0 WARNINGS: 9` (R11-K1 draft-only technologies),
  `VERIFY_EA: OK`, names 0 clashes.
- After (FINAL plan, `TECH_PLAN_R11.final` present): validator `ERRORS: 0 WARNINGS: 0`, `VERIFY_EA: OK (0 problems)`,
  names `batch EA: 0 clash(es)`, gen self-check OK; `STORIES SCAN: 0 problems` (all sixty).
- `python staging\LG\_work\gen_lg.py` (run once after the three batches were clean): "60 stories in the table",
  `PROBLEMS: 0`, no refusal.

## Changed (all through `gen_ea.py`)

1. **Era layout on the final plan.** TECH_HZ_SPACEPOWER_DOCTRINE moved to Transhuman (column 162). The Sword has no
   Nanotech technology, so "The war game in orbit" keeps E08 (Type unchanged) on the live TECH_ORBITAL_FLIGHT
   (column 148), `own=False`.
2. **REPLACED "A monument in paint"** (Hawkwood / Uccello): batch ID's civic Condottieri already says Florence "had
   Paolo Uccello paint his memorial in the cathedral". New: `EVENTTRIGGER_HZ_EA_E03_COVENANT_OF_SEMPACH`, "Plunder
   only after victory", on the thread's TECH_HZ_PIKE_SQUARES (Medieval, col 59): the Covenant of Sempach of 10 July
   1393 (Wikipedia, text of the Historical Dictionary of Switzerland: peace among the allies in the field, deserters
   and marauders tried, plunder only after victory, churches, monasteries and women spared, booty divided by the
   captains). Reward gold 200-300 (Medieval envelope 350). Searched in every GameText: told nowhere.
3. **Krugman VERIFY** (E10): the First Fundamental Theorem's wording could not be read on any page (scanned PDF;
   Wikipedia Space trade / Paul Krugman confirm only the 1978 tongue-in-cheek essay on interest on goods in transit
   near light speed). The popup now asks the question and names the essay; answering "by the clocks of the two
   worlds" is the merchants' choice, not a claim about the essay.
4. **Founder Populations vignette** (E09): its closing figures (160 ... tens of thousands) repeated the thread's own
   Founder Populations text. Now built on the 50/500 rule of conservation biology (Wikipedia Minimum viable
   population).
5. **Art briefs**: Norway quay without flags, Mandsaur temple without an inscription (PRIMER 4.17: no text, flags).

## Checked and kept

- Facts re-read: Schriever war games since 1998 (Wikipedia, saved report fetch_052 item 15 and my own read);
  Cyrene, Amarna EA 26/27, Callisthenes, Mandsaur, Thorgeir, Dardanelles Gun, Necklace, Goodnight, Cullinan, Norway
  1905, Wiley, Prometea, UPC, Lunokhod, Wales Act - as in `factcheck_EA.md`; no correction needed.
- Duplicates: searched all sixty subjects in every GameText (installed game + all staged batches, rounds 7/8 stories
  ZA-ZG included). Kept with a reason: Battus founding Cyrene is named in RM's Oikistes/Heroon texts, but the story's
  episode (lots among brothers, Herodotus 4.153) is told nowhere; the Dardanelles Gun is only listed in RP's Cannon
  Founding text (the 1866 gift is new); Cullinan appears in CM for its cutting, not the post.
- Future vignettes: scenes on named proposals. Accepted overlaps (one sentence of basis, scene distinct): Lunokhod 1
  in "A shift on the Moon" (RG's Telerobotics text tells it too); the Wales Act in "Speaking for the unborn" (RF's
  text lists it among six institutions).
- Engine: one costless choice, no forbidden tag, not recurring, bPickCity, obsolete gateways, pacer and weight,
  ranks 0/1 - all by the scan. Rewards inside round 8's ZD envelope; nothing better than a building of its era.

## Open

- Two stories (EA E10 Bazaar, EC E10 Beacon) share the live TECH_HZ_INTERSTELLAR_LASER_LINKS (different ranks; the
  pacer handles it). Accepted, listed as INFO by the scan.
- Art for the new story id `hz_ea_covenant_of_sempach` is requested in `art_EA.tsv` (the old `hz_ea_monument_in_paint`
  is gone; nothing had been painted).
