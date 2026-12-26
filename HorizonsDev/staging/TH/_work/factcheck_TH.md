# Fact check TH (the Hearth) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction, as ready-to-use wording | source |
|---|---|---|---|---|
| TXT_KEY_BUILDING_HZ_MONTE_TESTACCIO_PEDIA | the jars "were carried up by donkeys and mules" | IMPRECISE (stated as fact; the source says "probably") | "so they were probably carried up by donkeys and mules, smashed, laid in neat terraces ..." | https://en.wikipedia.org/wiki/Monte_Testaccio |
| TXT_KEY_BUILDING_HZ_MONTE_TESTACCIO_PEDIA | "some name the prefect in charge of the city's food supply" | IMPRECISE (the labels record delivery TO the praefectus annonae; they do not name him) | "Painted labels on the sherds record weights, merchants, estates and inspectors, and some of the second century record that the oil went to the prefect in charge of the city's food supply." | https://en.wikipedia.org/wiki/Monte_Testaccio |

Quotations confirmed (no finding): Exodus 3:8 KJV; Pliny NH 14.150 (Rackham); Exchequer Rolls of Scotland 1494-95, John Cor, eight bolls of malt (the
English is a faithful shortened rendering of the Latin, named as a document); Voltaire, Candide ch. 19; "News from the Coffe-House" (1667) verse;
Aubrey on Bacon; Churchill, "Fifty Years Hence" (1931).

Author's doubts resolved: Dunedin 1882 (sailed from Port Chalmers February 1882 - right); lactase persistence (general, acceptable); alembic via Arabic
al-anbiq (right); Brunschwig of Strasbourg, Liber de arte distillandi 1500 (right); White's still in St James's Street (right); Kolossi sugar
works under the Hospitallers (Kolossi Castle and Kolossi pages: purchased 1210, about 60 villages, extensive sugar facilities, 1427 Mamluk raid, de
Magnac 1454, keep 21 m - right as written); Cafe Procope 1686, "Armenian" waiters, porcelain cups, closed 1872, Encyclopedie "said to be" (right).

checked: 7 quotations, 5 wonders (4 WW + 1 NW), 0 events, 16 other texts; findings: 2 (2 IMPRECISE)

## Applied

* Applied in `_work\gen_th.py` (texts only): both Monte Testaccio corrections.
* Tool runs after the change:
  * `gen_th.py`: `no problems`
  * `verify_th.py`: `verify_th: 0 problems (14 buildings, 7 technologies, 70 texts)`
  * `hz_validate.py <abs staging\TH>`: `ERRORS: 0   WARNINGS: 0` (same as before)
