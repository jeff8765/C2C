# Batch KS - fact check (r12-ks, 2026-12-01)

Every name, date, figure and attribution in the texts of `gen_ks.py`, against a source fetched today. Downloaded text is
in `_work\src\` (data only): `w_*.txt` = English Wikipedia raw wikitext (`fetch_ks.py wiki`), `crossref.txt` = Crossref
records (`crossref_ks.py`), `openalex.txt` = OpenAlex abstracts (`openalex_ks.py`), `s2_abstracts.txt` = Semantic
Scholar records, `u_sfh_vondrak.txt` = a secondary summary page. "CR" = Crossref record (authors, title, journal, year,
volume, pages, DOI) - the bibliographic data of a paper; "abstract" = its published abstract.

## Papers and proposals

| claim in the texts | source | status |
|---|---|---|
| Carl Sagan, "Planetary Engineering on Mars", Icarus, 1973 (asked how Mars might be made habitable) | CR: Icarus 20(4) 513-514, Dec 1973, doi 10.1016/0019-1035(73)90026-2; `w_Terraforming.txt`: "Sagan also visualized making Mars habitable for human life in an article published in ... Icarus, 'Planetary Engineering on Mars' (1973)" | OK |
| (second pass, project Darkening the Polar Caps) Sagan 1973, a short note: "some one to ten billion tonnes of dark, low-albedo material, carried to the permanent polar caps over the course of a century, might turn Mars towards much more Earth-like conditions, and a dark plant growing on the polar snows might do the same" | the paper's abstract in NASA's NTRS record 19740040296 (`src\u_ntrs_sagan1973.txt`): "Some 1 to 10 billion metric tons of low albedo material, transported during the course of a century to the permanent Martian polar caps, may be capable of rapidly transforming Mars to much more earth-like conditions. Alternatively, the introduction to Mars of a dark plant which grows on the polar snows might accomplish the same objective."; two pages (Icarus 20, 513-514) = "short note" | OK |
| "In the same year Joseph Burns and Martin Harwit published their own paper on a more habitable Mars" | CR (row below) | OK (title / year only) |
| Joseph Burns and Martin Harwit, "Towards a More Habitable Mars - or - The Coming Martian Spring", Icarus, 1973 (source of the project's name) | CR: Icarus 19(1) 126-130, 1973, doi 10.1016/0019-1035(73)90145-0 | OK (title only; the paper's content is not claimed) |
| Robert Zubrin and Christopher McKay, 1993: energy to turn the south polar cap's CO2 into air with orbital mirrors or factory (halocarbon) gases | CR: "Technological requirements for terraforming Mars", 29th Joint Propulsion Conference, 1993, doi 10.2514/6.1993-2005; `w_Terraforming_of_Mars.txt` line 280 ("The overall energy required to sublimate the CO2 from the south polar ice cap was modeled by Zubrin and McKay in 1993 ... orbital mirrors ... halocarbon greenhouse gases") | OK |
| Fluorine gases "thousands of times stronger than carbon dioxide" | `w_Terraforming_of_Mars.txt` (greenhouse gases section: "a greenhouse effect thousands of times stronger than that of CO2"; fluorine-based preferred) | OK |
| Margarita Marinova, Christopher McKay and Hirofumi Hashimoto, 2005: measured which fluorine gases warm Mars best | CR + abstract (`openalex.txt`): "Radiative-convective model of warming Mars with artificial greenhouse gases", J. Geophys. Res. Planets 110 (E3), 2005; abstract: lab spectra of seven gases, C3F8 the strongest, best mixture of four fluorine-based gases | OK |
| Robin Wordsworth and colleagues (2019): silica aerogel, "solid-state greenhouse", 2-3 cm let light through, block ultraviolet, keep ground above melting point | CR: Wordsworth, Kerber, Cockell, Nature Astronomy 3(10) 898-903, 2019; abstract (`s2_abstracts.txt`): "a 2-3 cm-thick layer of silica aerogel will simultaneously transmit sufficient visible light for photosynthesis, block hazardous ultraviolet radiation and raise temperatures underneath it permanently to above the melting point of water" | OK (first name Robin: `w_Terraforming_of_Mars.txt` reference "first1=Robin"; the co-authors are not named in the text) |
| Robert Haynes, biophysicist, named "ecopoiesis" in 1990; "fabrication of a sustainable ecosystem on a currently lifeless, sterile planet" | `w_Terraforming.txt`: "biophysicist Robert Haynes ... contributed the neologism Ecopoiesis"; Haynes, R.H. (1990), "Ecce Ecopoiesis: Playing God on Mars", in MacNiven (ed.), Moral Expertise, Routledge; definition quoted there | OK. The texts gloss it as "the making of a self-sustaining ecosystem" / "the fabrication of a sustainable ecosystem on a lifeless planet" |
| Christopher McKay, "On Terraforming Mars", 1982 | CR: Extrapolation 23(4) 309-314, 1982, doi 10.3828/extr.1982.23.4.309 | OK. The plan's "McKay 1982, JBIS" could not be found; the verified 1982 paper is used |
| James Graham, Astrobiology, 2004: greening as a descent down a high mountain - polar desert, tundra, boreal forest | CR: Astrobiology 4(2) 168-195, 2004; abstract (`openalex.txt`): "compared with a descent down a high mountain ... Beginning with a polar desert, the sequence of ecosystems passes through tundra, boreal forest, and temperate ecosystems" | OK |
| NASA NIAC funded a Mars Ecopoiesis Test Bed in 2014, a small sealed capsule for Earth organisms in Martian soil | `w_Terraforming_of_Mars.txt` "Funded research: ecopoiesis" (NIAC 2014 Phase 1 selection, "Mars Ecopoiesis Test Bed", total length about 7 cm, seals Martian soil with oxygen-producing Earth organisms) | OK |
| Richard Taylor, 1992, JBIS: paraterraforming / the worldhouse; transparent roof a kilometre or more above the ground, towers and cables, breathable air, region by region | `w_Terraforming.txt`: Taylor, Richard L. S. (1992), "Paraterraforming - The world house concept", JBIS 45(8) 341-352; "a transparent roof held one or more kilometers above the surface, pressurized with a breathable atmosphere, and anchored with tension towers and cables at regular intervals" | OK. "The enclosure covers most of a world's usable ground" = "encompasses most of the planet's usable area"; "the Moon is among the worlds proposed" = same section: "Potential targets for paraterraforming include Mercury, the Moon, Ceres and the gas giant moons". "Valley by valley" is said of the game, not of Taylor |
| Richard Vondrak, Nature, 1974: lunar vacuum "a fragile state that could be modified by human activity"; each Apollo landing roughly doubled the atmosphere's mass for a while; a release of about a billion tonnes would be ionized only at its outer fringe and persist for centuries; Earth-density atmosphere judged impractical | CR: "Creation of an artificial lunar atmosphere", Nature 248 (5450) 657-659, 1974; content from a SECONDARY page (`u_sfh_vondrak.txt`, spaceflighthistory.blogspot.com, 2018) which quotes the paper | OK as secondary (the Nature page and abstract could not be read: the publisher blocks scripts, no abstract in Crossref / OpenAlex / Semantic Scholar). If a reviewer wants a primary check: the Nature PDF |
| Oxygen freed from lunar rock for a lunar atmosphere | `w_Terraforming.txt` (Landis 1990, Analog "Air Pollution on the Moon": oxygen "produced by reducing the oxygen from an amount of lunar rock") | OK |
| Paul Birch, "Terraforming Venus Quickly", JBIS, 1991: slatted shade of mirrors near the inner (L1) Lagrange point; freezing CO2 out; bury it or ship it off-world, perhaps for Mars; heat pipes; about 3.5 bar of nitrogen left; water by breaking an icy moon of Saturn or by hydrogen (Bosch reaction: water and graphite); a rotating mirror (soletta) for a day | `w_Terraforming_of_Venus.txt` lines 150, 177, 188, 192, 201, 218, 264 (citation: JBIS 44, 157-167, 1991, bibcode 1991JBIS...44..157B) | OK. The plan's "freeze-out in about two centuries" is NOT used: the paper (orionsarm.com PDF, `dl\birch1991.pdf`) is a scan without a text layer |
| CO2 triple point about minus 57 degrees Celsius; critical point | `w_Terraforming_of_Venus.txt` line 188: triple point 216.592 K (-56.558 C) | OK |
| Venus surface "averages about 460 degrees Celsius" | `w_Terraforming_of_Venus.txt` infobox: mean 737 K = 464 C | OK |
| Geoffrey Landis, 2011: reviewed the Venus schemes; they demand immense energy or far advanced technology | CR: "Terraforming Venus: A Challenging Project for Future Colonization", AIAA SPACE 2011, doi 10.2514/6.2011-7215; abstract (`openalex.txt`): "this would be a difficult project; requiring an unreasonable amount of energy, or the use of highly advanced technologies" | OK |

## History of exploration and protection

| claim | source | status |
|---|---|---|
| COSPAR 1964, Resolution 26: Mars not to be biologically contaminated until the search for life has been satisfactorily carried out | `w_Planetary_protection.txt` lines 15-17 (quotes the resolution) | OK |
| 1976: two Viking landers, four kinds of biology experiment; most scientists put the signals down to soil chemistry; question open | `w_Viking_lander_biological_experiments.txt` line 5 ("each carried four types of biological experiments"), line 31 ("Though most of his peers concluded otherwise, Levin still holds ..."), perchlorate discussion lines 19 ff. | OK |
| "Comparative planetology" named by George Gamow | `w_Comparative_planetology.txt`: "The term 'comparative planetology' was coined by George Gamow" | OK |
| Mariner 2 passed Venus on 14 December 1962; hot surface under cool clouds | `w_Mariner_2.txt` ("passed as close as 34,773 km to Venus on December 14, 1962"; "revealing that Venus has cool clouds and an extremely hot surface") | OK |
| Mariner 9 first spacecraft to orbit another planet, reached Mars 14 November 1971, mapped most of the surface | `w_Mariner_9.txt` (arrival November 14, 1971; "Mariner 9: First Spacecraft to Orbit Mars"; 7,329 images covering 85 percent of the surface) | OK |
| Pioneer Venus entered orbit round Venus on 4 December 1978 | `w_Pioneer_Venus_project.txt` line 10 ("The Pioneer Venus Orbiter entered orbit around Venus on December 4, 1978") | OK |

## Persons named

All are scientists named only as authors of published work (rule 9: proposals under their real names; none is an item
name). Living persons among them: Martin Harwit (`w_Martin_Harwit.txt`, born 1931), Robert Zubrin, Christopher McKay,
Margarita Marinova, Hirofumi Hashimoto, Robin Wordsworth, Geoffrey Landis, James Graham, Richard Vondrak, Richard Taylor -
named for their publications, as round 8's DG named Zubrin and McKay. Deceased: Carl Sagan, George Gamow, Robert Haynes,
Joseph Burns (`w_Joseph_A_Burns.txt`, died 2025), Paul Birch (2012, `w_Paul_Birch.txt` disambiguation: "Paul Birch
(writer) (1956-2012), British author and astronomer").

## Not used (could not be verified)

- Burns and Harwit's method, Birch's two-century timescale, McKay 1982
  in JBIS (the plan's citations) - left out of every text.
- Laura Kerber / Charles Cockell first names (Crossref gives initials only) - the text says "Robin Wordsworth and colleagues".
