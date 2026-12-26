# Review of batch RZ (the Dome) - r11-rev-t4, 2026-11-28, on the FINAL plan

All changes through `_work/gen_rz.py` (the capstone rule in `_work/verify_rz.py` aligned with the other reviews); no
Type or art id renamed. FAST belongs to PC - RZ has no FAST item (checked).

## 1. Rebuild and re-check

| check | before (staged 05:06) | after |
|---|---|---|
| `validate_r11.py staging\RZ` | ERRORS 10 (eight prices off the plan's cost columns, two R9-C1 space prices) | ERRORS 0, WARNINGS 0 |
| `names_r11.py --batch RZ` | 0 clashes | 0 clashes |
| `verify_rz.py` | - | ERRORS 0, WARNINGS 1 (Eclipse Expedition -> Long-Range Patrol: 93 -> 101, exactly 8 columns - passes) |
| generator | | no PROVISIONAL line; eight technologies placed, none dropped |

Technologies (new grid): Star Catalogues 40 (Classical), Naked-Eye Observatories 57 (Medieval), Celestial Mechanics 75
(Renaissance), Astrophotography 93 (Industrial), Heliophysics and Space Telescopes 115 (Atomic, same column - accepted
by decision 10), Multi-Messenger Astronomy 132 (Information), Hypertelescopes 175 (Stellar - moved from Transhuman; the
code comment and Help texts name no wrong era: the Geodesic Mission's "Renaissance" and the Eclipse Expedition's
"Industrial" match their technologies).

Tree claims removed from the technology pedias: "the ground on which Geocentrism built" (not a neighbour), "the
mathematics that grew into Calculus", "the lunar tables of the Sextant", "it led directly to Cosmology" (now: Hubble
showed the spiral nebulae are galaxies), "Forecasting its storms became Space Weather Forecasting", "Satellites"
(not an AND of Space Telescopes; lower case now), "the work of Exoplanet Discovery", "the testing ground of
Unification Physics", "through In-Space Assembly", "...: Gravitational Lensing". Generated Strategy texts no longer
end on "; it leads to <technology>".

## 2. Rulings

- Re-homes on the final plan (`rehome_check_r11.py --table`, new-grid d): ACCEPTED Uraniborg Astronomy 63 ->
  Naked-Eye Observatories 57 (SAFE-EARLIER, -6), James Webb Space Telescope Exoplanet Discovery 123 -> Space
  Telescopes 115 (SAFE-EARLIER, -8), Neutrino Observatory Imaginary Physics 127 -> Multi-Messenger Astronomy 132
  (SAFE-LATER, +5), The Hypertelescope Planet Scouting 174 -> Hypertelescopes 175 (SAFE-LATER, +1). REFUSED: LIGO
  (RISKY - it would strand the live HL capstone "Frontiers of Physics", BUILDING_HZ_LEGACY_PHYSICS, which needs it, by
  3 columns) and Kepler (SAFE, but it stays on Exoplanet Discovery as the ruling allows: the planet-hunting telescope
  belongs to exoplanets). Tech Strategy leads now name only the accepted re-homes.
- Capstone `BUILDING_HZ_CAPSTONE_DOME` "Astronomical Society of London" (Astrophotography): target 1.5 x 1740 x 5.63 /
  1000 = 14.7; now 15.0 (every Astronomers' Terrace and Mural Quadrant +1 research, Great Scientist points 1; was 46
  with own commerce, Orrery and Plate bonuses, education). `bForceNoPrereqScaling 1` after PrereqAmountBuildings as
  round 8's CAPSTONE_BELL. The name is the historical name of today's Royal Astronomical Society (allowed). verify_rz
  counted the ordinary prerequisites into the investment (target 25.2) - aligned with capstone_plan.py and the other
  reviews (own iCost), and it now also fails a capstone above 1.1 x the rule.
- World Wonders vs core median: Lingtai 11.66 / 7.97 = 1.46, Maragheh 9.38 / 6.71 = 1.40, Principia 6.01 / 4.07 =
  1.48, Yerkes 7.26 / 5.63 = 1.29. Their percent lines (+10 research) are local; GBEC only on the thread's own buildings.
- Units, 8-column rule: Geodesic Mission 75 -> Eclipse Expedition 93 (18), Eclipse Expedition 93 -> Long-Range Patrol
  101 (8). Geodesic Mission price: the column-median rule gave 2320 (cost_col 60, a skewed column) -> 420 (clone Survey
  Party 400, same strength). NOTE: RL's Epigraphic Expedition is also a Survey Party clone at column 75 (Decipherment);
  two thread recon units of one column - both honest subjects, the coordinator may keep or thin them.
- Space buildings (Hypertelescopes, Stellar, cost_col 131): commerce 45 and 35 under the Stellar cap; one percent
  modifier (+3 research) on the Stellar Imager only; no food.

## 3-4. Facts and quotations (no saved report for RZ; my own page fetches)

- Leavitt quotation ("follows Wikipedia - verify or replace"): en.wikiquote prints the passage of Harvard Circular 173
  with its surrounding sentences as "A straight line can readily be drawn among each of the two series of points
  corresponding to the maxima and minima, thus showing that there is a simple relation between the brightness of the
  variables and their periods"; Wikipedia's two articles print a variant ("can be readily drawn", "Cepheid
  variables"). The quote now follows the wikiquote text (the cut is before the disputed words); source line updated.
- Confirmed: Zhang Heng's catalogue of about 2,500 stars; RAS founded 12 January 1820 by fourteen men at the
  Freemasons' Tavern incl. John Herschel, Babbage and Francis Baily (who had proposed the society in 1819) - Baily no
  longer single-source; Pierre Auger Observatory 1,600 detectors over 3,000 km2, built 2004-2008; Uhuru launched from
  Kenya in 1970; Eisinga's planetarium 1774-1781 ("wool comber" -> "wool carder", as the page says).
- Changed: Parker Solar Probe "within about six million kilometres" (pages differ: 6.1 vs 6.9 million km) -> "passed
  closer to it than any craft before"; Auger "the most energetic cosmic rays come from beyond our galaxy" not found ->
  removed; Principia "published on 5 July 1687" -> Wikipedia gives the imprimatur 5 July 1686 and publication 1687 ->
  "published in London in 1687 with the imprimatur ... signed in 1686 by its president Samuel Pepys".
- Other quotations (Pliny, Psalm 19, Newton's General Scholium, Carrington, Spitzer, Pauli, Herschel) as the author's
  notes source them; not re-fetched.

## 5-7. Text rules, engine sense, art

ASCII, word windows, Strategy without digits (verify_rz). XML: capstone tag order as CU's BELL; Earth buildings gate
on live buildings (Astrology School / Observatory, University, Physics Lab, Brass Wares); space buildings need a
Cislunar or Deep Space Telescope (live). Art briefs one line each; the ten ordinary buildings differ in silhouette.

## Open

- Coordinator: the duplicate column-75 recon units of RL and RZ (above); one reading of the capstone investment.
