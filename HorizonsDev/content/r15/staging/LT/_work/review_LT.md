# Review of batch LT (texts of the nine technologies) - r15-rev-xml, 2026-12-06

## 1. Rebuild and checks

| check | before | after |
|---|---|---|
| `gen_lt.py` | 0 files written (reproduces); "to fill: effects" x9 = empty on purpose (notes) | `techs_LT.tsv`, GameText, `art_LT.tsv` rewritten |
| `validate_r15.py staging\LT` | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 0 |
| `names_r15.py --batch LT` | 0 clashes | 0 clashes |

## 2. Against the plan

`TECHS` keys = the nine plan Types (generator check); names = the plan's; no TechInfo (the weave writes it). Every
strategy's "X needs it" = the plan's `required_by` (Embryo Colonization, Interstellar Laser Links, Interstellar
Deceleration, Generation Ships, Planet Scanning, Jovian Terraforming, Stellar Husbandry x2, Artificial Stars); every
"Opens ..." = the plan's `unlocks`.

## 3. Facts and quotations (fetched by me: Wikipedia API, Wikiquote raw, rfc-editor, nasa.gov, Gutenberg 785,
Europe PMC, LacusCurtius, arXiv abstracts; scratch copies)

| quote | result |
|---|---|
| Turing 1950 | wording found (Wikiquote) |
| RFC 4838 section 2 | wording found (rfc-editor text) |
| Stone, NASA release 12 Sept 2013 | wording found (nasa.gov); Stone died 2024 |
| Lucretius tr. Leonard | both halves found; SEVEN lines are left out at the ellipsis, not three -> `quote_src` corrected |
| Sagan and others 1993 abstract | wording found - but decision 10: **replaced** by Lovelock (below) |
| Sagan, Pale Blue Dot | "Look again at that dot" is NOT the book's wording; Wikiquote lists under the book (1994) "Consider again that dot. That's here. That's home. That's us." ("Look again" is the spoken version) -> **corrected** |
| Suetonius tr. Rolfe | both sayings found (LacusCurtius) |
| Copernicus I.10 (Rosen) | both sentences found (Wikiquote) |
| arXiv 1804.02001 abstract | wording found |

New quote, Atmospheric Biosignatures: "Life has to be a planetary phenomenon. You could no more have a partially
occupied planet than you could half a cat or half a dog." - James Lovelock (1919-2022), The Man Who Named the World,
1990 (Wikiquote "James Lovelock", raw page). Not used anywhere in the live texts (grep of `Assets\XML`). It states the
idea the technology is about - life shows in a whole planet's air. A Galileo Moon quote was considered and refused:
batch KT already uses it.

Pedia facts checked against the pages: Remote Agent (Ames + JPL, first AI to control a spacecraft without human
supervision, three simulated failures), Perseverance TRN Feb 2021; RFC 4838 Apr 2007 / 5050 Nov 2007, UK-DMC 2008,
DINET Oct 2008; Voyager 1 25 Aug 2012 at 121 AU, "80-fold increase in electron density" from oscillations of 9 Apr 2013
"triggered by a solar outburst that had occurred in March 2012", Voyager 2 5 Nov 2018, IBEX ribbon; Daedalus 1973-78,
beryllium 7 mm / 50 t "for its lightness and high latent heat of vaporisation", dust bugs, wardens; Lovelock NASA 1961,
Mars near equilibrium; HD 189733 b map 2007 (Spitzer); EPOXI seven wavebands, one-day runs (arXiv 0905.3742);
Kennedy 2006 "6 light years ... about 635 years ... 1.4% per annum"; New Horizons 2020 April 23, 47.1 au, 32.4" /
15.7" (arXiv 2506.21666); Ames 1997 100 mbar = 10 percent; Proxima flare x68 March 2016.

Changes:
- Local Interstellar Medium: "an outburst from the Sun set the plasma oscillating" in April 2013 implied the outburst
  was in April 2013; it was March 2012 -> "the shock of an outburst from the Sun a year before".
- Wait Calculation: "published the wait calculation" (the idea is older: Forward and others) -> "published a precise
  form of the wait calculation" (Wikipedia: "a more precise concept of the wait calculation").

No living person named (Kennedy, Cowan, Kawahara, Fujii, the RFC and arXiv authors are not).

## 4. Text rules

ASCII, no percent sign, no colon in a name, strategies without digits (generator check + validator). Pedias 139-156
words (PRIMER 5: 120-200).

## 5. Engine sense

No TechInfo here: costs, cells, prerequisites and edges are the weave's (Stage B3). Advisors: SCIENCE x7, ECONOMY
(Wait Calculation), GROWTH (Red Dwarf Habitability) - a reading, accepted. Flavours 2-3 each, none military.

## 6. Art

9 icon briefs, each shape + colour, no text. **Changed id: `hz_tech_atmospheric_biosignatures`** - "a small pale
planet ... a green leaf glowing in one line" read as life found on another world; now the small blue and white EARTH
seen through the spectrum band (what Galileo and the earthshine studies actually measured).

## Open

- `effects` empty for all nine (the plan gives the techs no effect): the generator's "to fill" lines stay.
