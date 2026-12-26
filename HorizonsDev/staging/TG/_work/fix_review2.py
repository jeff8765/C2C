# -*- coding: ascii -*-
"""One-off editor (kept for the record): applies part 2 of r7-tg's review (2026-11-14) to gen_tg.py.
Re-running changes nothing."""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_tg.py')
s = open(P, encoding='ascii').read()
R = [
    # 1. the bauxite switch
    ("EARTH = ['MAPCATEGORY_EARTH']\n",
     "EARTH = ['MAPCATEGORY_EARTH']\n"
     "# SWITCH: True only if the coordinator APPLIES the BONUS_BAUXITE_ORE rows of rehome_TG.tsv (bauxite revealed and\n"
     "# traded with Aluminum Smelting). While it is False the Alumina Refinery states its real wait openly: it carries\n"
     "# TECH_INDUSTRIALISM as an AND technology (cost column 72), so nothing of the batch is dead if the rows are refused.\n"
     "BAUXITE_ROWS_APPLIED = False\n"),
    ("B(key='HZ_ALUMINA_REFINERY', name='Alumina Refinery', tech='TECH_HZ_ALUMINUM_SMELTING', adv='ADVISOR_ECONOMY',\n",
     "B(key='HZ_ALUMINA_REFINERY', name='Alumina Refinery', tech='TECH_HZ_ALUMINUM_SMELTING', adv='ADVISOR_ECONOMY',\n"
     "  and_techs=[] if BAUXITE_ROWS_APPLIED else ['TECH_INDUSTRIALISM'],\n"),
    # 2. the Catom Foundry makes claytronic atoms
    ("       ('BonusYieldModifiers', bonus_ymod([('BONUS_CLAYTRONIC_ATOMS', (0, 10))]))],\n"
     "  gp=None, props=[('AIR_POLLUTION', 3)], flam=0, flav=[('PRODUCTION', 7), ('SCIENCE', 3)])",
     "       ('ExtraFreeBonuses', free_bonus([('BONUS_CLAYTRONIC_ATOMS', 1)]))],\n"
     "  gp=None, props=[('AIR_POLLUTION', 3)], flam=0, flav=[('PRODUCTION', 7), ('SCIENCE', 3)])"),
    ('"A great source of production and some gold and research for a powered city, and more production where the city has "\n'
     '    "claytronic atoms.")',
     '"A great source of production and some gold and research for a powered city, and it supplies your empire with "\n'
     '    "claytronic atoms.")'),
    ('"Brings the Catom Foundry, a great source of production for powered cities that grows with claytronic atoms. It "',
     '"Brings the Catom Foundry, a great source of production for powered cities that also makes claytronic atoms. It "'),
    ("# Not proposed: BONUS_CLAYTRONIC_ATOMS (TechCityTrade TECH_ANIMAMATERIALS) - its only producer, the Animamaterial\n"
     "# Factory, arrives with Animamaterials, so an earlier trade technology would change nothing; the Catom Foundry's main\n"
     "# yield does not depend on it.",
     "# BONUS_CLAYTRONIC_ATOMS rows are in REHOME above: the Catom Foundry makes the atoms (catoms ARE claytronic atoms);\n"
     "# if the rows are refused its atoms simply count from Animamaterials, nothing is dead."),
    ("    ('BONUS_VULCANIZED_RUBBER', 'bonus-trade', 'TECH_REFINING', 'TECH_HZ_VULCANIZATION', 'as the reveal row'),\n]",
     "    ('BONUS_VULCANIZED_RUBBER', 'bonus-trade', 'TECH_REFINING', 'TECH_HZ_VULCANIZATION', 'as the reveal row'),\n"
     "    ('BONUS_CLAYTRONIC_ATOMS', 'bonus-reveal', 'TECH_ANIMAMATERIALS', 'TECH_HZ_PROGRAMMABLE_MATTER',\n"
     "     'catoms are claytronic atoms: the Catom Foundry (Programmable Matter) makes them; live producers Animamaterial '\n"
     "     'Factory (116) and Picotech Complex (134), consumers Claytronic Fire Suppression (116) and Self-Aware City (115), '\n"
     "     'nothing stranded; if refused, the foundry\\'s atoms count from Animamaterials'),\n"
     "    ('BONUS_CLAYTRONIC_ATOMS', 'bonus-trade', 'TECH_ANIMAMATERIALS', 'TECH_HZ_PROGRAMMABLE_MATTER', 'as the reveal row'),\n]"),
    # 3. glass wording
    ('"taught craftsmen to control heat, fluxes and colouring metals, and true glass, first made in Mesopotamia in the "',
     '"taught craftsmen to control heat, fluxes and colouring metals, and true glass, first made in Mesopotamia or Syria in the "'),
]
for old, new in R:
    if old in s:
        s = s.replace(old, new, 1)
        print('applied:', old[:60].replace('\n', ' '))
    elif new not in s:
        raise SystemExit('NOT FOUND: ' + old[:80])
open(P, 'w', encoding='ascii', newline='\n').write(s)
