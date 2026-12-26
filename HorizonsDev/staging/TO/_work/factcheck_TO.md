# Fact check TO (the Orbit) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction, as ready-to-use wording | source |
|---|---|---|---|---|
| TXT_KEY_TECH_HZ_SPIN_GRAVITY_QUOTE | "Is the surface of a planet really the right place for expanding technological civilization?" | IMPRECISE (a word dropped) | "Is the surface of a planet really the right place for an expanding technological civilization?" - Gerard K. O'Neill; quote_source: interview with Stewart Brand, July 1975, printed in Space Colonies (CoEvolution Book, 1977) | https://settlement.nss.org/CoEvolutionBook/Interview.HTML |
| TXT_KEY_TECH_HZ_HELIUM3_MINING_PEDIA | "the Galileo probe found about one atom of helium-3 for every 10,000 of helium-4 at Jupiter" | WRONG (Wikipedia's round figure; the probe's published value is 3He/4He = 1.66e-4, about 1 in 6,000) | "the Galileo probe found about one atom of helium-3 for every 6,000 of helium-4 at Jupiter." | Mahaffy et al., Space Sci. Rev. 84 (1998), https://public.websites.umich.edu/~atreya/Articles/1998_Galileo_Probe_Measurements.pdf ; https://ntrs.nasa.gov/citations/20040173217 |

Author's doubts resolved: Dyson sentence verified on Wikiquote (The Scientist as Rebel ch. 24; one sentence); HASTOL quotation verified word for word in the report PDF (p. 2 "primary message", report BOEING-STL 2000P0001, 07 January 2000; two later variants in the report read "Present-day materials will do"); Armstrong 109:24:48 verified in the Apollo Lunar Surface Journal (apollojournals.org); Ehricke as given on Wikiquote (Lunar Bases and Space Activities of the 21st Century, 1985). Helium-3 price, 150 t per gram, 1986 (Kulcinski) confirmed on Wikipedia "Helium-3". LCROSS 2009, Philae 2014, MOXIE figures, Stanford torus, von Braun wheel, tether dates: no error found. Selenopolis, Tranquillity Helium Works, Whipple Ice Harbor and Lunar and Planetary Institute texts: no error found.

checked: 5 quotations, 4 wonders (3 WW + 1 NW), 0 events, 17 other texts; findings: 2

## Applied

Both findings applied in `_work\gen_to.py` (quotation wording + its qsrc, and the pedia sentence). None left for the coordinator.

- `python staging\TO\_work\gen_to.py` -> ran clean (last line: the Whipple Ice Harbor summary row)
- `python staging\TO\_work\verify_to.py` -> verify_to: 12 buildings, 56 texts, 0 errors, 0 warnings
- `python tools\hz_validate.py "<abs>\staging\TO"` -> ERRORS: 0   WARNINGS: 0 (same as before)
