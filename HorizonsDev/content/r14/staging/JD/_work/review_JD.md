# Review of batch JD (the Deed) - reviewer r14-rev-t2, 2026-12-06

## 1. Rebuild and re-check
Before: verify_jd ERRORS 0; names 0 clashes; validator ERRORS: 0 WARNINGS: 0; cost check 0 PRICE / WEAK.
After: the same (verify_jd ERRORS 0 after its chain rule was brought to decision 26, see 5); Napoleonic Cadastre
1.58 x the era median; capstone 1.14 of the counting-copies bar (ignore the CAPSTONE-HIGH flag on the older bar).

## 2. Against the plan
13 plan rows, 7 technologies as the plan (columns 46-125, none bGlobal or disabled). Plan effect substitutes (no
food: production / gold / health; "cheaper improvements" -> research and education) accepted - modest and in kind.

## 3. Facts and quotations (fetched by me: Gutenberg 3300 Wealth of Nations, 829 Gulliver; theoi.com Ovid Fasti II;
the author's `_work\src` extracts read against the text)
- Ovid (Frazer), Smith V.2 ("The survey of the duchy of Milan, which was begun in the time of Charles VI., was not
  perfected till after 1760. It is esteemed one of the most accurate that has ever been made."), Swift II.7:
  verbatim (ellipses correct). Jeremiah 32:10 and Habakkuk 2:2 KJV, UDHR article 17(2): correct wording.
- King James verses: two in this thread (Jeremiah, Habakkuk) - inside decision 24's limit; no change.
- Land Information Systems: Lee Pratt's name removed ("after he met the head of the Canada Land Inventory") -
  the sources do not show he is dead (decision 19).
- Remaining claims match the author's fetched extracts (Orange 35 BC / AD 77 / 1856 / 1949-53 / Piganiol 1962;
  Milan 1718 / 1722-23 / 1760; France 1802 / 1807 / ~100 million parcels / 1930; Torrens 1858 / 1875; HM Land
  Registry 1862 / Follett / 1875 / 1897 / 1925; NL 1916 / 1924; Flurbereinigung 1953; CGIS 1960-62).

## 4. Text rules
ASCII, no percent, no ':' in names, museum tone; no brands (the capstone name is generic).

## 5. Engine sense and balance
- **Free hand-over removed (decision 26).** The author's chains wrote `ObsoletesToBuilding` (the notes say so).
  `emit_jd.py` now writes it only if the table sets `FREE_HANDOVER = True` (it is False): chains are ObsoleteTech
  (the successor's tech) + `ReplacementBuildings`. `verify_jd.py` check 3 now requires the tag to be absent.
  Tech and building strategy texts that said "turns X into Y" / "becomes Y" now say Y replaces X / X goes out of use.
- **Chain lock-out fixed.** The Cadastre of Orange required a Boundary Stone Field in the city, which is replaced
  at Cadastral Survey - a city without the wonder would lose the chance for good. The gate is now
  `PrereqOrBuildings` Boundary Stone Field / Parcel Map Office / Parcel Database Centre; texts updated. Other gates
  (Napoleonic Cadastre: Cadastral Office; capstone: Notary's Office, Cadastral Office) name chain ends.
- Successors are at least as good as their predecessors in every yield (checked all five links).
- **Napoleonic Cadastre trimmed (decision 24):** education 2 dropped; value 22.5 against 14.2 = 1.58 x the median
  (was 1.61). Cadastre of Orange 1.50 x. Dates: AD 77 on a Classical tech, 1807 on a Renaissance tech - no re-home.
- Capstone Land Registry Court stands (decision 25): 21.4 against the counting-copies bar 18.8 = 1.14.

## 6. Art
Changed: Agrimensor's School (a groma, same as the Centuriation tech icon) -> a columned schoolroom with a
geometry board; Notary's Office (an open register and quill, same as the Notarial Registers tech icon) -> an
arcaded town-house front with a seal-press; capstone doorway "carved coat of arms" (a state emblem) -> a carved key
and scroll. Others differ.

## Open
- None for this batch.
