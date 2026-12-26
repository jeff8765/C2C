# -*- coding: ascii -*-
"""One-off: updates notes_TG.md after part 2 of r7-tg's review (2026-11-14)."""
import os
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'notes_TG.md')
s = open(P, encoding='utf-8').read()
s = s.replace("* Charcoal / copper smelting by about 5000 BC (Belovode, Serbia; Iran): Radivojevic et al. 2010, J. Archaeol. Sci. (from memory, widely cited - UNVERIFIED in this session).",
              "* Charcoal / copper smelting by about 5000 BC: CONFIRMED by reviewer r7-tg - Wikipedia \"Smelting\": earliest evidence between 5500 and 5000 BC at Plocnik and Belovode, Serbia.")
s = s.replace("* The copper-smelting date in the Charcoal Burning text (about 5000 BC) rests on literature I know, not on a page read\n  in this session.\n", "")
s = s.replace("* NOT proposed: BONUS_CLAYTRONIC_ATOMS - its only producer (Animamaterial Factory) comes with Animamaterials, so an\n  earlier trade technology changes nothing.",
              "* BONUS_CLAYTRONIC_ATOMS (Animamaterials -> Programmable Matter), added after r7-tg's review: the Catom Foundry now\n"
              "  MAKES one Claytronic Atoms (ExtraFreeBonuses) instead of +10 percent with them. If the rows are refused, its atoms\n"
              "  count from Animamaterials; its own yield never depended on them.")
s += ('\n## Review by r7-tg, part 2 (2026-11-14) - applied with `_work\\fix_review2.py`\n\n'
      '* **Bauxite switch** `BAUXITE_ROWS_APPLIED` at the top of `gen_tg.py` stands at **False** (rows not yet accepted): '
      'the Alumina Refinery carries TECH_INDUSTRIALISM as an AND technology, iCost 950 (cost column 72), so its wait is '
      'stated, not hidden in a resource, and nothing of the batch is dead if the bauxite rows are refused. If the '
      'coordinator applies the BONUS_BAUXITE_ORE rows, set it True and re-run: AND tech gone, iCost 710.\n'
      '* Catom Foundry makes Claytronic Atoms; two BONUS_CLAYTRONIC_ATOMS rows added to `rehome_TG.tsv`.\n'
      '* Glazing pedia: true glass "first made in Mesopotamia or Syria" (Wikipedia, History of glass: coastal north '
      'Syria, Mesopotamia or Egypt, mid-third millennium BC).\n'
      '* The reviewer re-read the 23 texts against the raw pages and found them in agreement (list in its message to '
      'team-lead).\n')
open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('ok')
