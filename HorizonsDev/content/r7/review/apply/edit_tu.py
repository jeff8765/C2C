# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST
apply(ST + r'\TU\_work\gen_tu.py', [
    # Open Knowledge technology strategy
    ('  strat="Opens the Hackerspace, where people learn by building, and the Open Encyclopedia; it leads on to "',
     '  strat="Opens the Preprint Server, where new research is free to read the day it is written, and the Open '
     'Encyclopedia; it leads on to "'),
    # Research Seminar: +5 percent research -> +1 percent and +2 flat research
    ("  eff=[('CommerceModifiers', commerce(0, 5))],\n  gp=None, props=[('EDUCATION', 10)], flav=[('SCIENCE', 6)],",
     "  eff=[('CommerceChanges', commerce(0, 2)), ('CommerceModifiers', commerce(0, 1))],\n"
     "  gp=None, props=[('EDUCATION', 10)], flav=[('SCIENCE', 6)],"),
    ('  strat="A table of advanced students around a professor raises the city\'s research by a share, which pays best in a "\n'
     '        "city that already researches a lot. It needs a University.",',
     '  strat="A table of advanced students around a professor adds research and raises the city\'s research by a small "\n'
     '        "share. It needs a University.",'),
    # Hackerspace -> Preprint Server (same numbers; great-person points now Great Scientist)
    ("W(key='HZ_HACKERSPACE', kind='B', name='Hackerspace', tech=OK, adv='ADVISOR_SCIENCE', sizes=(1, 0, 1, 2),\n"
     "  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS')],\n"
     "  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(0, 6))],\n"
     "  gp=('UNIT_GREAT_ENGINEER', 1), props=[('EDUCATION', 10)], flav=[('SCIENCE', 5), ('PRODUCTION', 4)],",
     "W(key='HZ_PREPRINT_SERVER', kind='B', name='Preprint Server', tech=OK, adv='ADVISOR_SCIENCE', sizes=(1, 0, 1, 2),\n"
     "  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS')],\n"
     "  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(0, 6))],\n"
     "  gp=('UNIT_SCIENTIST', 1), props=[('EDUCATION', 10)], flav=[('SCIENCE', 5), ('PRODUCTION', 4)],"),
    ('  pedia="A hackerspace is a workshop run by its members, who share tools, machines, skills and the results of their "\n'
     '        "tinkering. One of the first, c-base in Berlin, opened in 1995, and many more grew up in Germany around the "\n'
     '        "Chaos Computer Club. In 2007 a group of American hackers toured the German and Austrian spaces and took the "\n'
     '        "idea home; within a few years there were hundreds around the world, joined by fab labs with their laser "\n'
     '        "cutters and 3D printers and by makerspaces in libraries and schools. Members teach one another programming, "\n'
     '        "electronics, welding and sewing, and publish their designs as open hardware so that others can copy and "\n'
     '        "improve them. A hackerspace is open knowledge in practice: learning by building, and building in public.",\n'
     '  strat="A shared workshop where people learn by building: production, research and great-engineer points. It needs "\n'
     '        "computers and power.",\n'
     '  art=("A cluttered workshop with a laser cutter, soldering stations, a small 3D printer and a robot arm, people working "\n'
     '       "at long benches.", "Neon pink and cyan lights, dark walls, glowing screens."))',
     '  pedia="A preprint is a scientific paper shared before a journal has reviewed and printed it. Physicists had long "\n'
     '        "mailed typed or printed copies of new papers to colleagues, because journals took many months to publish "\n'
     '        "them. In August 1991 a physicist at the Los Alamos National Laboratory set up an automatic server that "\n'
     '        "collected preprints in theoretical high-energy physics and sent them out by electronic mail; a web interface "\n'
     '        "followed in 1993. Within a few years most of physics, then mathematics and computer science, posted new work "\n'
     '        "there first. The archive took the name arXiv in 1998 and moved to Cornell University in 2001, and biologists "\n'
     '        "and physicians opened servers of their own in the 2010s. A preprint server makes a result public, free to "\n'
     '        "anyone, on the day it is written, so that others can check, cite and build on it at once.",\n'
     '  strat="A free archive of new research papers: production, research and great-scientist points. It needs "\n'
     '        "computers and power.",\n'
     '  art=("A rack of servers with a sheaf of loose printed pages fanned out in front of it and an open padlock beside "\n'
     '       "them, no text.", "Dark grey steel, green status lights, white paper, a brass padlock."))'),
    # Institut de France: +2 research on Philosophical Societies -> +1
    ("gbec([('BUILDING_HZ_PHILOSOPHICAL_SOCIETY', (0, 2)),", "gbec([('BUILDING_HZ_PHILOSOPHICAL_SOCIETY', (0, 1)),"),
    # Open Encyclopedia needs the Preprint Server
    ("  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_HACKERSPACE']))],",
     "  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_PREPRINT_SERVER']))],"),
    ('        "great scientists. It needs a Hackerspace and power.",',
     '        "great scientists. It needs a Preprint Server and power.",'),
])
apply(ST + r'\TU\notes_TU.md', [
    ('Radiation Laboratory beside CERN, the Hackerspace and the Open Encyclopedia beside the Internet Archive.',
     'Radiation Laboratory beside CERN, the Preprint Server and the Open Encyclopedia beside the Internet Archive.'),
    ('* Hackerspaces: c-base 1995, CCC orbit, the 2007 American tour (Wikipedia "C-base", Hackaday, Make).',
     '* Preprint Server (was Hackerspace until the round-7 review: the live Makerspace is the same subject; same numbers,\n'
     '  great-person points now Great Scientist): the Los Alamos e-mail server for hep-th preprints, August 1991; web\n'
     '  interface 1993; named arXiv 1998; at Cornell from 2001; bioRxiv 2013 and medRxiv 2019 (Wikipedia "ArXiv",\n'
     '  "BioRxiv", "MedRxiv"). Its founder is living and is not named.'),
])
