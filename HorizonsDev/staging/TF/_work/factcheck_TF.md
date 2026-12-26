# Fact check TF (the Furrow) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction (ready-to-use wording) | source |
|---|---|---|---|---|
| TXT_KEY_TECH_HZ_PRECISION_AGRICULTURE_QUOTE | "It is the eye of the master that does more towards fertilizing a field than anything else." - Pliny the Elder | IMPRECISE (Pliny reports this as a saying of the ancients; cut that way it reads as his own maxim) | "The ancients were in the habit of saying, that it is the eye of the master that does more towards fertilizing a field than anything else." - Pliny the Elder | Pliny, Natural History XVIII.8, Bostock and Riley tr., Perseus (the author's own quote_source gives the full sentence) |
| TXT_KEY_TECH_HZ_MINERAL_FERTILIZERS_PEDIA | "In 1842 John Bennet Lawes opened one of the first factories of artificial manure" | IMPRECISE (1842 is the patent; the Deptford Creek factory opened in 1843) | "In 1842 John Bennet Lawes patented superphosphate, made by treating phosphate with sulphuric acid, and in 1843 he opened a factory at Deptford to make it." | https://www.rothamsted.ac.uk/sites/default/files/pages/history-heritage/visual-history-of-rothamsted.pdf ; https://gracesguide.co.uk/John_Bennet_Lawes_and_Co ; https://en.wikipedia.org/wiki/John_Bennet_Lawes |
| TXT_KEY_BUILDING_HZ_ROTHAMSTED_EXPERIMENTAL_STATION_PEDIA (WW) | "founded one of the first artificial fertilizer factories in 1842" | IMPRECISE (same) | "patented superphosphate in 1842, opened one of the first artificial fertilizer factories in 1843, and in 1843 began field experiments ..." | as above |
| TXT_KEY_BUILDING_HZ_AMMONIA_SYNTHESIS_PLANT_PEDIA | "the first plants at Oppau and Leuna were enlarged in wartime" | IMPRECISE (Leuna was not enlarged in the war but newly built there, 1916-17) | "which is why the plant at Oppau was enlarged and a second built at Leuna in wartime." | https://en.wikipedia.org/wiki/Leuna |

Author's doubts resolved:
* Royal Agricultural College founded 1842 (Fairford and Cirencester Farmers' Club), charter 1845, 25 students September 1845, "first agricultural college in the English-speaking world": confirmed (https://en.wikipedia.org/wiki/Royal_Agricultural_University).
* Ifugao: "first property inscribed as a cultural landscape" and "over 1,000 metres": as Wikipedia states it, after UNESCO (https://en.wikipedia.org/wiki/Rice_Terraces_of_the_Philippine_Cordilleras). Note: Tongariro (1993) is sometimes called the first cultural landscape (re-inscribed under the new criteria); the Ifugao terraces were the first property inscribed AS a cultural landscape from the start. No change.
* Colling brothers / Shorthorn and herd books (Coates's Herd Book 1822), tube wells and falling water tables in the Punjab, gasworks sulphate of ammonia: standard, no finding.
* Great-people notes (Columella, Jia Sixie, Tull 1674-1741, Townshend 1674-1738, Ibn al-Awwam late 12th c., Lawes 1814-1900, Gilbert 1817-1901, Bosch 1874-1940 / Nobel 1931, Borlaug 1914-2009, Beachell 1906-2006): consistent with the references; no finding.
* Quotations of Psalm 104:13 and Job 39:19 (KJV), Darwin (Origin ch. I), Swift (Gulliver II.7, the King's opinion), Crookes 1898, Borlaug Nobel lecture 1970: wording correct; no finding.

checked: 7 quotations, 5 wonders (4 WW + 1 NW), 0 events, 9 other texts; findings: 4

## Applied

* Applied 4 of 4, all in `gen_tf.py` (texts only; the Pliny quote_source now also says where the quotation starts).
* Tool last lines after the change (same as before):
  * gen_tf.py: `written: 14 buildings, 7 technologies, 26 art rows`
  * verify_tf.py: `verify_tf: 0 problems (buildings {'REG': 9, 'WW': 4, 'NW': 1}, technologies 7, texts 70, art rows 26)`
  * hz_validate.py: `ERRORS: 0   WARNINGS: 0`
