# Fact check TV (independent checker, 2026-11-14)

Civics carry no quotations; the check covered every name, date and number in the 29 pedia texts (brief point 5 first),
the author's doubt 14, and the strategy texts once for anachronisms. Only findings are listed.

| text key | what the text says | verdict | correction (as applied) | source |
|---|---|---|---|---|
| TXT_KEY_CIVIC_HZ_SATRAPIES_PEDIA | couriers carried a message from Sardis to Susa "in little over a week" | IMPRECISE | "...from Sardis to Susa, more than 2,500 kilometres, in days, where a traveller on foot needed three months." (Herodotus gives no courier time; modern figures differ, seven or nine days; the 90 days on foot is Herodotus 5.53) | https://en.wikipedia.org/wiki/Royal_Road ; https://www.thecollector.com/cyrus-ii-persia-postal-system/ |
| TXT_KEY_CIVIC_HZ_SUBSIDIARITY_PEDIA | "The European Charter of Local Self-Government of 1985 and the Maastricht Treaty ... the Union acts only where..." | IMPRECISE | "The Council of Europe's Charter of Local Self-Government of 1985 and the Maastricht Treaty of 1992 wrote it into European law: the Community acts only where the member states cannot reach an aim well enough alone." (the Charter is a Council of Europe treaty, not EU law; Maastricht art. 3b speaks of the Community) | https://www.coe.int/en/web/congress/european-charter-of-local-self-government ; https://www.europarl.europa.eu/factsheets/en/sheet/7/the-principle-of-subsidiarity |
| TXT_KEY_CIVIC_HZ_MYSTERY_CULTS_PEDIA | Eleusinian Mysteries celebrated "for about a thousand years" until the 390s AD | IMPRECISE | "celebrated every autumn for more than a thousand years until the sanctuary was closed and sacked in the 390s AD" (attested from the archaic Homeric Hymn at least, sanctuary use from Mycenaean times; usual estimates 1,000-2,000 years) | https://www.livius.org/articles/place/eleusis/ ; https://www.britannica.com/topic/Eleusinian-Mysteries |
| TXT_KEY_CIVIC_HZ_CITIZEN_BODY_PEDIA | Pericles' law of 451 BC "shutting out resident foreigners and freed slaves however long they stayed" | IMPRECISE | "...restricted Athenian citizenship to those whose parents were both Athenians, shutting out the children of Athenian fathers and foreign mothers." (metics and freedmen were never citizens; the law's effect was on mixed marriages, cf. Plutarch, Pericles 37) | https://www.britannica.com/biography/Pericles-Athenian-statesman ; https://cts.perseids.org/read/greekLit/tlg0007/tlg012/perseus-eng2/37.3-38.4 |
| TXT_KEY_CIVIC_HZ_WRITTEN_CODES_PEDIA | Draco's code "took homicide out of the hands of the family" | IMPRECISE | "In Athens the code of Draco in 621 BC brought homicide before a court instead of leaving it to private vengeance." (the surviving law still leaves the prosecution to the victim's kin) | https://atticinscriptions.com/inscription/ML/86 ; https://en.wikipedia.org/wiki/Draco_(lawgiver) |
| TXT_KEY_CIVIC_HZ_CONSTITUTIONAL_MONARCHY_PEDIA | Parliament "drove out James II in 1688" | IMPRECISE | "Parliament tried and beheaded Charles I in 1649, saw James II driven out in 1688, and offered the throne..." (James fled before William of Orange's invasion; Parliament acted after) | https://www.britannica.com/event/Glorious-Revolution |

Doubt 14 resolved (all stand as written except Darius's couriers, above):
- Louis XIV "about four hundred thousand men on paper": stands (Lynn's paper strength for the 1690s is about 420,000; not re-read in the book this session).
- "about three quarters of a million" in 1794: stands (750,000 under arms by mid-1794; ~1.1 million on the rolls).
- Sparta 8,000 in 480 BC (Herodotus 7.234) and "fewer than a thousand" (Aristotle, Politics 1270a): stand.
- "some fifty thousand" convicts to America 1718-1775 and "about 162,000" to Australia, last ship 1868: stand.
- "some 200,000 Huguenots": stands (usual estimate 200,000-250,000).
- Also confirmed: Tullock 1967 (representatives with as many votes as backers, voting "by wire" while watching a broadcast - Green-Armytage, https://www.jamesgreenarmytage.com/proxy.pdf); Chicago list ended November 2019 (start given as 2012 or 2013 by different sources; 2013 kept).

checked: 0 quotations (civics have none; quoted words inside texts: Cicero, Adalbero, Bracton, Thiers, levee decree - all paraphrased, consistent with the sources), 0 wonders, 0 events, 29 civic pedia texts + 29 strategy texts; findings: 6

## Applied

All 6 findings applied in `_work\gen_tv.py` (texts only; pedia lengths stay 128..148 words). None held back; nothing for the coordinator.

Last lines of the three tools after the change (same as before it):
- `gen_tv.py`: `written: Horizons_TV_CIV4CivicOptionInfos.xml, Horizons_TV_CIV4CivicInfos.xml, Horizons_TV_CIV4GameText.xml, art_TV.tsv, _work\table_TV.txt`
- `verify_tv.py`: `ERRORS: 0   WARNINGS: 0   NOTES: 6`
- `hz_validate.py`: `ERRORS: 0   WARNINGS: 0`
