# Batch LE - fact check (2026-11-28)

Second source: one page-fetch helper run over Wikipedia / Wikiquote / Cornell LII (THREAD_NOTES 11; web search not
available). Answers per question were saved by the helper; what it confirmed, what it contradicted and what is left
for the reviewer (VERIFY) is listed here. Texts were corrected through `gen_le.py`.

## Confirmed

- School of Salamanca: Vitoria elected to the prime chair of theology in 1526; Molina among the authors of the
  movement (Wikipedia "School of Salamanca").
- Down Survey: contract 24 December 1654, "about thirteen months", about a thousand men, mostly demobilised soldiers,
  with chains; originals burned 1711 (Surveyor General's office), authenticated copies 1922 (Public Record Office);
  Petty's own set taken at sea by a French vessel in 1707, now in the Bibliotheque nationale de France; name from
  "set down" / "laid down" (Wikipedia "Down Survey").
- MONIAC: 1949, Phillips with Walter Newlyn, his landlady's garage in Croydon, war-surplus parts from Lancaster
  bombers, at least twelve built (estimates 12-14), survivors in the Science Museum, Cambridge (working), Reserve Bank
  of New Zealand museum and elsewhere, shown at the LSE (Wikipedia "MONIAC").
- Cowles: Commission founded 1932 at Colorado Springs by Alfred Cowles; Chicago 1939; Yale 1955 as Cowles
  Foundation; Marschak 1943-48, Koopmans from 1948 (Wikipedia "Cowles Foundation").
- Hex: Nash at Princeton 1948 or 1949, fellow players called it "Nash" or "John"; Piet Hein 1942 (Wikipedia "Hex").
- Prisoner's dilemma: Flood and Dresher, RAND, 1950; Tucker named it with prison sentences (citation: his 1950
  Stanford talk) (Wikipedia).
- Spectrum auctions: FCC since July 1994 (Wikipedia "Spectrum auction").
- Kidney paired donation: South Korea from 1991, United States 2000, Dutch national programme 2004, New England
  Paired Kidney Exchange named (Wikipedia).
- Sweden: Tabellverket ("office for tabulation") 1749 (Wikipedia "Statistics Sweden"); Wargentin led the work
  nationally from 1754 and published "Mortaliteten i Sverige, i anledning af Tabell-Verket" in 1766 (Wikipedia "Pehr
  Wargentin").
- Datini: died 16 August 1410 in Prato; 500 account books and 150,000 papers found in 1870 (Wikipedia).
- Kuznets quote: exact wording incl. "therefore," (Wikipedia "Gross domestic product").
- Jevons quote: exact wording; The Theory of Political Economy, ch. I Introduction (Wikiquote).
- Boulding quote: exact wording; "The Economics of the Coming Spaceship Earth" (1966), p. 8 (Wikiquote) - source page
  corrected from 9 to 8.
- 47 U.S.C. 309(j)(3)(B): exact wording of the excerpt (Cornell LII).
- SEEA: interim handbook made available 1993; adopted as a statistical standard 2012; Ecosystem Accounting adopted
  March 2021 (Wikipedia).
- Marshall: the Economics Tripos achieved in 1903 (Wikipedia "Alfred Marshall").

## Corrected

- Down Survey: "the first detailed land survey of a whole country" -> "the first detailed survey of a whole conquered
  country" (Wikipedia: "the first British imperial survey of an entire conquered nation"); "most of the original
  maps burned in 1711 and 1922" -> originals 1711, official copies 1922; "French privateer" -> "a French ship".
- Cowles Commission: motto "Science is Measurement" (from memory) not confirmed; Wikipedia gives "Theory and
  Measurement" -> text now says "Its later motto, Theory and Measurement"; strategy text changed to match.
- Statistical Table Office: the Table Commission of 1756 was not confirmed -> removed; Wargentin's role and his 1766
  study used instead.
- Spectrum Auction Office: "New Zealand held the first spectrum auctions in 1990" contradicted (Wikipedia: first New
  Zealand spectrum auction 1996) -> "New Zealand was among the first to auction spectrum".
- Kidney Exchange Clearinghouse / Mechanism Design: the New England clearinghouse's 2004 start was not confirmed ->
  "From 2004 a national programme in the Netherlands and clearinghouses in New England and elsewhere"; the technology
  text now says "in the 2000s".
- Fine Hall: "leaded windows worked with mathematical figures" removed (not confirmed); Hex "about 1948", Piet Hein
  1942 added; Nash's thesis no longer placed "in its rooms".
- Price Current Office: Datini "keeps a great many price lists" -> "150,000 papers of his business, full of the prices
  of distant markets"; the "from the 1580s" date for Amsterdam price currents removed (unconfirmed) -> "late sixteenth
  century".

## VERIFY (for the reviewer; written from memory of standard sources, not seen on a fetched page)

- Fine Hall: the Wikipedia page returned 404. Opened 1931; gift of Thomas D. Jones in memory of Henry B. Fine; housed
  the Institute for Advanced Study 1933-1939; the department moved out in 1970 and the building became Jones Hall;
  Go and Kriegspiel at tea (S. Nasar, A Beautiful Mind, 1998). Check against Princeton's own pages.
- Quotes not seen on a fetched page: Azpilcueta (Grice-Hutchinson 1952, p. 95; Wikipedia's article does not print
  it), Petty's Preface ("Number, Weight, or Measure"), von Neumann and Morgenstern 1944, sec. 1.1.2 (Wikiquote page
  truncated before the passage). If one cannot be verified, replace it by an honest epigraph (e.g. Petty's title
  page) in `gen_le.py`.
- Kuznets quote: Wikipedia places it once with the 1934 report and once with a 1937 report; the batch cites Senate
  Document 124 (1934), p. 7 - check the page.
- Cowles: financing of Econometrica and the 1933 paper "Can Stock Market Forecasters Forecast?" (Econometrica 1,
  1933) - standard, not on the fetched page.
- Amsterdam printed price currents in the late 16th century (McCusker and Gravesteijn 1991).
- Coase 1959 proposal of spectrum auctions ("The Federal Communications Commission", J. Law and Economics 2, 1959).
- Escuelas Mayores plateresque facade (texts give no date).
- Oresme c. 1360, Copernicus 1526, Bodin 1568, Gregory King 1688/1696, Vauban 1707, Walras at Lausanne 1870, Menger
  at Vienna 1873, AEA 1885, Economic Journal 1891, UK Central Statistical Office 1941, UN SNA 1953, Kuznets Nobel 1971,
  Stone 1984, Nash Nobel 1994, Hurwicz 2007, Shapley 2012, Vickrey 1961, Gale-Shapley 1962, NRMP redesign 1998,
  Stiglitz-Sen-Fitoussi 2009, Dasgupta Review 2021: standard dates, not re-fetched.

Helper reports on file: content/r11/research/factfetch/fetch_035_a31d90f61f.md and fetch_036_a31d90f61f.md (same findings as above; nothing further to correct).
