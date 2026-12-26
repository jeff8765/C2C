# Review of batch RM (the Trek) - r11-rev-t2, 2026-11-28

Brief: `content\r11\REVIEW_BRIEF_R11.md`; plan FINAL (`TECH_PLAN_R11.final`). All fixes through `_work\gen_rm.py`
(and `verify_rm.py`, `notes_RM.md`); no generated file was edited by hand.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_rm.py` | stops: "the plan places RM technologies without content here: TECH_HZ_GUEST_WORK" | runs; plan: 5 RM rows, final marker True, no PROVISIONAL line |
| `names_r11.py --batch RM` | 0 clashes | 0 clashes |
| `validate_r11.py staging\RM` | ERRORS 5 WARNINGS 8 (two dropped techs unknown, two space prices at the old provisional cost_col, 8 orphan tech text keys) | ERRORS 0 WARNINGS 0 |
| `verify_rm.py` | ERRORS 2 | ERRORS 0 WARNINGS 0 |

## 2. The final plan (DECISIONS_R11 18)

T = 5: Daughter Colonies (Ancient x34), Frontier Settlement (Medieval x58), Diasporas (Medieval x60), Guest Work
(Atomic x116, the placed spare), Founder Populations (Transhuman x166).

- **Mass Emigration (dropped)**: its four texts and `techs_RM.tsv` row removed (the Lazarus quotation went with them).
  No RM technology lies in the Industrial era and none earlier can honestly carry nineteenth-century remittances
  (banknotes in letters, prepaid tickets), so the **Remittance Office** moved LATER, to Guest Work (Atomic) - the
  remittances of guest workers are its subject too; its pedia gained one sentence on them. Moving later is safe for
  the save (nothing earlier than the cut-off).
- **Refugee Protection (dropped)**: texts and row removed (Nansen, UDHR, 1951 Convention went with them). The
  **Refugee Reception Centre** moved to Guest Work, the same era (Atomic).
- **Capstone Hamburg Emigrant Halls** -> **Guest Work**. Why: of the remaining technologies only Guest Work stands in
  the age of the halls' subject (1901-1930s mass labour migration through processing stations); the halls were a
  shipping line's station for examining, housing and sending on migrants, the same thing a recruitment programme
  did; Guest Work is the 4th of 5 technologies (mid/late, as the capstone rule wants); both prerequisite buildings
  (Diaspora Merchants' Hall at Diasporas, Remittance Office at Guest Work) exist by then and never obsolete.
- **Ellis Island re-home**: WITHDRAWN (coordinator); `rehome_RM.tsv` holds only its header.
- **Guest Work (placed spare)**: four texts written (Bracero Program, West German recruitment agreements, rotation and
  its costs, the 1973 stop, kafala), `techs_RM.tsv` row (Growth advisor, growth 4 / production 3 / gold 2, no effect),
  and ONE new building, the **Labour Recruitment Office** (+4 production, +2 gold; health checks and aptitude tests of
  recruits, the braceros' inspection and DDT spraying, told as a museum label). Quotation: Max Frisch, "A small master
  nation sees itself in danger: workers have been called and human beings are coming." (English wording as printed in
  en.wikipedia "Max Frisch", read today; essay Ueberfremdung 1, 1965 per de.wikipedia).
- Guest Work now carries four items (Labour Recruitment Office, Remittance Office, Refugee Reception Centre, capstone);
  World Wonders stay three (round half up of 5/2; `verify_rm.py` changed from Python's round(2.5) = 2), one per
  technology.
- Re-priced at cc85: Remittance Office +4 -> +5 gold; Refugee Reception Centre -2/+2/+2 -> -1 gold, +3 research, +3
  culture (both were written for provisional cost columns 66 / 78 and became dearer).
- Technology effects: 2 of 5 exceeded one third; Diasporas' iGlobalForeignTradeModifier 5 was removed (its hall and
  synagogue already carry foreign trade), Frontier Settlement keeps iFeatureProductionModifier 10.
- Strategy texts: the generated "; it leads to <technology>" ending was removed from all technologies (layout arrows).
- Generator: after the marker `MUST` = the plan's RM rows (the dropped musts stop counting, the placed spare counts).

## 3. Rulings

- **Capstone trimmed exactly**: target 1.5 x own iCost 3370 x Atomic median 5.24 / 1000 = 26.5; was 65.2, now 27.0 (+5,
  +3 culture, +2 happy, +1 trade route, GP 2, per-copy +1/+1 and +2/+1 became +3 gold +2 culture, +1 happy, no trade
  route, GP 1, Heroon +1 culture, Hall +1 gold, Remittance +1 gold).
- **Map-size scaling**: `bForceNoPrereqScaling 1` after `PrereqAmountBuildings`, exactly as the installed round-8
  capstone `BUILDING_HZ_CAPSTONE_BELL` (Horizons_CU). Note for the coordinator: of the 20 installed round-8 capstones
  only BELL carries the flag (ARENA and the rest scale - on Giant, iBuildingPrereqModifier 120, a count of 2 becomes
  4); I followed decision 13's stated aim (the stated two buildings on the Giant map), i.e. BELL's form.
  FreePromoTypes TRADITION_TREK present.
- Units (8-column rule, new grid): Oikistes 34 -> Colonist 64 (30 columns), Julfan Merchants 60 -> Freight 87 (27). OK.
- World Wonders vs era median (1.6 x ceiling): Valley of the Temples 13.0 / 12.45, Biertan 7.6 / 6.71, Portuguese
  Synagogue 8.0 / 6.71. No empire-wide wonder effect in RM.
- Space buildings at the final cost_col 122 (rule_REG 7805): both under the Transhuman ordinary caps (validator R11-SPACE
  clean).

## 4. Facts and quotations

- **Plato** (Daughter Colonies): completed from Perseus 109a-b (Fowler): "I believe that the earth is very large and that
  we who dwell between the pillars of Hercules and the river Phasis live in a small part of it about the sea, like ants
  or frogs about a pond." (factfetch 68; 109b verified by the author.)
- **Helmold** (Frontier Settlement): Tschan's wording found nowhere (Fordham HTTP 500 again today, Wikisource has no
  copy). Replaced by Helmold's Wagria passage as en.wikipedia "Wagria" prints it (read today; translator not named,
  recorded as such): "Then a countless number of people from different tribes left, took their families and possessions
  with them and went with Count Adolf in Wagria to take possession of their promised land."
- Corrections: Pithekoussai "around 770 BC" -> "in the eighth century BC" (Wikipedia: 8th century); Syracuse "733 BC" ->
  "the 730s BC" in the tech and the Oikistes (733 / 734 disagree); Julfa "around 1604" -> 1604 and 1605, hundreds of
  thousands deported, thousands died at the Araks crossing (Great Surgun); Huguenots "some two hundred thousand" ->
  "in their hundreds of thousands" (estimates 200,000-1,000,000); de la Vega "first book about trading in shares" ->
  "first study of the Amsterdam stock exchange and its shareholders" (Wikipedia's wording); Founder Populations: Moore
  "2003, 150-180" -> "about 160" (Wikipedia: 160, year not given), Smith "2014, 14,000-44,000" -> "tens of thousands"
  (Wikipedia gives 2013 and no range), Marin and Beluffi's figures removed (not on the page; the paper's subject kept);
  Hamburg halls: "many came from the Russian Empire and Austria-Hungary", "an infirmary", "examined" removed (not in
  de.wikipedia "BallinStadt"), kitchens "from 1907" -> "1906 and 1907", "more than five million ... 1850-1939".
- Forced migration's costs stated plainly where they belong: Diasporas ("those driven out paid dearly", lost homes and
  goods, the deaths of the Armenian deportation), Frontier Settlement (conquest of the Old Prussians, flight and
  expulsion in Andalusia - kept), Daughter Colonies (Sicels driven out - kept), Guest Work (camps, few rights, withheld
  savings, kafala), Labour Recruitment Office (inspection and DDT spraying).
- factfetch 9 / 14 reflected: Tuntian (c. 196-220, more than half the harvest, oxen - matches), New Julfa, Portuguese
  Synagogue (no superlative), Biertan, Valley of the Temples; Nansen passport left with the dropped technology.
- Day of the German-Italian agreement disputed (22 November / 20 December 1955): no day stated.

## 5. Open

- Memory-only facts still standing from the author's list (not contradicted, standard): Megara Hyblaea's regular plan,
  Kition / Gadir, Krakow 1257, locators' hereditary office, Salonica as a great Sephardic city, Pindar on Battus,
  Thucydides V.11 on Brasidas.
- Ages of Glory / civics pairings (ID / IE) that named Remittance Office or Refugee Reception Centre keep working (Types
  unchanged).
