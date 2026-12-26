# Review of the Atlas planet table (`HzVoyagesScreen.py` PLANETS) - r15-rev-xml, 2026-12-06 (decision 16 a)

**Result: all 36 entries stand (30 confirmed, 6 candidates); nothing changed in `staging\LO`.** Checks:
`gen_lo.py --check` -> 71 keys, would change nothing, faults 0; under python24 (`run_py24.ps1`, batch root as -Dir)
`test_lo.py` RESULT 76 checks, 0 failed; `test_lo_review.py` RESULT 24 checks, 0 failed.

**Coordinator's ruling, later the same day:** TRAPPIST-1 i is DROPPED (tentative, statistically disfavoured, so it is below the
bar for a candidate). `PLANETS` now has 35 entries (30 confirmed, 5 candidates), TRAPPIST-1 has 7 + 0, and `gen_lo.py`
`planet_faults` expects (7, 0). No text key named it; `notes_LO.md` was updated. LK (seven planets) and the LS stories
(seven worlds) still agree. Re-run: `gen_lo.py --check` faults 0; python24 76/76 and 24/24, 0 failed.

## Sources (fetched by me, raw wikitext of English Wikipedia, revisions 2026-08 to 2026-12-05; scratch copies)

Planet tables (OrbitboxPlanet rows; "hypothetical" = candidate) and the TRAPPIST-1 / Barnard's Star data tables.

| star | page says | PLANETS | verdict |
|---|---|---|---|
| Alpha Centauri | A / B: no confirmed planet; Ab "hypothetical", 90-150 Earth masses, "not yet known with certainty to be planetary"; Bb disproven 2015 | Ab GIANT candidate; nothing confirmed for A / B | right |
| Proxima Centauri | d >= 0.26, b >= 1.055 confirmed; c hypothetical, "the disputed Proxima Centauri c" | d SUB, b EARTH confirmed; c DISPUTED candidate | right |
| Barnard's Star | four planets, minimum masses 0.26 / 0.30 / 0.34 / 0.19 (d, b, c, e by period), "confirmed all four" March 2025; the 2018 b refuted | four SMALL confirmed, order d b c e | right |
| Epsilon Eridani | b (AEgir) confirmed, Jupiter mass | b (AEgir) GIANT | right |
| Ross 128 | b >= 1.40 confirmed | b EARTH (band 0.8-1.4) | right |
| Tau Ceti | g, h, f (and e) all "hypothetical"; "no unambiguous evidence of planets" | empty; the card says candidates were proposed, none beyond doubt (truth table: name none) | right |
| Teegarden's Star | b 1.16, c 1.05, d 0.82, all confirmed | three EARTH | right |
| Lalande 21185 | b >= 2.69, c >= 13.6 confirmed; d >= 3.89 hypothetical | b SUPER, c HEAVY; d SUPER candidate | right |
| Gliese 1061 | b 1.11, c 1.81, d 1.67, all confirmed | b EARTH, c SUPER, d SUPER | right |
| Luyten's Star | c >= 1.18, b >= 2.89 confirmed; d >= 10.8, e >= 9.3 hypothetical | c EARTH, b SUPER; d, e HEAVY candidates | right |
| Wolf 1061 | b >= 1.91, c >= 3.41, d >= 7.7, all three rows confirmed (2015 announcement, 2017 re-analysis) | three SUPER confirmed | right; LK says "three planets reported (2015)", which this does not contradict |
| Gliese 1002 | b >= 1.08, c >= 1.36 confirmed | two EARTH | right |
| TRAPPIST-1 | b 1.37, c 1.31, d 0.39, e 0.69, f 1.04, g 1.32, h 0.33; section "Candidate planet TRAPPIST-1i": "a candidate planet identified in 2025 from transit photometry by the James Webb Space Telescope", radius about 20 percent of Earth's | b c f g EARTH, d e h SUB; i SMALL candidate | right, see below |

**TRAPPIST-1 i.** The page carries it plainly, under its own heading, as a 2025 JWST candidate, so it stays as a
candidate (grey line). The same section adds that the detection is "tentative", that the dip "might instead be the
occultation of TRAPPIST-1b by TRAPPIST-1c" and that a Bayesian information criterion "prefers the exclusion" of the
planet: it is the weakest entry of the table. If the coordinator wants only candidates the page does not doubt, it
is the one to drop (the TRAPPIST-1 count in `gen_lo.py` `planet_faults` would become (7, 0)).

## The same thing everywhere

Checked against LK's corrected star lines (`gen_lk.py` KNOWN_OVERRIDE) and every planet sentence of LS and LP
(GameText): Proxima "two confirmed planets" + candidate near A; Barnard's four "less massive than the Earth",
confirmed 2024-25; Epsilon Eridani one giant; Ross 128 b; Tau Ceti none beyond doubt; Teegarden three; Lalande two +
a candidate between them (about three Earth masses, a heavier one of several years); Gliese 1061 three, the outermost
in the zone; Luyten two + two candidates, the OUTER one at the inner edge; Wolf 1061 three announced December 2015;
Gliese 1002 two in the zone; TRAPPIST-1 seven, none shown to have air. No contradiction between tab, markers and
stories.
