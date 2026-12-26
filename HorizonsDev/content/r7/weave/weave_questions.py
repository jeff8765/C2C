# -*- coding: utf-8 -*-
"""Text of section (iv) of the weave report: the questions the architect put to the coordinator and the
coordinator's decisions of 2026-11-14.  weave_report.py fills the {placeholders} with the current numbers.
(The harness refuses a direct write of a questions .md file, so the text lives here.)"""

QUESTIONS_TEXT = r"""The coordinator approved the weave on 2026-11-14 and answered all eight questions. `TECH_PLAN_R7.tsv` as it
stands is FINAL.

**1. Disabled techs and the inserted columns - DECIDED: they do NOT shift.**
The 120 disabled entries stay byte-identical; the core patch edits no disabled entry. The disabled techs of the
Stellar era and later are hidden, a hidden tech takes no cell, so `check` tests cells among visible techs only.
Result: {hidden_shared} hidden techs share a cell with a visible one (1 in the live tree), and the largest iGridX
in the file stays {max_any} (the enabled tree ends at {last_a}). Shifting them would have taken it to 172, beyond
the 160 columns this install has ever drawn.

**2. Implied AND icons on the new techs - DECIDED: pruned.**
In the live tree an icon always means an extra requirement (2 implied icons among about 1,100). `build` leaves out
every AND prerequisite of a new tech that another prerequisite of the same tech already implies: {n_pruned} icons
pruned, {and_new} real ones stay (list: `weave\pruned_ands.tsv`; `weave_src.py` keeps the full historical lists,
switch `PRUNE_IMPLIED_ANDS`). `check` now treats an implied icon on a new tech as a violation. The pruned
requirement still holds in every new game, through the tech that implies it. One side effect to know: in an OLD
save an implied link that runs through an OLD tech is not enforced when that old tech is already owned, so the
number of new techs open at once in such a save is {open_now} of {n_plan} (it was 99 before the pruning); the
coordinator accepted the back-fill (answer 7).

**3. Four existing arrows grow to 4 columns - ACCEPTED** (Mechanized Warfare -> Advanced Aviation, Counterculture
-> Extreme Sports, Molecular Biology -> Genetics, Biomathematics -> Personalized Health; straight lines through
empty cells).

**4. The twelve subdivisions with the thinnest history - KEPT, all of them** (and Advertising -> Telegraph: the
penny press lived on advertising and its hunger for news paid for the wire).
Trade -> **Caravan Trade** -> Piracy; Steam Power -> **Jacquard Loom** -> Machine Tools AND Gas Lighting; Marine
Biology -> **Oceanography** -> Wildlife Conservation; Physics -> **Atmospheric Engine** -> Hot Air Balloon;
Hydroelectricity -> **Alternating Current** -> Gyrocompass; Modern Health Care -> **Organ Transplantation** ->
Molecular Biology; Masonry -> **Lime Mortar** -> Sculpture; Monotheism -> **Scribal Schools** -> Monarchy; Alchemy
-> **Distillation** -> Invention; Stained Glass -> **Monasticism** -> **Woodblock Printing** -> Education; Online
Community -> **Open Knowledge** -> Digitization; Nano-Disassembly -> **Self-Replicating Machines** -> Nanotroids.

**5. Three techs stand on the other side of their drafted dependent - KEPT.**
Monsoon Sailing comes AFTER Spice Trade (Spice Trade -> Monsoon Sailing -> Drug Trade): Calendar and Spice Trade
are neighbours, and a column between them lies under Calendar's fan. Streaming Media comes AFTER Media Psychology
(Media Psychology -> Streaming Media -> Direct Merchandising): no clean cell lies within three columns right of
Cloud Computing. Plate Tectonics comes AFTER Modern Seismology (Modern Seismology -> Plate Tectonics ->
Volcanology) - still the subdivision the draft asks for, one arrow later.

**6. {n_lost} drafted prerequisites are gone altogether - ACCEPTED** (the new tech does not need them even
indirectly): {lost_list}. In every case the drafted parent sits in the SAME column as the only clean cell or to
the RIGHT of it, so it cannot even be an icon. (Ancient Medicine still needs both Surgery and Veterinary Medicine,
Romanticism both Opera and Free Artistry, Compulsory Education both Pedagogy and Psychology.)

**7. Back-fill in a running game - ACCEPTED.** {open_now} of the {n_plan} new techs have only old techs in their
own lists ({open_per_era}), so a late save sees every such tech of the eras it has finished open at once. A
one-time opt-in event ("The Old Books", written by another agent) hands an old save its missing old techs.

**8. {n_ins} inserted columns - KEPT** ({ins_per_era}; none in Prehistoric, Transhuman, Stellar), each with 3 to 5
techs, {n_in_ins} techs in all.

**For information**
* The renames of `TECH_RENAMES_R7.tsv` ({n_renamed}) are applied by `build`; `weave_src.py` and the deviation notes
  use the draft's names where they quote the draft.
* No gateway's prerequisite list is touched; {n_gw} new techs are direct children of a gateway.
* After the weave {full_after} columns are full (10 techs), {full_before} before; Modern Sanitation and Exocortex
  Networks go from 3 to 4 icons, nothing exceeds 4 that did not before (Atomic Lifestyle has 5 in the live tree).
* The 7 arrows through cells that the live tree has (all Stellar, left by the endgame redesign) are still there;
  the weave neither adds nor removes one.
"""
