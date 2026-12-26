# -*- coding: ascii -*-
"""One-off editor (kept for the record): the coordinator ACCEPTED all re-home and bonus rows (2026-11-14).
Sets BAUXITE_ROWS_APPLIED, drops the Refining hedge of the Rubber Goods Works, states the applied case in every text,
and rewrites the REHOME table with tool verdicts on the bonus rows. Re-running changes nothing."""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_tg.py')
s = open(P, encoding='ascii').read()

NEW_REHOME = r'''REHOME = [
    ('BUILDING_CHARCOAL_BURNER', 'building', 'TECH_METAL_CASTING', 'TECH_HZ_CHARCOAL_BURNING',
     'it IS the subject (charcoal kilns); rehome_check.py: column 25 -> 23, nothing stranded. VERDICT: SAFE-EARLIER'),
    ('BUILDING_GLAZE_MAKER', 'building', 'TECH_ORNAMENTATION', 'TECH_HZ_GLAZING',
     'it IS the subject (glaze making); rehome_check.py: column 27 -> 25.5, nothing stranded. VERDICT: SAFE-EARLIER'),
    ('BUILDING_FACTORY_RUBBER', 'building', 'TECH_REFINING', 'TECH_HZ_VULCANIZATION',
     'it makes Vulcanized Rubber from rubber and sulphur, which is vulcanization itself; with the BONUS_VULCANIZED_RUBBER '
     'rows the good counts from Vulcanization too; rehome_check.py: column 65 -> 65. VERDICT: SAFE-SAME'),
    ('BUILDING_SMELTER_ALUMINUM', 'building', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'it IS the subject (aluminium reduction); with the bauxite rows and Mine (Bauxite) the whole chain arrives with '
     'Aluminum Smelting; rehome_check.py: column 72 -> 65, helps Resources - Aluminum Ingots, nothing stranded. '
     'VERDICT: SAFE-EARLIER'),
    ('BUILDING_MINE_BAUXITE', 'building', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'the mine that feeds the aluminium chain, together with the BONUS_BAUXITE_ORE rows; rehome_check.py: '
     'column 72 -> 65, nothing stranded. VERDICT: SAFE-EARLIER'),
    ('BUILDING_NATIONAL_SMELTER_ALUMINUM', 'building', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'an aluminium smelter (National Wonder form); needs bauxite; rehome_check.py: column 72 -> 65, helps Resources - '
     'Aluminum Ingots, nothing stranded. VERDICT: SAFE-EARLIER'),
    ('BUILDING_SMITH_ALUMINUM', 'building', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'works aluminium ingots into wares, together with the BONUS_ALUMINUM_INGOTS rows; rehome_check.py: column 72 -> 65, '
     'nothing stranded. VERDICT: SAFE-EARLIER'),
    # live bonuses whose technology moves with the weave (kinds bonus-reveal / bonus-trade = TechReveal / TechCityTrade
    # of the BonusInfo, applied by a module merge entry; accepted by the coordinator 2026-11-14)
    ('BONUS_BAUXITE_ORE', 'bonus-reveal', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'bauxite matters because of the Hall-Heroult and Bayer processes: the Alumina Refinery, Smelter (Aluminum), Mine '
     '(Bauxite) and National Smelter - Aluminum use it from Aluminum Smelting; rehome_check.py: nothing stranded. '
     'VERDICT: SAFE-EARLIER'),
    ('BONUS_BAUXITE_ORE', 'bonus-trade', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'as the reveal row (TechReveal and TechCityTrade are the same technology for this bonus). VERDICT: SAFE-EARLIER'),
    ('BONUS_ALUMINUM_INGOTS', 'bonus-reveal', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'the product of the Smelter (Aluminum), which now arrives with Aluminum Smelting; rehome_check.py: nothing stranded. '
     'VERDICT: SAFE-EARLIER'),
    ('BONUS_ALUMINUM_INGOTS', 'bonus-trade', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'as the reveal row. VERDICT: SAFE-EARLIER'),
    ('BONUS_ALUMINUM_WARES', 'bonus-reveal', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'the product of Smith (Aluminum), which now arrives with Aluminum Smelting; rehome_check.py: nothing stranded. '
     'VERDICT: SAFE-EARLIER'),
    ('BONUS_ALUMINUM_WARES', 'bonus-trade', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'as the reveal row. VERDICT: SAFE-EARLIER'),
    ('BONUS_VULCANIZED_RUBBER', 'bonus-reveal', 'TECH_REFINING', 'TECH_HZ_VULCANIZATION',
     'vulcanized rubber IS the product of vulcanization; the re-homed Factory (Rubber) makes it; same cost column 65; '
     'rehome_check.py: nothing stranded. VERDICT: SAFE-SAME'),
    ('BONUS_VULCANIZED_RUBBER', 'bonus-trade', 'TECH_REFINING', 'TECH_HZ_VULCANIZATION',
     'as the reveal row. VERDICT: SAFE-SAME'),
    ('BONUS_CLAYTRONIC_ATOMS', 'bonus-reveal', 'TECH_ANIMAMATERIALS', 'TECH_HZ_PROGRAMMABLE_MATTER',
     'catoms are claytronic atoms: the Catom Foundry (Programmable Matter) makes them; live producers Animamaterial '
     'Factory (116) and Picotech Complex (134), consumers Claytronic Fire Suppression (116) and Self-Aware City (115); '
     'rehome_check.py: nothing stranded. VERDICT: SAFE-EARLIER'),
    ('BONUS_CLAYTRONIC_ATOMS', 'bonus-trade', 'TECH_ANIMAMATERIALS', 'TECH_HZ_PROGRAMMABLE_MATTER',
     'as the reveal row. VERDICT: SAFE-EARLIER'),
]
'''
i = s.index('REHOME = [')
j = s.index('# ==================================================================== GREAT PEOPLE')
s = s[:i] + NEW_REHOME + '\n' + s[j:]

R = [
    ("BAUXITE_ROWS_APPLIED = False\n", "BAUXITE_ROWS_APPLIED = True\n"),
    ("tech='TECH_HZ_VULCANIZATION', and_techs=['TECH_REFINING'],", "tech='TECH_HZ_VULCANIZATION',"),
    ('''"Brings the Smelter (Aluminum), the Alumina Refinery and the Electrolytic Refinery; the first two need bauxite, "
    "while the Electrolytic Refinery needs only copper and earns gold at once. It "''',
     '''"Brings the whole aluminium chain at once: bauxite is revealed and its mines, the Alumina Refinery, the Smelter "
    "(Aluminum) and the aluminium smiths can be built, and the Electrolytic Refinery earns gold from copper. It "'''),
    ('''"Rubber manufactures sell well and keep machines running: production and gold for a city with vulcanized rubber, "
    "which can be traded from Refining.")''',
     '''"Rubber manufactures sell well and keep machines running: production and gold for a city with vulcanized rubber, "
    "which the Factory (Rubber) makes from this technology on.")'''),
    ('''"Turns bauxite into the feedstock of aluminium: production and gold, but red mud fouls the water. Without "
    "bauxite in the city's trade network it stands idle.")''',
     '''"Turns bauxite into the feedstock of aluminium: production and gold, but red mud fouls the water. It needs "
    "bauxite, which Aluminum Smelting reveals.")'''),
    ('''"A great source of production and some gold and research for a powered city, and it supplies your empire with "
    "claytronic atoms.")''',
     '''"A great source of production and some gold and research for a powered city, and it supplies your empire with "
    "claytronic atoms from Programmable Matter on.")'''),
    ('''    "The aluminium buildings need bauxite, but the Electrolytic Refinery of Aluminum Smelting needs only copper ingots and earns "
    "more gold for every city that also has silver or gold ingots.",''',
     '''    "Aluminum Smelting reveals bauxite and brings the whole aluminium chain at once; its Electrolytic Refinery needs "
    "only copper ingots and earns more gold in a city that also has silver or gold ingots.",'''),
]
for old, new in R:
    if old in s:
        s = s.replace(old, new, 1)
        print('applied:', old[:60].replace('\n', ' '))
    elif new not in s:
        raise SystemExit('NOT FOUND: ' + old[:80])
open(P, 'w', encoding='ascii', newline='\n').write(s)
