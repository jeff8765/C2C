# Fact check TS (the Song) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction (ready-to-use wording) | source |
|---|---|---|---|---|
| techs_TS.tsv quote_source, TECH_HZ_ROCK_AND_ROLL (not shown in game) | "interview of the 1950s" (author marked date and paper UNVERIFIED) | IMPRECISE | "Elvis Presley recalling the bluesman Arthur Crudup, interview with The Charlotte Observer, 1956 (as reported by the Associated Press, 2024); quoted in Peter Guralnick, Last Train to Memphis ..." The in-game quotation and attribution are right. | https://abcnews.go.com/Business/wireStory/arthur-crudup-bluesman-wrote-elviss-hit-barely-paid-111607198 |

Author's doubts resolved:
* Van Dyke on jazz: wording confirmed in Wikipedia "Jazz" (Jazz Age section, citing Ward and Burns); a critic's remark from the Prohibition years, attributed correctly. Accepted as it stands (the critic's view is labelled as the critic's in the pedia).
* Elvis on Crudup: genuine; the occasion is the 1956 Charlotte Observer interview ("Down in Tupelo, Mississippi, I used to hear old Arthur Crudup bang his box the way I do now, and I said if I ever got to the place ..."). Only the quote_source was refined.
* Phonogrammarchiv 1899 / Berlin 1900, Teatro Farnese 1628, Ballet Comique 1581, Paris Opera school 1713, Saint Petersburg 1738, ODJB 1917, MIDI 1983: standard dates, consistent with the references; no finding.
* Quotations of Anonymous IV (close translation of the printed Latin; "secundum quod dicebatur" = "as was said"), Johnson (Gutenberg, verbatim), Scientific American 22 Dec 1877, Varese, Bellamy (ch. 11, spoken by Julian West): no finding.
* Wonders (Magnus Liber Organi, Teatro San Cassiano, Preservation Hall, Sun Studio, Cologne Studio, Musikverein): dates, names, places checked against the author's sources and my references; no finding. Sandra Jaffe (possibly living) is not named.

checked: 7 quotations, 6 wonders (5 WW + 1 NW), 0 events, 9 other texts; findings: 1 (source note only)

## Applied

* Applied 1 of 1: the Elvis quote_source in `gen_ts.py` (text only; the in-game quotation is unchanged).
* Tool last lines after the change (same as before):
  * gen_ts.py: `written: techs_TS.tsv, building XML, game text, art_TS.tsv, rehome_TS.tsv, gp_names_TS.tsv, hints_TS.json`
  * verify_ts.py: `verify_ts: OK - 7 technologies, 9 ordinary buildings, 5 World Wonders, 1 National Wonder; 0 errors`
  * hz_validate.py: `ERRORS: 0   WARNINGS: 0`
