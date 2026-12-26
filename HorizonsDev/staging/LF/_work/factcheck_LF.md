# Fact check, batch LF (the Frost) - 2026-11-28

Method: every date, place and name in the texts re-checked against en.wikipedia raw wikitext fetched by curl
(`action=raw`; search-API snippets for quotations), the scout's VERIFY items first. The page-fetch helper agents
returned no report today (five attempts), so the pages were fetched directly. Sources per item: notes_LF.md,
"## Sources".

## Corrected (draft or first text -> final text)

| item | first text | finding | final text |
|---|---|---|---|
| Artificial Cold | Blas Villafranca, Rome 1550, saltpetre cooling wine | not found on any fetched page | dropped; "sixteenth-century European writers noticed that salt added to ice made it colder" ("Ice cream") |
| Artificial Cold | Cullen froze water with ether in Glasgow, 1755 | pages say 1755 pump over ether ("Refrigeration", timeline), 1756 public demonstration in EDINBURGH ("William Cullen"); "William Cullen" also gives an account of 1748; freezing of water not stated | "In 1755 ... ether, which boiled and drew heat ... in 1756 the first recorded public demonstration"; Glasgow removed |
| Artificial Cold | Black found latent heat c. 1761 | year not on the fetched page | year dropped |
| Artificial Cold quote | Bacon, Sylva Sylvarum, "Heat and cold are Nature's two hands" | not verifiable (wikisource / wikiquote gave nothing) | replaced by Boyle's book title of 1665 (epigraph) |
| Ice Trade | "the ship Tuscany" | a brig; sailed 12 May 1833 with 180 tons, arrived September with 100 tons | brig, figures added |
| Ice Trade | Norway shipped lake ice to Britain by mid-century | Norway became the major exporter after 1870, to England and Germany | corrected |
| Ice Trade | Gorrie's machine "for a fever hospital" | patent 6 May 1851; he urged cooling of sickrooms (yellow fever) | "to cool the sickrooms of fever patients" |
| Gas Liquefaction | Cailletet and Pictet "a mist of liquid oxygen", December 1877, Pictet in Geneva | "first droplets of liquid air", 1877, Pictet in Switzerland | "the first fleeting droplets of these gases", 1877, Switzerland |
| Gas Liquefaction | Wroblewski and Olszewski "collected it as a standing liquid" | "first measurable quantity of liquid oxygen" | page wording |
| Gas Liquefaction | Dewar flask 1892 | "around 1892" | "about 1892" |
| Cryopreservation | the mislabelled-bottle story; a calf from frozen semen in 1951; frozen human sperm 1950s; Melbourne 1984 | not on the fetched pages; the Polge page gives chicks 1950 and cattle pregnancies two years later; "Embryo cryopreservation" gives 1984 without a place | story, 1951 calf, human sperm and Melbourne dropped; chicks 1950 and cattle added |
| Laser Cooling | "Wineland's group cooled magnesium ions in 1978" | NIST group (Wineland, Drullinger, Walls) cooled magnesium ions, 1978 | kept |
| Cryogenic Depots | "moved liquid oxygen ... in March 2024" | page: intravehicular propellant transfer in 2024 | "in 2024 ... moved propellant" |
| Induced Torpor | cooling "for twelve to twenty-four hours"; surgeons "in the 1950s"; ESA studies | not on the fetched pages | "for many hours"; "surgeons have long cooled patients"; ESA dropped; NIAC 2013 verified ("SpaceWorks Enterprises") |
| Sorbet House | Latini recipes "of lemon, strawberry and sour cherry"; Procope "near the Comedie-Francaise"; Paris lemonade sellers selling ices | flavours not on the page; Procope on the Rue de l'Ancienne Comedie, opened 1686, served ices, 250 Paris cafes in 50 years ("Ice cream") | flavours dropped; the cafe and the 250 cafes kept; lemonade sellers dropped; Latini's "sugar and snow" added ("Sorbet") |
| Ice House of Madras | "round building"; "sold to hospitals, households"; Vivekananda "nine days, lectured"; "only one of three still standing" | built 1842 facing the Bay of Bengal; 1880 business collapsed; Biligiri Iyengar an advocate; Castle Kernan after a friend and judge; stay 6-14 February 1897; Ramakrishna Math, exhibition | round / buyers / lectures / "only one standing" dropped; dates and names as the page |
| Kamerlingh Onnes Laboratory | school for instrument makers; "for fifteen years the only place"; named after him in 1932 | none of the three on the fetched page; instruments in the Boerhaave Museum and the helium apparatus in the physics lobby are | the three dropped; the two displays added |
| capstone | "several thousand delegates"; Onnes on its commissions; founded by treaty in 1920 | 5-10 October 1908 at the Sorbonne, over 5,000 participants; association 25 January 1909 by delegates of 35 countries; reorganised 21 June 1920 | page facts; Onnes dropped |
| Frozen Zoo | founded 1975; cells frozen in 1980; northern white rhino stem cells | "Frozen zoo" says 1972, "Kurt Benirschke" says 1975 (disagreement: text says "the 1970s"); clone Kurt born 2020 from the stallion Kuporovic (died 1998); black-footed ferret listed | "the 1970s"; stallion died 1998; ferret in place of the rhino; 11,500 samples / 1,300 species added |
| Cold Trap Cryostore | Diviner measured below minus 240 C | no temperature on the fetched pages | dropped; "cold enough to keep water ice for billions of years" ("Cabeus"); LCROSS 9 October 2009 ("LCROSS") |
| LC-39 Hydrogen Sphere | 850,000 gallons; perlite; 1.25 million gallons in 2022, largest in the world | not on the fetched pages | numbers and "largest" dropped; Saturn V upper stages, flare stack, shuttle-era survivors kept (pages) |
| Ice Ship | ice as ballast; South America | not on the fetched pages | dropped; Favorite 1806, Tuscany 1833 figures, three pence a pound added |

## Still VERIFY (for the reviewer)

1. Thoreau's sentence opening "Thus it appears that the sweltering inhabitants" (the rest, "...of Charleston and New
   Orleans, of Madras and Bombay and Calcutta, drink at my well", is confirmed by the "Walden Pond" snippet).
2. The NASA ground demonstration of zero-loss liquid hydrogen storage at Kennedy in the 2010s (Cryogenic Depots
   pedia, LC-39 pedia) and the new 39B sphere taking up the method (LC-39 pedia).
3. "seventy years before" for the Bose-Einstein prediction (Bose and Einstein 1924-25; general knowledge).
4. Hibernating lemurs (Induced Torpor pedia; general knowledge of the fat-tailed dwarf lemur).

## Cross-check with the helper report (content/r11/research/factfetch/fetch_027_a74deb2f58.md, read 2026-11-28)

The report agrees with every fact kept above. One change made from it: the 2002 trials are "one in Europe and the
other in Australia" (Targeted temperature management), so the Induced Torpor pedia now says Australia instead of
Melbourne. It also confirms Wyeth's cutter in 1825, the Cabeus plume (about 5.6 percent water by mass), Vivekananda's
stay of 6-14 February 1897, and that the Sylva Sylvarum quote could not be found (the Bacon quote stays dropped).
