# Review of batch RX (the Helix) - round 11, r11-rev-t5, 2026-11-28

Plan FINAL. Generator `gen_rx.py` (pre-review copy `gen_rx.py.pre_review`), verifier `verify_rx.py`
(`verify_rx.py.pre_review`).

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_rx.py` | no PROVISIONAL line (all 7 technologies in the plan); 13 buildings, 1 unit, 1 re-home | 13 buildings, 0 units, 67 texts, 25 art rows, 0 re-homes |
| `names_r11.py --batch RX` | 0 clashes | 0 clashes |
| `validate_r11.py staging\RX` | ERRORS 0 WARNINGS 0 | ERRORS 0 WARNINGS 0 (final files) |
| `verify_rx.py` | ERRORS 2 (Sanger Centre below the Atomic median; Seed Collecting Expedition hidden at once) | ERRORS 0 WARNINGS 0 |

Verifier fixes: the capstone target now counts the prerequisite buildings (the capstone rule's investment; it used the
capstone's own cost only and so passed 62.5 against "14.7"); 0 units allowed; Mars-only space building allowed; no
unit file needed.

## 2. The rulings

- **Seed Collecting Expedition DROPPED**: Mendelian Inheritance is at x 95 on the final grid, after both upgrade
  targets (Motorcycle x 79, Long-Range Patrol x 90): window 0, hidden from the start (and it would have been the
  fourth Industrial recon party). The thread has no unit (allowed, DECISIONS 10). Unit and art-define files are no
  longer written (stale ones removed); its art row and texts are gone; Mendelian Inheritance's Strategy no longer
  names it.
- **Perchlorate Bioremediation Plant -> Mars-only** (`MAPCATEGORY_MARTIAN`). Its gate "a Regolith Bioreactor in the
  city" was removed: the bioreactor is an orbital building (CISLUNAR + SOLAR_SYSTEM) that a Mars city cannot build, so
  the gate would never be met. Caps unchanged (Transhuman ordinary: commerce 18 of 60, production 5 of 15, health 2 of
  5); texts say "only a city on Mars". The thread keeps two space buildings on its latest technology.
- **CRISPR Toolkit re-home WITHDRAWN**: `rehome_check_r11.py` says SAFE-LATER, but the live World Wonder would move
  from Gene Manipulation x 121 to Genome Editing x 135 on the new grid = 14 columns later (11 cost columns) - over the
  9-column limit for live wonders. `rehome_RX.tsv` holds the header only.
- **Capstone** John Innes Horticultural Institution: trimmed to the capstone rule EXACTLY by `tools\capstone_plan.py`'s model (investment = own iCost + the iCost of prerequisite WONDERS, `capstone_scan.py`; a thread capstone's prerequisites are ordinary buildings, so investment = own 1740): target 1.5 x 1740 x 5.63 / 1000 = **14.69**; was 62.5, now **15.00** (1.02): every Histology Laboratory and Plant Breeding Station (its prerequisites) +1 research and 1 Great Scientist point remain (the Hall of Evolution line, own research / culture, Scientist slots, education removed; Strategy updated). `bForceNoPrereqScaling 1` (see RR's review). Name: the institution's historical name (1910-1960; today the John Innes Centre) - allowed as a historical name.
- **The Sanger Centre** (WW) was 4.80 per 1,000 against the Atomic median 5.24: research 14 -> 19, value 53.5 (1.01 x).
  Its name is the body's historical name (later the Wellcome Trust Sanger Institute, today the Wellcome Sanger
  Institute; the reference page lists "The Sanger Centre" as a former name) - kept.
- Other wonders: Virchow 1.40, Down House 1.23, Mendel's Garden 1.03 (Industrial). No empire-wide line; Sanger's +10
  percent research is local.
- Disease agents and gene drives stay museum labels: what was done, who debated it, how containment works; no method.
- Strategy texts no longer end on "it leads to <technology>" (the generator appended the plan's dependents).

## 3. Facts and quotations

| item | finding | change |
|---|---|---|
| Sanger 1988 quotation | NOT on Wikiquote; the wording is printed in Paul Berg, "Fred Sanger: a memorial tribute", PNAS 2014 (PMC3903207), attributed "Frederick Sanger, 1988" | kept; source line names the secondary printing |
| Mendel, Bateson's translation | "The value and utility of any experiment are determined by the fitness of the material to the purpose for which it is used" - verbatim on mendelweb.org, section 2 (not the introduction) | source corrected |
| Outer Space Treaty quotation | the words are the SECOND sentence of Article IX, and the text prints "the Moon" (Wikisource) | source corrected; "Moon" |
| Nobel 2020 citation, CBD Art. 8(h) | confirmed (nobelprize.org; helper) | none |
| Mendel: entered the abbey 1843; abbot 1868 | entry year not on the reference page; abbot year inconsistent there (1867 / 1868) | Mendel's Garden: "As a young man ...", "When he was elected abbot ..." |
| 28,000 plants 1856-1863; death 1884; Napp and Vienna 1851 | confirmed | none |
| Gene drives 2015 "laboratories in California and in London ... fruit flies and malaria mosquitoes" | the page says "yeast (Saccharomyces), Drosophila and mosquitoes", no places | rewritten to the page |
| 2018 caged Anopheles gambiae collapse | confirmed (PubMed 30247490: 100 percent within 7-11 generations, total collapse) | none |
| WHO framework "in 2021" | Wikipedia: WHO/TDR guidelines June 2014; the second edition is 2021 - two dates | year removed |
| Terni large cages 2021 | confirmed (PubMed 34321476) | none |
| Perchlorate "about half a percent ... Phoenix 2008"; Davila 2013 "bacteria that breathe perchlorate ... release oxygen" | pages disagree on the share (about 0.5 / 0.6 / 0.5-1 percent); Davila's abstract proposes "a biochemical approach" for removal that "could be used to obtain oxygen" | share removed; Davila sentence rewritten to the abstract; pedia trimmed into the 60-110 window |
| Verseux 2021 Bremen, 100 hPa N2/CO2, Anabaena, regolith analogue | confirmed (PubMed 33664714) | none |
| Deinococcus 1956 Oregon, about 1,000 x a lethal human dose; tardigrades Foton-M3 2007, ten days | confirmed (helper; Tardigrade page) | none |
| Virchow's museum 27 June 1899, 23,066 preparations, five floors, lay visitors until 1914, about 1,800 survived WWII, reopened 1998 | confirmed (de.wikipedia Berliner Medizinhistorisches Museum) | none |
| Sanger Centre 1992 / Hinxton 1993 / Wellcome + MRC / Sulston / "had better be good"; C. elegans 1998 first multicellular genome; Bermuda principles 1996 | confirmed (Wellcome Sanger Institute, C. elegans, Bermuda Principles pages) | none |
| John Innes 1910 Merton Park, Bateson first director, composts 1930s, Norwich 1967; Vavilov with Bateson 1913-1914 | confirmed (John Innes Centre, Nikolai Vavilov pages) | none |
| Svaloev 1886; Biffen, Little Joss 1910, first director of the Plant Breeding Institute | confirmed | none |
| Huxley at Yale 1876 (Marsh's horses); Boehm's Darwin statue (1885); Down House 1842 / 1882 / museum 1929 | confirmed (Marsh page; Boehm statue page; helper) | none |
| Gene therapy 1990 (ADA-SCID, aged four), 1999 death, French leukaemias; first CRISPR medicine UK November 2023 | confirmed (Gene therapy, Exagamglogene autotemcel pages) | none |
| Remak and Virchow, division | confirmed (Robert Remak page) | none |

Era words: none. The plan's arrows Comics -> Cell Theory and Integrated Air Defense -> DNA Sequencing are layout
arrows; no text names them. The pedia links the texts do name are true AND prerequisites (achromatic lenses ->
Cell Theory; Molecular Biology -> DNA Sequencing) or plain history.

## 4. Engine sense, art

Space: Regolith Bioreactor CISLUNAR + SOLAR_SYSTEM, Perchlorate plant MARTIAN (named world, allowed by the PH ruling);
both hurry 10000, ratings 1/1/1/1, conquest 66, no food, no per-citizen tag, no percent. Art briefs one line each; the
two space buildings differ (green bioreactor cylinder / row of rust-red tanks).

## 5. Open

- Coordinator: `bForceNoPrereqScaling` (see RR's review).
- Final state: `validate_r11.py` ERRORS 0 WARNINGS 0, `verify_rx.py` ERRORS 0 WARNINGS 0, `names_r11.py` 0 clashes.
