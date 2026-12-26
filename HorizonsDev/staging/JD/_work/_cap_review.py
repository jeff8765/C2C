# one-off: append the "Capstone pass" section to each review_<B>.md (decisions 23 / 25); deleted after use
import io, os
S = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HEAD = ("\n## Capstone pass (r14-th1, 2026-12-06; decisions 23 / 25)\n\n"
        "Counting-copies ratio (`cost_r14.py check`): %s -> %s (wanted 1.00-1.15). Changed through `_work\\gen_%s.py`, "
        "capstone effects only (gate, tech, Type, name, pedia, art ids unchanged; art table byte-identical; the "
        "strategy text names no numbers and stays true). %s\n"
        "Re-run: `names_r14.py --batch` 0 clashes; `validate_r14.py` ERRORS: 0 WARNINGS: 0; `cost_r14.py check` 0 PRICE "
        "/ WEAK; %s.\n")
OWNV = 'own verifier 0 problems'
NOV = ('no own verifier (the generic `JD\\_work\\verify_jd.py %s` passes the capstone form; its other lines are its '
       'own chain-form assumption, not touched by this pass)')
ROWS = {
    'NL': ('0.70', '1.07', "GBEC per copy Electronics Dismantling Works and Remanufacturing Plant 2 -> 3 gold, Materials "
           "Recovery Works and Component Bank 3 -> 4 gold, Material Passport Registry 2 -> 3 research; flat gold 17 -> 25, "
           "research 5 -> 8; gold modifier 10 -> 20 percent; trade routes 1 -> 2; Great Engineer points 3 -> 4.", OWNV),
    'NR': ('0.59', '1.09', "GBEC per copy Coral Breeding Station and Coral Cryobank 3 -> 5 research, Seagrass Seed Station "
           "and Ocean Chemistry Fleet Base 2 -> 3 research, Oyster Spat Hatchery and Alkalinity Works 2 -> 3 gold, "
           "Mangrove Planting Camp 2 -> 3 culture; flat research 17 -> 25; new +15 percent research; health 3 -> 4; new "
           "Great Scientist points 2 (an institute of marine science).", OWNV),
    'NF': ('0.40', '1.07', "GBEC per copy Altitude Chamber, Flight Medicine Clinic, Space Radiation Laboratory 1 -> 3 "
           "research; new Bed Rest Facility +1 research; flat research 3 -> 5.", NOV % 'NF'),
    'NH': ('0.70', '1.07', "GBEC per copy Mycoprotein Works, Gas-Fermentation Plant, Hydrogen Bacteria Farm, Flue Gas "
           "Feed Plant 2 -> 3 gold, Culture Collection 3 -> 5 research; flat gold 15 -> 20, research 25 -> 30; new +10 "
           "percent research; Great Scientist points 3 -> 4. No food (Earth building; none added).", NOV % 'NH'),
    'NK': ('0.86', '1.07', "GBEC per copy Failure Analysis Laboratory 1 -> 2 research; flat research 6 -> 7.", NOV % 'NK'),
    'JT': ('0.44', '1.08', "GBEC per copy Antefix Workshop 1 -> 2 culture, Carpenter's Framing Yard 1 -> 2 gold; new "
           "Spire Wrights' Lodge +1 culture.", NOV % 'JT'),
    'JI': ('0.40', '1.09', "GBEC per copy Precision Instrument Works 1 -> 2 research; new Sundial Maker +1 research; flat "
           "research 1 -> 2.", 'own verifier `verify_r14t.py JI` 0 problems'),
    'JP': ('0.40', '1.06', "GBEC per copy Mountain Road Depot 1 -> 2 gold; new Pass Hospice +1 gold; new +1 trade route "
           "(the office of the pass road).", 'own verifier `verify_r14t.py JP` 0 problems'),
    'JH': ('0.37', '1.10', "GBEC per copy Chart Depot 1 -> 2 research; new Harbour Datum Office and Bar Pilots' Lookout +1 "
           "gold each.", 'own verifier `verify_r14t.py JH` 0 problems'),
    'JY': ('0.38', '1.06', "GBEC per copy Specimen Room 1 -> 3 culture, Composing Room 1 gold -> 2 gold +1 culture, Matrix "
           "Works 1 -> 2 gold; new Stereotype Foundry +1 gold; flat research 1 -> 2, culture 1 -> 2.", OWNV),
    'JQ': ('0.40', '1.06', "GBEC per copy Cossist's Study 1 -> 2 research, Mathematical Seminar 1 -> 3 research; new "
           "Mathematical Society +1 research; new flat +2 research.", OWNV),
    'JO': ('0.41', '1.08', "GBEC per copy Prism Cabinet and Colorimetry Laboratory 1 -> 2 research, Dyers' Colour Academy "
           "1 -> 2 culture; new Colour Standards Office and Artists' Colour Works +1 gold each.", OWNV),
}
for b, (r0, r1, what, ver) in ROWS.items():
    p = os.path.join(S, b, '_work', 'review_%s.md' % b)
    s = io.open(p, encoding='utf-8').read()
    assert '## Capstone pass' not in s, b
    io.open(p, 'a', encoding='utf-8', newline='\n').write(HEAD % (r0, r1, b.lower(), what, ver))
print('appended', len(ROWS))
