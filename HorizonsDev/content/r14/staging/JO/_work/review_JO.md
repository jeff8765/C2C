# Review of batch JO (the Palette) - r14-rev-t3, 2026-12-05

## Checks, before -> after
- Before: gen ok; names 0 clashes; validator `ERRORS: 0  WARNINGS: 0`; cost check 13 ok, 0 PRICE / WEAK, 1 CAPSTONE-LOW;
  `verify_jo.py` `ERRORS 0 WARNINGS 0`.
- After: the same lines. CAPSTONE-LOW (National Colour Laboratory, value 15.6, inclusive bar 25.9, ratio 0.60) is left
  to the decision-23 capstone pass.

## Against the plan
- 5 technologies = the 5 JO rows of `plan\techs_r14.tsv`, Types unchanged. 10 ordinary, 2 WW, capstone: all present.
- Decision 12: Theory of Colours (1810) on Colour Theory (Renaissance, col 80) is later than its era - stays; Munsell
  (1905-15) on Colorimetry (Industrial, col 90) - stays. Decision 17: capstone (CIE 1913 / 1931) on Colorimetry - stays.
- Plan effects replaced (notes section 3): same-cost_col chains retire at Colorimetry (Colorimetry needs Synthetic
  Pigments through Impressionism, so the successors are always there); Photonic plant's "less pollution" as
  AIR_POLLUTION -2 and +2 health. Both fine.

## Facts (pages in `_work\src`, read by me)
- Spot-checked: Opticks 1704 / 1706; Le Blon, Coloritto 1725; Chevreul at the Gobelins 1824, law 1839; Gobelins 1662;
  Farbenlehre 16 May 1810, 250 + 500 copies, Eastlake 1840; Diesbach about 1706, Frisch, 1709; Scheele 1775; Thenard
  1802 / 1807; viridian 1838 / Guignet 1859; Rand 1841; Maxwell 1855 / 1861; Rood 1879; Duboscq 1870; Munsell 1905 /
  1915 / 1917 / 1943; Wright 10 and Guild 7 observers; CIE 1913 / 1931; ICC 1993, eight companies; Hooke 1665.
- Decision 19: all persons named are dead; no living firm named.
- Quotes (decision 20; all five were second-hand):
  - Colour Theory (Goethe): the line came from the historical part, which Eastlake never translated, in an unnamed
    English. REPLACED by the preface in Eastlake's translation 1840 (Project Gutenberg 50572): "The colours are acts of
    light; its active and passive modifications."
  - Synthetic Pigments (Renoir): no primary source. REPLACED by George Field, Chromatography, 1835, p. 112, of Prussian
    blue (archive.org chromatographyor00fieluoft). The Renoir saying was also dropped from the Artists' Colour Works
    pedia.
  - Colorimetry (Maxwell to Thomson, 1990 edition, garbled on wikiquote): REPLACED by Maxwell's letter to G. Wilson,
    Edinburgh 4 January 1855, in Scientific Papers vol. 1 (1890), archive.org scientificpapers01maxwuoft: "We have,
    therefore, three elements in our sensation of colour, each of which may vary independently."
  - Colour Management (Albers via Walch 1979): REPLACED by an honest epigraph from the ICC specification ICC.1:2022,
    Introduction (color.org PDF read): "The intent of this format is to provide a cross-platform profile format for
    the creation and interpretation of colour data."
  - Structural Colour (Hooke): wording checked in Micrographia, Project Gutenberg 15491. Kept.

## Changes (all through `gen_jo.py`)
1. The quote fixes above and the Renoir sentence in a pedia.
2. Theory of Colours: +3 research +6 culture -> +2 / +5 (21.8 -> 20.2 against 14.2, 1.53 x -> 1.42 x). Kept above the
   median because 9.6 of its points are per-building lines on two cheap never-obsolete Renaissance buildings; without
   them it is 0.8 x. Munsell 35.0 / 28.0 (1.25 x) kept: pop 8 and a Standards Office in the city.
3. Art: three buttons repeated their tech icon - Artists' Colour Works (squeezed tubes) -> paint mill with granite
   rollers; Colour Proofing House (screen beside printed sheet) -> grey viewing booth with a proof; capstone (horseshoe
   chart) -> glass case of calibration tiles.

## Engine sense and balance
- Chains: Colourman's Shop -> Artists' Colour Works and Prussian Blue Works -> Pigment Works (Colorimetry), Pigment
  Works -> Photonic Pigment Plant (Structural Colour). Wonders gate on the Prism Cabinet and the Colour Standards
  Office, the capstone on Dyers' Colour Academy and Colorimetry Laboratory - all never obsolete. No lock-out.
- Ordinary buildings at the house price; cost check finds none WEAK or overpriced. Negative AIR_POLLUTION accepted by
  the validator.

## Open
- Capstone 0.60 of the inclusive bar: the decision-23 pass.
- The wonder name "Munsell Color System" is also a current trade name of the system's present owner; the Type is
  fixed, but the coordinator may want a display name such as "Munsell Colour Atlas".


## Fix: Munsell display name (r14-th7, 2026-12-06; FIXLIST_R14, decision 32)

- Title checked: the 1915 book is "Atlas of the Munsell Color System" by A. H. Munsell, printed by Wadsworth, Howland
  & Co., Boston, 1915 (Smithsonian Libraries catalogue `atlasmunsellcol00muns`; NIST Technologic Paper 167 (1920) cites
  it the same way; en.wikipedia.org "Albert Henry Munsell": Munsell 1858-1918, A Color Notation 1905, atlas 1915).
  The exact title contains the system's trade name, so "Munsell's <exact title>" would bring that name back. The display
  name is therefore decision 32's **"Munsell's Atlas of Color"**. Coordinator: say if you want a different form.
- Through `_work\gen_jo.py`: the display name changed (claimed for JO with `names_r14.py --exact --mine`; the old claim
  "Munsell Color System" is released). Type `BUILDING_HZ_MUNSELL_COLOR_SYSTEM`, effects, gates and art ids are unchanged.
  The wonder pedia now ends on the work of Albert Munsell: the 1915 atlas (printers, charts cut vertically and
  horizontally into scales of hue, value and chroma), his death in 1918, and the 1943 renotations. The sentence about
  the company founded in 1917 is removed. The trade name no longer appears as an item name in the Colorimetry tech
  strategy, the Colour Standards Office summary / strategy, or the wonder name.
- Art table: the generator rewrites `art_JO.tsv`. Only the display-name column of the wonder's two rows changed
  (icon and splash); ids and briefs are byte-identical.
- Checks: generator ok; `names_r14.py --batch JO` 0 clashes; `validate_r14.py` ERRORS: 0 WARNINGS: 0; `cost_r14.py
  check` 0 PRICE / WEAK (wonder value 35.0, unchanged); `verify_jo.py` ERRORS 0, WARNINGS 1 = "name differs from
  plan", which is intended (decision 32).