# Review of batch JT (the Tile) - reviewer r14-rev-t2, 2026-12-05

## 1. Rebuild and re-check
Before: generator own checks 0; `names_r14.py --batch JT` 0 clashes; `validate_r14.py` ERRORS: 0 WARNINGS: 0;
`cost_r14.py check` 0 PRICE / WEAK. After my changes (texts and one art brief only): the same four results.

## 2. Against the plan
All 13 rows of `plan\thread_buildings_r14.tsv` (JT) are present on their plan technologies; the 4 technologies are
the plan's (Types, cells, prerequisites untouched; `techs_JT.tsv` carries only advisor / flavours / quote source).
Homes: planned columns 46, 47, 61, 79 (>= 40), none bGlobal or disabled. Plan effect phrases the author replaced
(notes 1) checked: production percent for "cheaper large buildings", happiness for "cheaper cathedrals", air
pollution for "lead sickness" - accepted (no cleaner tag; the substitutes are modest).

## 3. Facts (pages fetched by me 2026-12-05: Wikipedia Roof tiles, Imbrex and tegula, Antefix, List of ancient
Greek and Roman roofs (raw table: Basilica Ulpia 113 AD truss 25.16 m, Old St Peter's 330 AD), Basilica Ulpia,
Trajan's Forum, Hospices de Beaune, Great Coxwell Barn, Tithe barn, Timber framing, Plumber, Spire, Worshipful
Company of Tylers and Bricklayers, Compagnons du Devoir, Slate, Slate industry in Wales, Penrhyn Quarry; Gutenberg
eBook 20239 for both Vitruvius quotes)
Quotes: Luke 5:19 KJV wording correct; Vitruvius IV.2.1 and VIII.6.11 (Morgan 1914) verbatim in the Gutenberg text.
Changed (claims the sources did not carry, or put in the wrong place):
- Slate Quarrying quote attribution: "cards in the windows" -> "written in the front windows" (the source says the
  locals wrote it in their windows; it does not say cards); quote source line updated.
- Slate Quarry: Greaves's machines were introduced at Blaenau Ffestiniog, not Penrhyn - the text now says so.
- Antefix Workshop: "heads of gods ... lions" not in the source -> "heads of humans and mythological creatures";
  palmette named as the anthemion.
- Carpenter's Framing Yard: "until standard sawn sizes made interchangeable timbers possible" (unsourced) -> "where it
  remained common into the early nineteenth century" (source).
- Great Barn: "passed to lay landlords" -> the Crown sold the manor to a local landowner (1540); National Trust since 1956.
- Hospices de Beaune: "patterns that became a sign of Burgundian building" (unsourced) -> the hospital counts among
  the finest Burgundian buildings of its century (source).
- Tiler's Yard: Roman tiles "fixed on battens" (unsourced) -> laid so the narrow lower end nestles into the tile below.
- Roofing Tile Works: Mangalore tiles "followed the same designs" -> "later followed the Ludowici pattern" (source).
Everything else in the texts matched the fetched pages.

## 4. Text rules
ASCII, no percent sign, no ':' in a Description (validator clean), museum tone; no living persons, no brands.

## 5. Engine sense and balance
Printed live neighbours at live columns 44-49 (Potter's Workshop, Toy Maker, Guild Hall, Bailiwick, Artesian Well,
Townclock, Masterpiece Hall, Drainage Adit, Dragon Kiln...). The ordinary buildings (+1..+4 hammers, +1..+3
culture, -5/-10 maintenance, +1/+2 health) are at or below these neighbours of 332-380 hammers. Chains: Tile Kiln ->
Roofing Tile Works and Tiler's Yard -> Slater's Yard (`ReplacementBuildings`; each successor strictly better);
every gate naming a replaced building lists the whole line in `PrereqOrBuildings`; the capstone's prerequisites
(Antefix Workshop, Carpenter's Framing Yard) are never replaced. Great Barn's 10 percent food kept is a growth help,
not a food gift (Granary-type tag). Wonders: Basilica Ulpia 1.16 x, Hospices 1.12 x of the era median - inside the
band; gates (pop 6 + Framing Yard; pop 7 + Tiler's/Slater's Yard) can be met. Dates: Basilica 112-113 on a
Classical tech, Hospices 1443-52 on a Medieval tech - no re-home (decision 12).
Capstone Roofers' Guildhall: generic name, no real-institution date (decision 17 does not apply); prerequisites 2 + 2
with `bForceNoPrereqScaling`; value 8.4 against the tool target 7.6 (1.10 x - the effects are whole numbers, the
next step down is 4.2, so 1.10 is the nearest). See the coordinator point below about the investment definition.

## 6. Art
21 rows (4 tech icons, 13 building icons, 3 splashes). Slater's Yard's brief (a slater on a ladder at a roof)
read like Tiler's Yard (ladder against a roof): rewritten as a slate-dressing bench with a slater's knife and
scaffold poles. Other silhouettes differ; no emblems, flags or faces of real persons.

## Open
- Capstone strength against the inclusive bar (DECISIONS_R14 23 / 25, counting copies: 760 + 2 x 280 + 2 x 280 =
  1880, bar 18.9; value 8.4) is left to the end-of-round capstone pass, as decision 23 orders. Not reworked here.
