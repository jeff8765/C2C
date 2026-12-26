# Fact check TL (the Loom) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction, as ready-to-use wording | source |
|---|---|---|---|---|
| TXT_KEY_TECH_HZ_JACQUARD_LOOM_PEDIA | "The workshops that built such machines grew into the machine-tool makers of the age, and the cards outlived the trade" | UNVERIFIABLE | "The cards outlived the trade: Charles Babbage planned ..." (sentence on machine-tool makers removed; no source found for it, and the author's notes cite none) | notes_TL.md (no source); https://history.computer.org/pioneers/jacquard.html (silent on it) |
| TXT_KEY_TECH_HZ_SYNTHETIC_DYES_PEDIA | Prontosil "was a red dye found to cure bacterial infections at Bayer in 1932" | IMPRECISE | "... found to cure bacterial infections in the Bayer laboratories of IG Farben in 1932." (Bayer had merged into IG Farben in 1925; Domagk worked at its Elberfeld laboratories) | https://en.wikipedia.org/wiki/Prontosil, https://en.wikipedia.org/wiki/Gerhard_Domagk |
| TXT_KEY_BUILDING_HZ_DYEHOUSE_PEDIA | "towns from Roman Pompeii to medieval Florence kept their dyers by the river at the edge of the streets" | WRONG (Pompeii) | "so towns kept their dyers by running water at the edge of the streets, as medieval Florence did on the Corso dei Tintori near the Arno." (Pompeii's dye shops, officinae infectoriae, stood inside the town on its streets, not by a river) | https://firenzemadeintuscany.com/en/article/curiosities-stories-and-anecdotes-from-the-streets-of-florence, https://brunelleschi.imss.fi.it/itineraries/itinerary/FlorenceAndItsPlainTheWeavingArt.html |
| TXT_KEY_TECH_HZ_JACQUARD_LOOM_QUOTE | Lovelace, Note A, "weaves algebraical patterns ... flowers and leaves" | DUPLICATE (cross-batch) | The quotation is correct, but batch TN uses the same sentence for Mechanical Computation. Kept here (it names the Jacquard loom); TN's copy replaced by Lovelace's Note G (see factcheck_TN.md). | https://www.fourmilab.ch/babbage/sketch.html |

Quotations confirmed (no finding): Proverbs 31:19 KJV; Shakespeare Sonnet 111 lines 5-7; John Ball / Walsingham couplet; Lovelace Note A
(wording checked); Perkin patent title wording (Science Museum Group page:
"a new colouring matter for dyeing with a lilac or purple colour stuffs of silk, cotton, wool, or other materials", patent of 26 Aug 1856); Carothers US 2,130,948 sentence
(Google Patents: "far better elastic recovery than natural silk, particularly under conditions ...", filed 9 Apr 1937, granted 20 Sep 1938 - the cut at "silk" keeps the sense);
Weiser 1991 opening lines.

Author's doubts resolved: Bruges manual on wheel yarn (soft wording, acceptable as written); Prontosil / Salvarsan (dates right, Prontosil wording corrected above);
Chardonnet 1889, Hollerith 1890, Whinfield and Dickson 1941 (right). The Fulling Mill placement is a design matter, not a fact.

checked: 7 quotations, 5 wonders (4 WW + 1 NW), 0 events, 16 other texts; findings: 4 (1 WRONG, 1 IMPRECISE, 1 UNVERIFIABLE, 1 duplicate quotation)

## Applied

* Applied in `_work\gen_tl.py` (texts only): Jacquard Loom pedia (machine-tool sentence removed), Synthetic Dyes pedia (Prontosil / IG Farben), Dyehouse pedia (Pompeii removed, Florence's Corso dei Tintori).
* Not applied here: the duplicate Lovelace quotation is resolved in TN's generator, not TL's.
* Tool runs after the change:
  * `gen_tl.py`: `written: techs, building XML, game text, art (26 rows), rehome, gp names, hints`
  * `verify_tl.py`: `verify_tl: 0 errors`
  * `hz_validate.py <abs staging\TL>`: `ERRORS: 0   WARNINGS: 0` (same as before)
