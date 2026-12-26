# Fact check TM (the Remedy) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction (ready-to-use wording) | source |
|---|---|---|---|---|
| TXT_KEY_BUILDING_HZ_BOARD_OF_HEALTH_PEDIA | "in the United States, Massachusetts set up the first state board of health in 1869" | IMPRECISE | "in the United States, Louisiana set up a state board of health in 1855, chiefly to keep quarantine at New Orleans, and Massachusetts the first with broad public health powers in 1869." | https://www.lsbme.la.gov/content/history ; https://snaccooperative.org/history/64173967/9383391 |

Author's doubts resolved:
* Jefferson letter of 14 May 1806: the wording is right; the Rochester / Monticello (Sowerby) copies head it "To Dr. Edward Jenner", while Founders Online and a Buffalo library manuscript record name the Rev. G. C. Jenner. The quote_source already states this; the in-game attribution "Thomas Jefferson" is correct either way. No change. (https://www.let.rug.nl/usa/presidents/thomas-jefferson/letters-of-thomas-jefferson/jefl172.php ; https://founders.archives.gov/documents/Jefferson/99-01-02-3718)
* Barnard "Suffering isn't ennobling, recovery is.": in Wikiquote's SOURCED section (New York Times, 28 April 1985, via Thomsett, McFarland 2009, p. 111). Accepted.
* Washkansky aged 55 (born 12 April 1912), grocer, 18 days, pneumonia; Darvall 25, drunk driver: confirmed (https://en.wikipedia.org/wiki/Louis_Washkansky).
* Old Operating Theatre: 1822, church attic (herb garret), rediscovered 1957, sawdust box: confirmed (https://en.wikipedia.org/wiki/Old_Operating_Theatre).
* Quotations of Celsus (Spencer), Benedict ch. 36, Lister 1867, Holmes 1846, Roentgen (Barker), Lauterbur 1973, Sporns et al. 2005, Feynman 1959: wording matches the cited texts as I know them and as the author checked them on primary pages; no finding.

checked: 10 quotations, 7 wonders (6 WW + 1 NW), 0 events, 26 other texts; findings: 1

## Applied

* Applied 1 of 1: the Board of Health sentence, in `gen_tm.py` (text only).
* Tool last lines after the change (same as before):
  * gen_tm.py: `written: techs_TM.tsv, building XML, game text, art_TM.tsv (37 rows), rehome_TM.tsv, gp_names_TM.tsv, hints_TM.json`
  * verify_tm.py: `verify_tm: 0 problems`
  * hz_validate.py: `ERRORS: 0   WARNINGS: 0`
