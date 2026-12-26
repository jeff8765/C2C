# Batch JQ - thread "the Proof" (round 14 "Cavalcade", Part I) - author r14-th4, 2026-12-05

Generator `_work\gen_jq.py` (+ `emit_jq.py`, the JY emitter); own checks `_work\verify_jq.py`; sources in `_work\src\` (first line
= URL; `_work\fetch.py`). Outputs: `Modules\Horizons\Horizons_JQ_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_JQ_CIV4GameText.xml`,
`techs_JQ.tsv`, `_work\art_JQ.tsv`. State: validator `ERRORS: 0  WARNINGS: 0`; cost check 0 PRICE / WEAK; names 0 clashes (13
names claimed for JQ); verify 0 / 0.

## 1. The list

| Type | name | kind | tech (column, cost_col) | gates | effect | chain |
|---|---|---|---|---|---|---|
| BUILDING_HZ_RECKONING_SCHOOL | Reckoning School | REG 580 | Symbolic Algebra (79, 60) | - | +2 gold +2 research, education 5 | obsolete at Set Theory -> Mathematical Seminar |
| BUILDING_HZ_COSSISTS_STUDY | Cossist's Study | REG 580 | Symbolic Algebra | - | +3 research, Great Scientist 1 | never obsolete (capstone prerequisite) |
| BUILDING_HZ_PROBLEM_CHALLENGE_BOARD | Problem Challenge Board | REG 580 | Symbolic Algebra | - | +2 research +2 culture, tourism 1 | - |
| BUILDING_HZ_MATHEMATICAL_TRIPOS_HALL | Mathematical Tripos Hall | REG 580 | Number Theory (80, 60) | - | +1 research, +10 pct research, education 8 | obsolete at Set Theory -> Mathematical Seminar |
| BUILDING_HZ_ACADEMY_PRIZE_COMMITTEE | Academy Prize Committee | REG 580 | Number Theory | - | +1 gold +1 research, Great Scientist 2 | never obsolete (wonder gate) |
| BUILDING_HZ_DISQUISITIONES_ARITHMETICAE | Disquisitiones Arithmeticae | WW 3480 | Number Theory | pop 6, Academy Prize Committee in city | +8 research, +10 pct research, Great Scientist 2, education 8 | - |
| BUILDING_HZ_MATHEMATICAL_SEMINAR | Mathematical Seminar | REG 870 | Set Theory (99, 70) | - | +3 research, +10 pct research, education 10 | from Reckoning School and Tripos Hall; never obsolete |
| BUILDING_HZ_MATHEMATICAL_SOCIETY | Mathematical Society | REG 870 | Set Theory | - | +1 gold +3 research, 1 Scientist slot, education 5 | - |
| BUILDING_HZ_FOUNDATIONS_SEMINAR | Foundations Seminar | REG 870 | Set Theory | - | +2 research +3 culture, education 5 | - |
| BUILDING_HZ_INSTITUTE_FOR_ADVANCED_STUDY | Institute for Advanced Study | WW 5220 | Set Theory | pop 8, Mathematical Seminar in city | +12 research, +15 pct research, +25 pct Great People rate (city), Great Scientist 3, education 12 | - |
| BUILDING_HZ_CAPSTONE_PROOF | Mathematical Research Institute | NW (capstone) 1740 | Set Theory | PrereqAmountBuildings 2 Cossist's Study + 2 Mathematical Seminar, bForceNoPrereqScaling | GBEC Cossist's Study +1 research, Seminar +1 research, Challenge Board +1 culture | - |
| BUILDING_HZ_FORMAL_PROOF_LIBRARY | Formal Proof Library | REG 1925 | Proof Assistants (130, 88) | - | +2 production +6 research, education 8 | obsolete at Automated Mathematics -> Theorem Foundry |
| BUILDING_HZ_THEOREM_FOUNDRY | Theorem Foundry | REG 7505 | Automated Mathematics (170, 121) | - | +12 research, +10 pct research, Great Scientist 2, education 15 | from Formal Proof Library |

Technologies (texts only): TECH_HZ_SYMBOLIC_ALGEBRA, _NUMBER_THEORY, _SET_THEORY, _PROOF_ASSISTANTS, _AUTOMATED_MATHEMATICS; no
tech effects.

## 2. Numbers

- Prices: Renaissance 580 / WW 3480; Industrial 870 / 1740 / 5220; Information 1925; Transhuman 7505 (cost_r14).
- Disquisitiones 15.9 vs 14.2 (1.12 x); Institute for Advanced Study 34.6 vs 29.4 (1.18 x); capstone 15.6 vs 14.7 (1.06 x).
- The plan's "Mathematical Society: +research in every city with a university" became a local effect (+3 research and a
  Scientist slot): an ordinary building buildable in every city with an empire-wide line would stack with its own count;
  no live precedent was looked for. The capstone's empire-wide lines are GBEC on the batch's own buildings (RK form).
- "Formal Proof Library: +hammer pct in computing" became +2 production (no tag aims at "computing" without naming live
  buildings; kept simple).
- IAS iGreatPeopleRateModifier 25 is city-local (live tag of many core wonders).

## 3. Decisions and deviations

- Two buildings obsolete into the Mathematical Seminar at Set Theory (cost_col 70 > 60): both its predecessors; no wonder or
  capstone gate names them. Capstone prerequisites (Cossist's Study, Seminar) never obsolete.
- Wonders gated by PrereqInCityBuildings on a never-obsolete building (Academy Prize Committee; Seminar).
- Disquisitiones (1801) sits on Number Theory (Renaissance, column 80) and the IAS (1930) on Set Theory (Industrial, 99):
  both dated LATER than their technology's era, which decision 12 does not touch.
- Automated Mathematics is future: the tech pedia and Theorem Foundry say so in words ("sober extrapolation"). No source
  for "autoformalisation in the 2020s" was fetched (the Automated theorem proving page did not carry it), so the text names
  no date or project for it.

## 4. Sources (fetched 2026-12-05; `_work\src`)

- Viete: https://en.wikipedia.org/wiki/Fran%C3%A7ois_Vi%C3%A8te (New Algebra 1591; vowels / consonants; nullum non problema
  solvere; deciphered letters of the Catholic League). Cossist: https://en.wikipedia.org/wiki/Cossist (Rudolff 1525, title,
  cosa / coss, root sign). Adam Ries: https://en.wikipedia.org/wiki/Adam_Ries (Erfurt school 1518, Annaberg 1522/23, Arabic
  numerals, "father of modern calculating").
- Cubic contests: https://en.wikipedia.org/wiki/Niccol%C3%B2_Fontana_Tartaglia (Fiore thirty questions, 1539 verse to Cardano,
  Ferrari match), https://en.wikipedia.org/wiki/Cubic_equation (Ferrari did better; Tartaglia lost prestige and income).
- Tripos: https://en.wikipedia.org/wiki/Mathematical_Tripos (Senate House Examination until 1824; order of merit 1780-1909; 211
  questions; coaches; oral -> written in the 18th century; senior wrangler remark).
- Prizes: https://en.wikipedia.org/wiki/Prix_Bordin (1835 Bordin bequest; contest; Kovalevskaya 1888; Hadamard 1896).
- Number theory: https://en.wikipedia.org/wiki/Number_theory (pure until the 1970s; public-key cryptography, RSA),
  https://en.wikipedia.org/wiki/Pierre_de_Fermat (Toulouse; little theorem; descent; margin note; 1670 edition),
  https://en.wikipedia.org/wiki/Disquisitiones_Arithmeticae (1798 at 21, 1801 at 24, Leipzig; sections IV-VII; eighth section;
  scholarly Latin), https://en.wikipedia.org/wiki/Richard_Dedekind (cuts; Dirichlet's lectures 1863).
- Set theory: https://en.wikipedia.org/wiki/Set_theory (1874 paper; paradoxes; ZFC), https://en.wikipedia.org/wiki/Georg_Cantor
  (Kronecker; German Mathematical Society 1889, first meeting 1891, diagonal argument, first president; Hilbert quote with
  Mathematische Annalen 95 (1926) p. 170).
- Foundations: https://en.wikipedia.org/wiki/Foundations_of_mathematics (Peirce, Frege 1870s; Russell; Principia; intuitionism /
  formalism; Goedel). Seminar: https://en.wikipedia.org/wiki/Seminar. LMS: https://en.wikipedia.org/wiki/London_Mathematical_Society
  (16 January 1865, De Morgan, University College, Burlington House, talks and journal, charter 1965).
- Proof assistants: https://en.wikipedia.org/wiki/Proof_assistant (LCF 1970s, HOL; Mizar, HOL Light), https://en.wikipedia.org/wiki/Automath
  (de Bruijn 1967), https://en.wikipedia.org/wiki/Rocq (first released 1989), https://en.wikipedia.org/wiki/Mizar_system (1973;
  largest library 2009), https://en.wikipedia.org/wiki/Four_color_theorem (1976 Appel and Haken; 2005 verified),
  https://en.wikipedia.org/wiki/Feigenbaum_constants (Lanford 1982), https://en.wikipedia.org/wiki/Lorenz_system (Smale's 14th problem,
  2002), https://en.wikipedia.org/wiki/Kepler_conjecture (formal proof 2014, accepted 2017).
- Automated: https://en.wikipedia.org/wiki/Automated_theorem_proving (Logic Theorist 1956, JOHNNIAC, 38 of 52; Robbins conjecture).
- IAS: https://en.wikipedia.org/wiki/Institute_for_Advanced_Study (1930; Flexner, Bamberger, Fuld; dental school; no students, classes,
  degrees or laboratories; Veblen; 1933 Fine Hall; Fuld Hall 1939; members). Capstone: https://en.wikipedia.org/wiki/Mittag-Leffler_Institute
  (1916, villa, Djursholm, library), https://en.wikipedia.org/wiki/Oberwolfach_Research_Institute_for_Mathematics (1944, Suess, Reich
  institute, Lorenzenhof hunting lodge, weekly workshops), https://en.wikipedia.org/wiki/Institut_des_hautes_%C3%A9tudes_scientifiques
  (1958, Motchane, Bures-sur-Yvette, modelled on the IAS).
- Quotes: Viete (Viete page); Gauss via Sartorius von Waltershausen 1856 (https://en.wikiquote.org/wiki/Carl_Friedrich_Gauss);
  Hilbert 1926 (Cantor page); Leibniz, De arte characteristica, Gerhardt VII 200 (https://en.wikiquote.org/wiki/Gottfried_Wilhelm_Leibniz);
  Hilbert, Koenigsberg 8 September 1930 (https://en.wikiquote.org/wiki/David_Hilbert).

## 5. Unsure / for the coordinator

- The plan's capstone line names "Gottingen 1929"; not fetched, so the capstone pedia leaves Goettingen out.
- The Gauss "queen" sentence is reported speech (Sartorius 1856); the quote says "as quoted by".
- Tech effects: none of the five has one (rule: at least two thirds empty).
