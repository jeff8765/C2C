# Fact check TJ (the Scales) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction (ready-to-use wording) | source |
|---|---|---|---|---|
| TXT_KEY_BUILDING_HZ_TREATY_OF_KADESH_PEDIA | "Because both versions survive, scholars can see how each side told it: each king says that the other asked for peace." | UNVERIFIABLE (author's own doubt) | "...scholars can see how each side told it: the Egyptian text has the Hittite king ask for peace, while the Hittite text credits the will of the gods." | https://en.wikipedia.org/wiki/Egyptian%E2%80%93Hittite_peace_treaty (Ramesseum version: the Hittite king "had asked for" the peace; the Hittite version has an "evasive preamble" that credits divine will). No source found that has the Hittite text say Ramesses asked. |
| TXT_KEY_BUILDING_HZ_WESTMINSTER_HALL_PEDIA | the three courts "sat in it, divided only by wooden partitions, until the Royal Courts of Justice opened in 1882" | IMPRECISE | "...sat in it, divided only by wooden partitions, and later in courtrooms built against its walls until the Royal Courts of Justice opened in 1882." | https://en.wikipedia.org/wiki/Westminster_Hall (Common Pleas left the hall 1740, King's Bench and Chancery 1826, into adjoining courts; those moved to the Strand 1882) |
| TXT_KEY_BUILDING_HZ_INNS_OF_COURT_PEDIA | "Their halls ... still stand between Fleet Street and Holborn" | IMPRECISE | "...still stand between the Thames and Gray's Inn Road" (the two Temples lie south of Fleet Street, Gray's Inn north of High Holborn) | https://www.middletemple.org.uk/about-us/history ; https://en.wikipedia.org/wiki/Gray%27s_Inn |
| TXT_KEY_TECH_HZ_HUMAN_RIGHTS_STRATEGY | "...are natural wonders to pursue here" | IMPRECISE (game term) | "...are the wonders to pursue here." ("Natural wonders" are map features in this pack; both are World Wonders.) | game terminology |

Author's doubts resolved: Peace Palace gifts - confirmed (marble from Italy, a 3.2-tonne vase from Russia, silk tapestries from Japan, wrought iron from Germany; Wikipedia says "fences", the palace's own guides say gates - kept), opening 28 August 1913, Carnegie, Cordonnier (https://en.wikipedia.org/wiki/Peace_Palace). Westminster Hall dates (1097-99, 1393, Yevele / Herland, the four trials) - confirmed except the finding above. Kadesh - see finding; silver tablets, Karnak + Ramesseum, thousand gods, UN copy confirmed.

All nine quotations read as correct in wording and attribution (Breasted / Kadesh marked [F] by the author; Aristotle-Jowett, Holmes, Grotius-Kelsey, Geneva 1864 art. 6 ICRC wording, UDHR art. 1, Brandeis' Olmstead dissent, OST art. II, Turing 1950 match the standard texts).

checked: 9 quotations, 6 wonders (5 WW + 1 NW), 0 events, 21 other texts; findings: 4

## Applied

All 4 findings applied in `_work\gen_tj.py` (texts only; no numbers, tags, keys or art touched). None left for the coordinator.

- verify: `verify_tj: 9 technologies, 18 buildings (REG 12, WW 5, NW 1), 90 text keys -- ERRORS: 0  WARNINGS: 0`
- gen: `written: techs_TJ.tsv, building XML, game text, art_TJ.tsv (33 rows), rehome_TJ.tsv, gp_names_TJ.tsv, hints_TJ.json`
- validate (absolute path): `ERRORS: 0   WARNINGS: 0`
(same as before the edits)
