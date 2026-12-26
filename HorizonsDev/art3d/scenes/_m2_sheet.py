# -*- coding: utf-8 -*-
"""Contact sheet of modeller M2's ten round-6 landmarks at game zoom (each on the first terrain of its AN row), with
their buttons: python scenes\\_m2_sheet.py  ->  out\\sheet_m2.png"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _m2_common as c2  # noqa: E402

LANDMARKS = [('hz_nw_matterhorn', 'tundra'), ('hz_nw_kailash', 'jagged'), ('hz_nw_torres_del_paine', 'tundra'),
             ('hz_nw_erebus', 'ice'), ('hz_nw_perito_moreno', 'tundra'), ('hz_nw_heaven_lake', 'taiga'),
             ('hz_nw_great_geysir', 'tundra'), ('hz_nw_iguazu_falls', 'lush'), ('hz_nw_dallol', 'salt_flats'),
             ('hz_nw_salar_de_uyuni', 'salt_flats')]

if __name__ == '__main__':
    out = os.path.join(c2.OUT, 'sheet_m2.png')
    print(c2.contact_sheet([n for n, _ in LANDMARKS], out, [t for _, t in LANDMARKS]))
