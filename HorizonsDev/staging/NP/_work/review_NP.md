# Review of batch NP (the Blue Helmet) - r14-rev-t4, 2026-12-05

Generator backup before the review: `_work\gen_np.py.pre-review.bak`.

## 1. Rebuild and re-check
- Before: validate `ERRORS: 0  WARNINGS: 0`; names 0 clashes; cost 0 PRICE / WEAK, 1 CAPSTONE-LOW (inclusive 0.53).
- After: identical. Coverage check: the two plan wonder rows absent BY DESIGN (renames accepted, decision 26).

## 2. Against the plan
- Techs = the 3 plan rows (Peacekeeping 124, Peacebuilding 125, Humanitarian Demining 126; new columns, none `bGlobal`,
  all >= 40, cost_col 85). 11 plan buildings present with plan name and tech; 2 wonders renamed (accepted).
- Wonders in their own era (1948, 1989). Capstone "Peacekeeping Training Centre" is named for a KIND of institution
  (centres of 1994 / 1998-2004) on Peacebuilding (Atomic): decision 26 - stays; at most one era from its date anyway.

## 3. Facts (pages fetched by the reviewer 2026-12-05: UNTAG, UNTSO (+ raw wikitext), Peacebuilding, Ottawa Treaty; the
UN documents A/47/277 and A/RES/49/75 from documents.un.org; the author's saved copies for UNEF, Cyprus buffer zone,
Demining, Land mines in Cambodia, APOPO)
- Confirmed: UNTSO 29 May 1948, 50 guards from Lake Success, Bernadotte and Serot 17 September 1948, HQ moved 7 October
  1948 to the former British High Commissioner's headquarters (raw wikitext), four observers killed near Beirut,
  eight OPs abandoned after 1973; UNEF Cairo 15 November, 6,000 by February 1957, eleven countries; UNTAG 1 April 1989,
  Windhoek, Ahtisaari (dead 2023), troops from 28 countries, election specialists from more than 25 member states, ten
  parties, 350+ polling stations, mandate revoked 1966, 21 March 1990, 22,000 + 11,000 disarmed; Galtung coined
  peacebuilding 1975 (not named in game); Cyprus 180 km, 10,000 residents, last divided capital; 99.6 pct rule;
  Cambodia 40,000+ amputees; Oslo 18 September 1997, 162 states by August 2025; pouched rats Morogoro 2000.
- Nothing needed rewriting. Persons named are dead (Bernadotte, Serot, Pearson, Hammarskjold, Boutros-Ghali, Tutu,
  Ahtisaari); the 1963 Cyprus general and the 1975 sociologist are left unnamed.

## 4. Quotes
- Peacekeeping: UN Charter, Preamble - verbatim (author fetched un.org). OK.
- Peacebuilding: An Agenda for Peace - VERIFIED against the primary: A/47/277 of 17 June 1992, paragraph 21 (UN scan):
  "action to identify and support structures which will tend to strengthen and solidify peace in order to avoid a
  relapse into conflict". quote_source now cites the primary.
- Humanitarian Demining: GA resolution 49/75 D (Moratorium on the export of anti-personnel land-mines), 15 December
  1994 - VERIFIED in A/RES/49/75, section D, preambular paragraph "Recognizing that States can move most effectively
  towards the ultimate goal of the eventual elimination of anti-personnel land-mines ...". quote_source updated.

## 5. Text rules, sides, engine, balance
- No living organisation as an item name (UNTSO / UNTAG renamed by the author; "Peacekeeping Training Centre",
  "Mixed Armistice Commission", "Truth Commission" are generic). The organisations appear only as history in texts.
- Sides: the Jerusalem, armistice-commission and Cyprus texts state dates and arrangements without blame or
  partisan wording ("the war that followed the end of the British mandate", "the states that sat on them",
  "after the fighting of 1974"); Bernadotte's murder is told without naming the assailants. Kept.
- Engine: tags used live (validator); gates met (`bPrereqPower`, pop, `PrereqOrBuildings` of never-replaced or chained
  buildings: Jerusalem lists Post / Monitoring Centre). Truce Observers' Post -> Monitoring Centre by
  `ReplacementBuildings` only (no free hand-over, decision 26). Wonders 1.12 and 1.15 x the Atomic median. No food.
- Capstone strength not touched (decisions 23 / 25).

## 6. Art (FIXED)
- The briefs asked for light blue flags in five places, flags "of many colours" (state flags) before the capstone,
  and UN-style helmets / berets. All flags removed or replaced by plain light blue cloth / pennants "with no emblem";
  helmets and berets "no lettering, badges or emblem"; splashes say "no flags or emblems". No red cross / crescent.
- Silhouettes: the Truth Commission (a witness table) read like the Mixed Armistice Commission (a long table): now an
  open bound report on a lectern; the Transitional Administration Office lost its ballot boxes (the Namibia icon is a
  polling queue).

## Open
- Capstone counting-copies ratio about 0.35 - the capstone pass.


## Capstone pass (r14-th7, 2026-12-06; DECISIONS_R14 23 / 25)

Through `_work\gen_np.py` only (the capstone's own effects; gate, home, Type, name, texts' facts and art ids unchanged; strategy text states no numbers and is unchanged). Checks after the change: generator, `names_r14.py --batch` 0 clashes, `validate_r14.py` ERRORS: 0 WARNINGS: 0, `cost_r14.py check` 0 PRICE / WEAK, no own verifier in `_work`.

- Ratio: 3370 + 2 x 1685 + 2 x 1685 = 10110, bar 79.5: ratio 0.35 -> 1.04 (value 28.0 -> 82.4).
- Changed: Peacekeepers' Barracks / Disarmament Depot +1 -> +4 gold, Mixed Armistice Commission / Buffer Zone Headquarters / Truth Commission +1 -> +3 culture, Great Statesman points 1 -> 2; +3 experience unchanged.
