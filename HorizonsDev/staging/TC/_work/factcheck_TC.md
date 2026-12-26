# Fact check TC (the Chart) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction, as ready-to-use wording | source (URL) |
|---|---|---|---|---|
| TXT_KEY_TECH_HZ_PULSAR_NAVIGATION_PEDIA | "in January 2018 the NICER telescope on the International Space Station demonstrated X-ray navigation" | WRONG (January 2018 is when it was announced; the run was in November 2017) | "and in November 2017 the NICER telescope on the International Space Station demonstrated X-ray navigation." | https://heasarc.gsfc.nasa.gov/docs/nicer/science_nuggets/20171117.html ; https://www.sci.news/space/pulsar-based-navigation-sextant-nicer-05630.html |
| TXT_KEY_BUILDING_HZ_PULSAR_TIMING_STATION_PEDIA | "demonstrated by the NICER instrument on the International Space Station in 2018" | WRONG (same) | "...on the International Space Station in November 2017." | as above |
| TXT_KEY_TECH_HZ_PULSAR_NAVIGATION_PEDIA | "The first pulsar was found by Jocelyn Bell and Antony Hewish at Cambridge in November 1967" | IMPRECISE (Bell noticed the signal in August 1967; it was resolved into pulses on 28 November 1967) | "The first pulsar was found by Jocelyn Bell and Antony Hewish at Cambridge in 1967, a radio source that in November proved to tick every 1.337 seconds." | https://en.wikipedia.org/wiki/PSR_B1919%2B21 |
| TXT_KEY_TECH_HZ_WAYFINDING_QUOTE | "...so widely disjoined from each other in every quarter of the Pacific Ocean?" (quote_source: "journal ... February 1778") | IMPRECISE (the wording is that of the 1784 printed Voyage, edited by Douglas, which reads "...from each other, in every quarter of the Pacific Ocean!"; the manuscript journal reads quite differently. The same sentence was also used by TQ for Outrigger Canoes - TQ now has a Pigafetta quotation, so Cook stays here) | "How shall we account for this nation's having spread itself, in so many detached islands, so widely disjoined from each other, in every quarter of the Pacific Ocean!" - James Cook; quote_source: A Voyage to the Pacific Ocean (London, 1784), vol. 2, chapter on Atooi and the Sandwich Islands, early 1778 (published text edited by John Douglas) | verified verbatim by this checker in the 1784 printed text, vol. 2 pp. 250-251 (page break after "disjoined from"): https://www.whalesite.org/sandwichislands/1784%20-%20Cook%20-%20v2%20sel.htm ; quote_source now gives "vol. 2, pp. 250-251" |
| TXT_KEY_TECH_HZ_PILGRIMAGE_PEDIA | "its hospices became the first hospitals" | IMPRECISE (hospitals existed before medieval pilgrim hospices, e.g. Byzantine xenones of the 4th century) | "many of its hospices grew into hospitals" | https://en.wikipedia.org/wiki/History_of_hospitals |

Author's doubts resolved: Taputapuatea "may have been established as early as AD 1000" - the text says "may have been founded around AD 1000": correct (Wikipedia "Taputapuatea marae"); the alliance, stone link, 1994 restoration and 2017 listing confirmed there. Roncesvalles hospice (founded about 1127-1132 under the bishop of Pamplona): "from the twelfth century" correct. VOC chart-makers: Hessel Gerritsz, then Willem and Joan Blaeu were the VOC's official cartographers: correct. Pilgrim Hospice / Pilgrims' Rest overlap is a design question, left to the coordinator (no fact issue).

Confirmed in passing (not findings): Bell Burnell quotation verbatim on Wikiquote (Beautiful Minds, 2010); Easton patent US 3,789,409 abstract wording, filing 8 Oct 1970, grant 29 Jan 1974 (Google Patents); Cook quotation opening as in Wikipedia/Crowe (it is the 1784 printed, editor-polished text, which the quote_source says); Struve arc "three countries then, ten now", 2,820 km, 265 stations, 34 points, 2005 (Wikipedia); RGS 16 July 1830, charter 1859, Lowther Lodge 1913, merger 1995, one million sheets (Wikipedia); Regensburg "over 120,000 badges in 1520" (Wikipedia "Pilgrim badge").

checked: 7 quotations, 5 wonders (4 WW + 1 NW), 0 events, 15 other texts; findings: 5

## Applied

All 5 findings applied in `gen_tc.py` (texts only). None left for the coordinator.

- gen: `technologies 7, buildings 14 (REG 9, WW 4, NW 1), text keys 70, selfcheck OK`
- verify: `verify_tc: 7 technologies, 14 buildings, 26 art rows, OK - 0 problems`
- validate: `ERRORS: 0   WARNINGS: 0`
