# Fact check TR (map resources) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction, as ready-to-use wording | source |
|---|---|---|---|---|
| TXT_KEY_BONUS_HZ_OPALS_PEDIA | "In the 1870s and 1890s miners found far richer fields ... in Queensland, at White Cliffs and Lightning Ridge, and from 1915 at Coober Pedy" | IMPRECISE (Lightning Ridge black opal was first worked by Charles Nettleton in 1902-03, not in the 1870s-1890s) | "From the 1870s miners found far richer fields in the dry outback of Australia - in Queensland, at White Cliffs in the 1890s, at Lightning Ridge from about 1903 and from 1915 at Coober Pedy - and Australia has supplied most of the world's precious opal ever since." | https://www.gia.edu/gia-news-research/australia-lightning-ridge-world-capital-fine-black-opal ; https://www.exploroz.com/treks/lightning-ridge |

Author's doubts: Joseon red-ginseng tax / export limits (stated without names or dates - acceptable); Tipu Sultan's 1792 "royal tree" (widely repeated in Indian forestry sources, kept); Torre del Greco coral factory 1805 (Martin of Marseille, widely attested, kept); Duyong Cave betel (kept vague - fine); Bihar sheet mica (standard claim, kept). Wonders: Sar-i Sang (Kokcha, 6,000+ years, fire-setting, Ur c. 2500 BC, Marco Polo's azure mountain) and Chincha Islands (three granite islands off Pisco, guano decades, Chinese indentured labour, Spanish seizure 1864 -> Chincha Islands War, exhausted by the 1870s): no error found. Ordinary texts read in full: no anachronism found against the unlocking techs.

checked: 0 quotations, 2 wonders, 0 events, 37 other texts; findings: 1

## Applied

Applied in `_work\tr_table.py` (texts only). None left for the coordinator.

- `python staging\TR\_work\gen_tr.py` -> wrote _work\sim\cand_TR.json 8492
- `python staging\TR\_work\verify_tr.py` -> verify_tr: ERRORS 0  WARNINGS 0
- `python tools\hz_validate.py "<abs>\staging\TR"` -> ERRORS: 0   WARNINGS: 8 (before: 13; the 8 left are all "model not staged yet" - the painter has staged models in between; none comes from the text change)
