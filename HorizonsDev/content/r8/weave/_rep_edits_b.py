# -*- coding: utf-8 -*-
"""_rep_edits_b.py - second block of the repair (2026-11-15, after the coordinator's bound: repair only rows whose
source came LATER than the tech; keep the others as LOOSE). Merged into EDITS by _rep_edits.py."""
R = ' [repair 2026-11-15]'
EDITS_B = {
    'TECH_HZ_PETROCHEMICALS': dict(
        slot='70+2', row=13, or_='Oil Drilling', and_=['Refining', 'Organic Chemistry'], to=[('Plastics', 'c')],
        era='INDUSTRIAL',
        dev='ERA moved from Atomic to Industrial: Burton\'s thermal cracking (1913) stands with the last Industrial '
            'technologies (Radio, Cubism, Motorsports), and no Atomic cell can take an arrow from a true predecessor '
            '(the old source, Composites, came later); arrow from Oil Drilling (crude oil is the feedstock of every '
            'petrochemical); Refining becomes an AND; required by Plastics (draft: polyethylene, nylon and synthetic '
            'rubber were made from oil)' + R),
    'TECH_HZ_OIL_DRILLING': dict(
        to=[],
        dev='arrow from Motorsports (the motor car) - LOOSE: kept, no true predecessor reaches a free cell (Industrial '
            'column 80 is full); Steam Power becomes an AND: no free cell lies within reach of it; not required by '
            'Refining: it stands in column 74, left of or beside the free cells; Plastics now needs it through '
            'Petrochemicals (oil as feedstock)' + R),
    'TECH_HZ_SUBURBIA': dict(
        slot='70+1', row=3, or_='Mass Transit', and_=['Motorized Transportation'],
        to=[('Franchises', 'c'), ('New Urbanism', 'c')], era='INDUSTRIAL',
        dev='ERA moved from Atomic to Industrial: Riverside, Illinois (1869) and the streetcar suburbs came long before '
            'the Atomic era, and no Atomic cell can take an arrow from a true predecessor (the old source, Urban '
            'Culture, came later); arrow from Mass Transit (draft: the streetcar and the commuter railway made the '
            'suburb); required by Franchises and New Urbanism (draft)' + R),
    'TECH_HZ_THEME_PARKS': dict(
        slot='83', row=1, or_='Astronautics', and_=['Animation'],
        dev='arrow from Astronautics (Disneyland opened in 1955 with Tomorrowland\'s Rocket to the Moon, and Disney\'s '
            'television film Man in Space (1955) was made with Wernher von Braun); Animation becomes an AND: no free '
            'cell lies within reach of it; not required by Tourism: it stands in column 94, left of or beside the free '
            'cells; required by Online Community, which builds on Tourism: Tourism stands in column 94, left of or '
            'beside the free cells' + R),
    'TECH_HZ_ELECTRONIC_GAMES': dict(
        or_='Guided Weapons', and_=['Television'],
        dev='arrow from Guided Weapons (Tennis for Two, 1958, ran on an analog computer of the kind built to compute '
            'the flight of missiles and shells); Television becomes an AND: no free cell lies within reach of it; not '
            'required by Personal Computers: it stands in column 96, left of or beside the free cells; required by '
            'Virtual Reality instead (games paid for the headsets)' + R),
}
