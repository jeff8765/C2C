# Fact check TE (the Engine) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction, as ready-to-use wording | source |
|---|---|---|---|---|
| TXT_KEY_BUILDING_HZ_ADAMS_POWER_PLANT_PEDIA | "transformers raised the voltage to 20,000 volts to carry the power to Buffalo, Lockport and Tonawanda" | WRONG (for the line as built) | "and from November 1896 transformers raised the voltage to 11,000 volts to carry the power some twenty miles to Buffalo, and later to Lockport and Tonawanda." (The 1896 line ran at 11,000 V via Scott-connected transformers; 22,000 V came later. Wikipedia's 20,000 is contradicted by the period trade press and the Edison Tech Center.) | https://edisontechcenter.org/niagara/ ; https://reference.insulators.info/publications/view/?id=256 ; https://www.erudit.org/fr/revue/hstc/1981/v5/n2/800103ar.pdf |
| TXT_KEY_TECH_HZ_ALTERNATING_CURRENT_PEDIA | "in 1895 the Adams power plant at Niagara Falls began to supply distant towns" | IMPRECISE | "and in 1896 the Adams power plant at Niagara Falls began to send its power to Buffalo." (plant opened 25 Aug 1895; first power reached Buffalo 16 Nov 1896) | https://en.wikipedia.org/wiki/Adams_Power_Plant_Transformer_House ; https://archive.spectator.co.uk/article/21st-november-1896/19/at-one-minute-past-midnight-on-monday-last-the-may |

Author's doubts resolved: Davy fragment - wording verified on Wikiquote (Phil. Trans. 1808 pp. 4-5), lower-case start in the original is acceptable as a capitalised fragment; Edison - traced to Hubbard, The Fra, April 1910 (a printed 1910 report, flagged as such in the text: acceptable); Savery wording, Faraday journal 10,040, Tesla My Inventions ch. III, Nobel 2019 citation and Glaser patent abstract all verified word for word (Google Patents US3781647A, 25 Dec 1973). Building texts written from general knowledge (Engine House, Dynamo Works, Substation, cell plant, recycling, Powersat yard): nothing wrong found. Royal Institution (1799, 21 Albemarle St, Christmas Lectures and Friday Discourses both 1825, ten elements, fifteen Nobel laureates), Dinorwig (1974-84, 425 m pounds, six 300 MW, 16 s from spinning, hall 180 x 51 m), Dudley Castle engine (1712 Conygree, 12 strokes/min, Barney 1719, replica 1986, over a hundred engines by Newcomen's death) and IEE dates confirmed.

checked: 7 quotations, 5 wonders (4 WW + 1 NW), 0 events, 21 other texts; findings: 2

## Applied

Both findings applied in `_work\gen_te.py` (texts only). None left for the coordinator.

- `python staging\TE\_work\gen_te.py` -> gen_te: 7 technologies, 14 buildings, 4 re-homes, 12 great-person names, 2 hints written
- `python staging\TE\_work\verify_te.py` -> verify_te: 7 technologies, 14 buildings (NW 1, REG 9, WW 4) - 0 FAIL
- `python tools\hz_validate.py "<abs>\staging\TE"` -> ERRORS: 0   WARNINGS: 0 (same as before)
