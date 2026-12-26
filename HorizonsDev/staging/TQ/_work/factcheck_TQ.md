# Fact check TQ (the Keel) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction, as ready-to-use wording | source (URL) |
|---|---|---|---|---|
| TXT_KEY_TECH_HZ_OUTRIGGER_CANOES_QUOTE | Cook, "How shall we account for this nation's having spread itself ..." | WRONG (not as a quotation, but as a DUPLICATE: batch TC uses the same Cook sentence for Wayfinding; one technology must change. It fits Wayfinding (the spread of the voyagers); a quotation that describes an outrigger fits this technology better) | "At the side opposite the sail, they have a large piece of wood pointed at the top, with poles laid across it and resting on the water, in order that the boats may sail more safely." - Antonio Pigafetta (on the Chamorro canoes of the Marianas, March 1521; Robertson's translation, 1906) | https://www.gutenberg.org/cache/epub/42884/pg42884.txt (Blair and Robertson vol. 33, English text, verified verbatim) |
| TXT_KEY_BUILDING_HZ_TRINITY_HOUSE_PEDIA | "it placed the Nore lightship in the Thames estuary in 1732" | IMPRECISE (the Nore light, the world's first lightship, was a private venture of Robert Hamblin and David Avery; Trinity House had their patent revoked and took the light over, leasing it back to Avery) | "it took over the world's first lightship, moored privately at the Nore in 1732," | https://en.wikipedia.org/wiki/Lightship ; https://en.wikipedia.org/wiki/Lightvessel_stations_of_Great_Britain |

Author's doubts resolved:
* Lateen Sail quotation (Marco Polo): verbatim in Yule-Cordier (Gutenberg 10636, book 1 ch. XIX: "They have one mast, one sail, and one rudder, and have no deck, but only a cover spread over the cargo when loaded."). Genuine and correctly attributed; it describes the sewn ships of Hormuz without naming the rig, which agrees with the pedia (square rig still common there then). Not a finding; a lateen-specific quotation would be nicer, none verified within the budget.
* Camoes: "Through seas never sailed before" is an accurate literal rendering of "Por mares nunca de antes navegados", and the quote_source says the translation is the author's. Acceptable; if a recognised translation is required, Burton's "o'er the waters ne'er by seaman crost" is the verified alternative.
* McLean patent: first sentence of the description verified (Google Patents US2853968A, filed 26 Aug 1954, granted 30 Sep 1958, inventor printed "Malcolm P McLean").
* Settlement of Hawaii / Rapa Nui / Aotearoa about 1000-700 years ago and "no language family spread so widely before the sixteenth century": consistent with the standard Austronesian accounts; not a finding.

Confirmed in passing (not findings): Ropewalk figures (1,000 ft rope, Chatham 1790, 1,135 ft, over 200 men for a 20-inch cable before steam in 1836 - Wikipedia "Ropewalk"); Hermapollon cargo "almost nine million sesterces" (mid-2nd century papyrus); Trinity House 19 March 1513, 20 May 1514, 1566, Lowestoft 1609, 1836, Tower Hill 1796 (Wikipedia); Alfeite arsenal in full operation from 1938.

checked: 6 quotations, 5 wonders (4 WW + 1 NW), 0 events, 14 other texts; findings: 2

## Applied

The duplicate was also reported by the coordinator's all-quotation script (2026-11-14); this entry resolves it as asked: Cook kept on TC Wayfinding (wording re-verified verbatim in the 1784 printed text, vol. 2 pp. 250-251), TQ Outrigger Canoes given a non-Cook eyewitness quotation about the canoes themselves (Pigafetta 1521), and `quote_source` in `techs_TQ.tsv` rewritten through the generator (checked in the regenerated tsv).

Both findings applied in `gen_tq.py` (quotation, its quote_source, and the Trinity House pedia; texts only). TC's Cook quotation was at the same time aligned with the printed 1784 wording (see factcheck_TC.md). None left for the coordinator.

- gen: last line `HZ_TRINITY_HOUSE NW TECH_HZ_FULL_RIGGED_SHIPS cost 820 pedia 128 words strat 35 words`
- verify: `VERIFY TQ: 0 problems`
- validate: `ERRORS: 0   WARNINGS: 0`
