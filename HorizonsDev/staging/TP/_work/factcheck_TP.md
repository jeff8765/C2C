# Fact check TP (the Purse) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction (ready-to-use wording) | source |
|---|---|---|---|---|
| TXT_KEY_BUILDING_HZ_PALAZZO_SAN_GIORGIO_PEDIA | "In 1407 it became the home of the Casa di San Giorgio, a corporation of the republic's creditors..." | WRONG | "From 1451 it was the home of the Casa di San Giorgio, founded in 1407, a corporation of the republic's creditors..." (1407 = founding of the Casa by merging the Compere; the whole palace passed to it in 1451) | https://en.wikipedia.org/wiki/Palazzo_San_Giorgio |
| TXT_KEY_BUILDING_HZ_PICCADILLY_LIGHTS_PEDIA | "where five busy streets meet" | IMPRECISE | "where six busy streets meet" (Regent Street, Piccadilly, Shaftesbury Avenue, Haymarket, Coventry Street, Glasshouse Street) | https://en.wikipedia.org/wiki/Piccadilly_Circus |
| TXT_KEY_BUILDING_HZ_PICCADILLY_LIGHTS_PEDIA | "incandescent bulbs gave way, by the 1920s, to neon" | UNVERIFIABLE (date) | "incandescent bulbs gave way to neon and moving signs" (the article gives no decade; its only neon date, a Bovril sign, is not the 1920s) | https://en.wikipedia.org/wiki/Piccadilly_Circus |

Author's doubts: Palazzo San Giorgio - see finding (Marco Polo rightly not claimed). Piccadilly 1908 Perrier, the 1965 / 1997 switch-offs, one building left, the 2017 curved screen - confirmed. Gillray 1797, Bank Charter Act 1844, glass excise repeal 1845 - standard, consistent with my reading; not findings.

All six quotations correct in wording and attribution (Genesis 37:25 KJV, Montesquieu XXI.20 Nugent, Goethe / Carlyle, Bagehot ch. 1, Johnson Idler 40, "Trust, but verify" as a Russian proverb).

checked: 6 quotations, 6 wonders (5 WW + 1 NW), 0 events, 14 other texts; findings: 3

## Applied

All 3 findings applied in `_work\gen_tp.py` (texts only). None left for the coordinator.

- verify: `verify_tp: 0 problems`
- gen: `written: techs_TP.tsv, building XML, game text, art_TP.tsv (26 rows), rehome, gp names, hints`
- validate (absolute path): `ERRORS: 0   WARNINGS: 0`
(same as before the edits)
