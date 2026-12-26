# Batch JO - thread "the Palette" (round 14 "Cavalcade", Part I) - author r14-th4, 2026-12-05

Generator `_work\gen_jo.py` (+ `emit_jo.py`, the JY emitter); own checks `_work\verify_jo.py`; sources in `_work\src\` (first line
= URL; `_work\fetch.py`). Outputs: `Modules\Horizons\Horizons_JO_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_JO_CIV4GameText.xml`,
`techs_JO.tsv`, `_work\art_JO.tsv` (21 rows). State: validator `ERRORS: 0  WARNINGS: 0`; cost check 0 PRICE / WEAK; names 0
clashes (13 names claimed for JO); verify 0 / 0.

## 1. The list

| Type | name | kind | tech (column, cost_col) | gates | effect | chain |
|---|---|---|---|---|---|---|
| BUILDING_HZ_COLOURMANS_SHOP | Colourman's Shop | REG 580 | Colour Theory (80, 60) | - | +2 gold +2 culture | obsolete at Colorimetry -> Artists' Colour Works |
| BUILDING_HZ_DYERS_COLOUR_ACADEMY | Dyers' Colour Academy | REG 580 | Colour Theory | - | +2 gold +1 research +2 culture, education 3 | never obsolete (capstone prerequisite) |
| BUILDING_HZ_PRISM_CABINET | Prism Cabinet | REG 580 | Colour Theory | - | +3 research, education 5 | never obsolete (wonder gate) |
| BUILDING_HZ_THEORY_OF_COLOURS | Theory of Colours | WW 3480 | Colour Theory | pop 6, Prism Cabinet in city | +3 research +6 culture (doubling), GBEC Dyers' Academy +1 culture, Prism Cabinet +1 research, Great Artist 2, tourism 2, education 4 | - |
| BUILDING_HZ_PRUSSIAN_BLUE_WORKS | Prussian Blue Works | REG 580 | Synthetic Pigments (80, 60) | - | +2 production +2 gold, air pollution 1 | obsolete at Colorimetry -> Pigment Works |
| BUILDING_HZ_ARTISTS_COLOUR_WORKS | Artists' Colour Works | REG 580 | Synthetic Pigments | - | +1 gold +2 culture, +10 pct culture, Great Artist 1 | from Colourman's Shop |
| BUILDING_HZ_PIGMENT_WORKS | Pigment Works | REG 580 | Synthetic Pigments | - | +3 production +3 gold, air pollution 2 | from Prussian Blue Works; obsolete at Structural Colour -> Photonic Pigment Plant |
| BUILDING_HZ_COLOUR_STANDARDS_OFFICE | Colour Standards Office | REG 830 | Colorimetry (90, 69) | - | +2 gold, +10 pct gold, iTradeRouteModifier 10 | never obsolete (wonder gate) |
| BUILDING_HZ_COLORIMETRY_LABORATORY | Colorimetry Laboratory | REG 830 | Colorimetry | - | +3 research +1 culture, education 5 | never obsolete (capstone prerequisite) |
| BUILDING_HZ_MUNSELL_COLOR_SYSTEM | Munsell Color System | WW 4980 | Colorimetry | pop 8, Colour Standards Office in city | +6 gold +4 research +4 culture, +15 pct gold, iTradeRouteModifier 25, GBEC Standards Office +1 gold, Colorimetry Lab +1 research, Great Artist 2, education 6 | - |
| BUILDING_HZ_CAPSTONE_PALETTE | National Colour Laboratory | NW (capstone) 1660 | Colorimetry | PrereqAmountBuildings 2 Dyers' Colour Academy + 2 Colorimetry Laboratory, bForceNoPrereqScaling | GBEC Prism Cabinet +1 research, Colorimetry Lab +1 research, Dyers' Academy +1 culture | - |
| BUILDING_HZ_COLOUR_PROOFING_HOUSE | Colour Proofing House | REG 2305 | Colour Management (136, 92) | - | +5 gold +4 culture, +10 pct culture | - |
| BUILDING_HZ_PHOTONIC_PIGMENT_PLANT | Photonic Pigment Plant | REG 4145 | Structural Colour (153, 106) | - | +6 production +6 gold +3 culture, iHealth 2, air pollution -2 | from Pigment Works |

Technologies (texts only): TECH_HZ_COLOUR_THEORY, _SYNTHETIC_PIGMENTS, _COLORIMETRY, _COLOUR_MANAGEMENT, _STRUCTURAL_COLOUR; no
tech effects. Advisors: buildings that the plan calls "hammer" use ADVISOR_GROWTH (ADVISOR_PRODUCTION does not exist).

## 2. Numbers

- Prices: Renaissance 580 / WW 3480; Industrial (cost_col 69) 830 / 1660 / 4980; Information 2305; Nanotech 4145.
- Theory of Colours 21.8 vs 14.2 (1.53 x, under the ~1.6 cap); Munsell 35.0 vs 28.0 (1.25 x); capstone 15.6 vs 14.0 (1.11 x).

## 3. Decisions and deviations

- Same-cost_col chains (the plan's Colourman's Shop -> Artists' Colour Works and Prussian Blue Works -> Pigment Works are both
  cost_col 60): both retire at Colorimetry (cost_col 69). Colorimetry needs Impressionism, which gets Synthetic Pigments as an
  AND in the plan, so the successors are always available then.
- Pigment Works -> Photonic Pigment Plant at Structural Colour (106 > 60).
- The plan's "1,400 pages" for Goethe's Farbenlehre was not found in the fetched source; the pedia gives the sourced print run
  (250 + 500 copies, 16 May 1810) instead.
- Theory of Colours (1810) is on a Renaissance technology: dated LATER than its era, so decision 12 does not apply.
- No living company named in texts (the ICC's founders, the Morpho-fibre maker and the London colourman firm are left
  unnamed); the Munsell Color Company of 1917 appears only as "a company".
- Photonic Pigment Plant: "less pollution" as AIR_POLLUTION -2 and iHealth 2 (validator accepts both).

## 4. Sources (fetched 2026-12-05; `_work\src`)

- https://en.wikipedia.org/wiki/Opticks (1704, Latin 1706, seven hues, white a mixture, experimentum crucis)
- https://en.wikipedia.org/wiki/Jacob_Christoph_Le_Blon (Frankfurt; three or four plates, RYB; Coloritto 1725; CMYK forerunner)
- https://en.wikipedia.org/wiki/Michel_Eug%C3%A8ne_Chevreul (Gobelins dye works 1824; black and contrast; simultaneous contrast;
  1839; basis for Impressionism) ; https://en.wikipedia.org/wiki/Gobelins_Manufactory (Gobelin dyers 15th century, Bievre;
  Colbert 1662 for Louis XIV)
- https://en.wikipedia.org/wiki/Theory_of_Colours (16 May 1810, Cotta, 250 grey + 500 white copies; three sections; yellow / blue;
  English 1840 (Eastlake); influence on Runge, Turner, Pre-Raphaelites, Kandinsky; rejected by some physicists; Goethe quote with
  Weimar edition II.4 pp. 295-296)
- https://en.wikipedia.org/wiki/Prussian_blue (Diesbach c. 1706, cochineal, blood-tainted potash; Frisch, 1709 names, Leibniz;
  first modern synthetic pigment; replaced ultramarine; Hokusai) ; https://en.wikipedia.org/wiki/Ultramarine (valued as highly as gold)
- https://en.wikipedia.org/wiki/Scheele%27s_green (1775, published 1778, wallpapers, toys; last wallpaper 1890s) ;
  https://en.wikipedia.org/wiki/Cobalt_blue (Thenard 1802, production 1807) ; https://en.wikipedia.org/wiki/Chrome_yellow (Vauquelin,
  crocoite, chromium) ; https://en.wikipedia.org/wiki/Viridian (1838 Pannetier, secret, Guignet 1859) ; https://en.wikipedia.org/wiki/Zinc_oxide
  (zinc white in oil by 1834)
- https://en.wikipedia.org/wiki/Paint_tube (hand grinding, muller, slab; bladders and syringes; Rand 1841; plein air; Renoir quote) ;
  https://en.wikipedia.org/wiki/John_Goffe_Rand (1801-1873; Boston, London, New York; patent) ; https://en.wikipedia.org/wiki/Winsor_%26_Newton
  (1832, Rathbone Place, Constable nearby; firm not named in the text)
- https://en.wikipedia.org/wiki/James_Clerk_Maxwell (Experiments on Colour 1855; three primaries; photograph 1861) ;
  https://en.wikipedia.org/wiki/Ogden_Rood (Modern Chromatics 1879; purity, luminosity, hue; Seurat) ; https://en.wikipedia.org/wiki/Colorimetry
  (Duboscq 1870; tristimulus colorimeter; spectrophotometer)
- https://en.wikipedia.org/wiki/Albert_Henry_Munsell (1858-1918; Massachusetts Normal Art School; A Color Notation 1905; Atlas 1915;
  company 1917) ; https://en.wikipedia.org/wiki/Munsell_color_system (hue / value / chroma perceptually uniform; irregular solid;
  USDA soil 1930s; 1943 renotations; CIELAB)
- https://en.wikipedia.org/wiki/CIE_1931_color_space (1931; standard observer; Wright 10 observers, Guild 7, 1920s) ;
  https://en.wikipedia.org/wiki/International_Commission_on_Illumination (1913, successor of the 1900 photometry commission; Vienna)
- https://en.wikipedia.org/wiki/Color_management (profiles, gamut, devices) ; https://en.wikipedia.org/wiki/International_Color_Consortium
  (1993, eight vendors, open vendor-neutral system)
- https://en.wikipedia.org/wiki/Structural_coloration (Hooke 1665 Micrographia and quote; Newton 1704; Young; peacock brown pigment;
  applications; 2010 structurally coloured fibre dress, tens of nano layers of polyester and nylon) ; https://en.wikipedia.org/wiki/Photonic_crystal
  (1987 work; opal; butterfly wings)
- Quotes: Goethe (above); Renoir (Paint tube page); Maxwell, letter to William Thomson, Scientific Letters and Papers vol. 1 p. 245
  (https://en.wikiquote.org/wiki/James_Clerk_Maxwell); Albers, quoted in Walch, Color Source Book 1979 p. 98
  (https://en.wikiquote.org/wiki/Josef_Albers); Hooke (Structural coloration page).

## 5. Unsure / for the coordinator

- Renoir's line is quoted from Wikipedia without a primary citation in the fetched text.
- The Maxwell letter is cut after "three independent variables" (the Wikiquote text that follows is garbled).
- Prism Cabinet as a public demonstration room is the plan's idea; no historical "prism cabinet" institution is claimed.
