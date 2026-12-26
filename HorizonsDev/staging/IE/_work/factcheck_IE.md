# Fact check for batch IE (one web-fetch helper call, agent a300d79ad701273d3, 2026-11-28)

The helper's report did not reach the coordinator (the harness reported no handback); I recovered it from the helper and saved it here. How each finding was applied: see the end.

Fact-check report (en.wikipedia.org; "(summary)" = verdict from model-extracted summary of unread page tail).

1. Bretton Woods: (a) CONFIRMED "44 Allied countries... Bretton Woods, New Hampshire... 1 to 22 July 1944". (b) CONFIRMED IMF + IBRD established. (c) CONFIRMED (summary) $35/oz gold link, currencies pegged to dollar. (d) CONFIRMED "On 15 August 1971, the United States ended the convertibility of the US dollar to gold" (summary: Nixon EO 11615).

2. Collegium: (a) NOT FOUND Numa craft colleges (funerary page: Plutarch/Numa only on cremation). (b) PARTLY burial societies yes, "collegia tenuiorum" absent. (c) CONFIRMED w/ nuance: Lanuvium society founded 133 AD, by-laws inscription 136 AD (summary). (d) CONFIRMED lex Julia under Caesar (49-44 BC), reaffirmed by Augustus, "disbanded all but the most ancient collegia", new ones needed Senate/emperor approval; funerary page (summary) says 45 BC. (e) NOT FOUND Trajan/Pliny/Nicomedia (Collegium_fabrum 404).

3. Lunokhod 1: landed 17 Nov 1970 03:47 UTC, 10.54 km, 322 days (last contact 14 Sept 1971, ended 4 Oct 1971) CONFIRMED; crew-driven NOT FOUND for Lunokhod 1 (only "remote-controlled"; "five-man team" is Lunokhod 2). Lindbergh Operation CONFIRMED: 7 Sept 2001, Marescaux in New York, cholecystectomy on 68-year-old woman in Strasbourg. Goertz CONFIRMED: Argonne, radioactive material, first design 1948, mechanical bilateral patent 1949, "first electrical" system undated, CRL Model 8 commercial "by 1954".

4. Ten Pound Poms PARTLY WRONG: created 1945, ten-pound fare, "more than a million migrants... between 1945 and 1972", but "The scheme was ended in 1982". Wakefield: Newgate (three years) CONFIRMED; Letter from Sydney "published while he was still in prison" under false name CONFIRMED; land-sale proceeds as immigration fund CONFIRMED; South Australia 1836 NOT FOUND.

5. Canada points 1967 CONFIRMED (youth, education, experience, English/French; "occupation" not named). Australia: 1972 Labor attributes shift, "formalized" 1989, Economist says 1979. Hart-Celler CONFIRMED: abolished National Origins Formula, signed 3 Oct 1965 at foot of Statue of Liberty; quotas fully ended 1 July 1968 (summary).

6. NZ ITQ 1986 CONFIRMED. Iceland: cod quota market 1984, transferable 1990 (both right). Cod moratorium 1992 CONFIRMED, "2 July" NOT FOUND. Jobs: 30,000 unsupported; page says ~37,000 and "over 35,000". EEZ 200 nmi, formally adopted by UNCLOS 1982 CONFIRMED. Magnuson Act signed 13 April 1976, extended jurisdiction to 200 miles CONFIRMED; Canada 1976, Ireland 1976, North Korea 1977 (summary); no 1977 US effective date on page.

7. EPR: Lindhqvist 1990 report to Swedish Ministry of the Environment CONFIRMED. German Packaging Ordinance 1991 NOT FOUND by name; ELV Directive 2000 NOT FOUND; WEEE cited but "2002/96/EC" not spelled out.

8. Proxeny: definition ("hosted foreign ambassadors at his own expense", "kind of honorary consul") CONFIRMED; Cimon Sparta's proxenos at Athens CONFIRMED; Menekrates epitaph c. 600 BC NOT FOUND.

9. Livorno: free port declared "late 1580s"; 1675 NOT supported. Leggi Livornine dated 1593 (in force until 1603) CONFIRMED; 1591 on page is a separate Armenian decree. Singapore 1819 yes, "free port" not stated (memorial: "freedom of trade as the right of the port"). Hong Kong: flag raised 26 Jan 1841 (summary says 25 Jan), "important free port", no 1841 free-port declaration NOT FOUND. Leggi_Livornine URL 404.

10. Habeas Corpus Act 1679, Charles II, assent 27 May 1679 CONFIRMED. Lincoln suspended writ 27 April 1861; Taney in Ex parte Merryman held only Congress could suspend CONFIRMED; Suspension Clause quote (summary). Magna Carta cl. 39 CONFIRMED in substance: "No freeman shall be taken or imprisoned or disseised or exiled or in any way destroyed... except upon the lawful judgement of his peers or the law of the land" ("seized" paraphrases "taken"); 1215.

11. Oposa v. Factoran 30 July 1993, minors "represented by their parents", "generations yet unborn", timber licences CONFIRMED (remanded; licences not cancelled). Neubauer 24 March 2021, 2019 Act partly unconstitutional for not protecting young people against future infringements CONFIRMED (29 April date not on page). Colombia Amazon 2018 NOT FOUND.

12. IGY 1 July 1957-31 Dec 1958, 67 countries, Antarctic bases, Treaty 1 Dec 1959 (summary) CONFIRMED. Mars-500 3 June 2010-4 Nov 2011, six men, IBMP Moscow CONFIRMED. FMARS Devon Island completed summer 2000, inaugurated 28 July CONFIRMED.

13. Biosphere 2: 26 Sept 1991-26 Sept 1993, eight people, oxygen 20.9% to 14.5%, injected January 1993 CONFIRMED (summary adds August 1993). Cockell edited The Meaning of Liberty Beyond Earth (2015, Springer) CONFIRMED; oxygen/life-support-control argument NOT FOUND.

14. Pitkern: Bounty mutiny 28 April 1789, 18 Polynesians to Pitcairn; 1790 NOT FOUND. Tristan da Cunha PARTLY WRONG: garrison 1816, Glass stayed after it left 1817, "nucleus of a permanent population", but first settlement 1810 (Jonathan Lambert, Dec 1810; only Thomas Currie remained), so Glass not first.

## Applied (gen_ie.py texts)
- Craft Collegia: Numa list and Pliny / Trajan (NOT FOUND) removed; text now uses the Lanuvium by-laws (AD 136) and Caesar's lex Julia (confirmed).
- Teleoperated Labor: Lunokhod 1 'driven by a crew' -> 'by remote control', 10.5 km -> 'more than ten kilometres'.
- Assisted Passage: South Australia 1836 (NOT FOUND) removed; 'more than a million came between 1945 and 1972' (scheme ended 1982).
- Points-Based: occupation / job offer removed (page names youth, education, experience, English / French); 3 Oct 1965 at the Statue of Liberty (confirmed); no Australian year.
- Catch Quotas: '2 July 1992' -> 'in 1992'.
- Producer Responsibility: German Packaging Ordinance and ELV Directive (NOT FOUND) removed; WEEE 2002 kept (cited on the page; directive 2002/96/EC).
- Proxeny: Menekrates epitaph (NOT FOUND) removed; Kimon and 'a kind of honorary consul' (confirmed).
- Porto Franco: free port late 1580s, Livornine laws 1593 (confirmed); Singapore 'freedom of trade as the right of the port' 1819; Hong Kong 'important free port', taken 1841 - no 1841 declaration claimed.
- Habeas Corpus: 'taken' (Magna Carta wording).
- Intergenerational Justice: Colombia 2018 (NOT FOUND) removed; Neubauer 24 March 2021 (confirmed).
- Spirit of Adventure: Everest / Trieste (not asked) removed; IGY dates, 67 countries, Antarctic Treaty 1 Dec 1959, FMARS 2000, Mars-500 (confirmed).
- Habitat Guarantee: Biosphere 2 figures confirmed; no attribution to Cockell (argument NOT FOUND).
- Habitat Creoles: Pitcairn '1790' -> mutiny 1789 + settlement; Tristan da Cunha: settlers who stayed when the garrison left in 1817 (first settlement 1810 was Lambert's).
