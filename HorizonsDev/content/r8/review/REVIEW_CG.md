ACCEPTED (after fixes, 2026-11-15) - 4 fixes applied by the reviewer through `_work\gen_cg.py` (capstone pay, two population gates, the Pope quotation's text)

# Review of batch CG (the Grove: 7 technologies, 9 ordinary buildings incl. 2 space, 4 World Wonders, 2 National Wonders)

Reviewer: r8-rev-threads-4, 2026-11-15 (lean rules of `DECISIONS_R8.md`, including the re-home acceptance rule of
09:10). Read: `notes_CG.md`, the generator's table, the generated XML, `rehome_CG.tsv`. Generator re-run against the
final plan. Tools at the end: `verify_cg.py` 0 problems; `validate_r8.py` 0 errors, 1 warning (the Greenhouse row is
refused - see 6); `names_r8.py --batch CG` 0 clashes. Scratch: `content\r8\review\_work\r8-rev-threads-4\peers_CG.txt`.

## Findings

1. FIX (applied) - Landscape Gardens quotation checked at the text, as the coordinator asked: the Wikisource
   transcription of the first edition (An Epistle to the Right Honourable Richard, Earl of Burlington, December 1731)
   reads "Consult the Genius of the Place in all, / That tells the Waters or to rise, or fall," - commas, and the
   sentence runs on. The batch quoted the later "Moral Essays" punctuation from Wikipedia with a full stop. Now
   "Consult the Genius of the Place in all, That tells the Waters or to rise, or fall..." - Alexander Pope; the
   `quote_source` names the first edition and the Wikisource check.
2. FIX (applied) - capstone `BUILDING_HZ_CAPSTONE_GROVE` (Royal Horticultural Society) paid up to +4 per city
   (Orangery +1 research +1 culture, Chahar Bagh +1 culture, Allotment Gardens +1 gold); the National Wonder ceiling is
   +3. Orangery now +1 culture only; summary changed (strategy says "more rewarding").
3. FIX (applied, round-7 finding 9) - Central Park (+3 health) and the Vavilov Institute (+1 health in every city)
   carried a continuous `iPrereqPopulation` (12 / 10); now the one-time `ConstructCondition` Greater
   ATTRIBUTE_POPULATION 11 / 9. Gardens of Pasargadae, Stowe and Tharandt keep theirs (culture / research only).
4. NOTE - the Garden's first station needs this capstone: confirmed it has `bNeverCapture`, no ObsoleteTech, no
   replacement, the tradition block directly before `<MapCategoryTypes>`; its counted buildings Orangery, Chahar Bagh
   and Allotment Gardens have no ObsoleteTech and no replacement (the Orangery's Glassware and the Chahar Bagh's fresh
   water are continuous requirements of those buildings, but they only matter while the capstone is being built).
   Public Parks is the 5th of 7 technologies. The Tharandt Forest Academy (second National Wonder) also has
   `bNeverCapture` and never obsoletes. The Royal Horticultural Society (1804, royal charter 1861) is a royal society of
   long standing (DECISIONS item 2); its pedia's facts (Hatchard's 7 March 1804, Wedgwood, Banks, Aiton, Chiswick 1821,
   Paxton 1823, Douglas, shows from 1833, Prince Albert 1861) agree with the references.
5. NOTE - play: ordinary buildings inside their columns' envelopes (peers file). Vavilov's global +1 health copies the
   live Classical wonders that have it; Gardens of Pasargadae and Central Park give +1 happiness per Chahar Bagh / City
   Park player-wide, bounded. Space: Ecopoiesis Test Beds (+10 research, +5 percent food, Mars) and Pioneer Strain
   Library (+12 research, any space city) are modest. One whitelist effect in seven (Public Parks iHealth 1) plus the
   Paradise Gardens goody hut.
6. NOTE - re-homes under the acceptance rule: `BUILDING_GREENHOUSE` is vetoed and stays where it is; no CG text says it
   moves (the Glasshouses pedia names only the Korean greenhouse of the Sanga Yorok). City Park c68 -> c70 (d +2),
   Svalbard Global Seed Vault c87 -> c85 (replaces round 7's row), Martian Ecopoiesis Bureau -7, Martian Ecopoiesis
   Reactor -6, round 3's Ecopoiesis Core c132 -> c118 (d -14: inside the rule; it still needs its Wilderness Cylinder,
   c124, so nothing arrives early in practice).
7. NOTE - quotations genuine and correctly attributed: Bacon "Of Gardens", Pliny XIX.23 (Bostock and Riley), Evelyn's
   Sylva, Olmsted 1852 ("The People's Garden"), Jefferson's summary of public services, McKay, Toon and Kasting 1991.
   Story overlap: the Gene Banks pedia names the Frozen Zoo but not story ZG E06's cloned stallion; it does not derive
   Gene Banks from its arrow source Ethology.
