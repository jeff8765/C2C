# -*- coding: utf-8 -*-
"""_rep_edits.py - the hand edits of the repair pass (2026-11-15, r8-architect-2), applied by _rep_apply.py on top of
_valid_0012\\weave_src_r8.py. One entry per repaired row: the fields of its N(...) call that change.
Rule (coordinator): the arrow source must really have come BEFORE the new tech and a sentence must honestly connect
them; it need not be the draft's `from` (which then stays an AND icon where it can)."""

R = ' [repair 2026-11-15]'

EDITS = {
    # ---------------------------------------------------------------- ANCIENT
    'TECH_HZ_EPIC_POETRY': dict(
        or_='Monarchy', and_=['Writing'],
        dev='arrow from Monarchy (the Sumerian Bilgamesh poems are court poetry about a king of Uruk; Shulgi of Ur, '
            '21st century BC, called Gilgamesh his brother); Writing becomes an AND: no free cell lies within reach of it'
            + R),
    'TECH_HZ_PERFUMERY': dict(
        or_='Monarchy', and_=['Oil Pressing'],
        dev='arrow from Monarchy (Tapputi was a perfumer of the Assyrian royal palace: scented oils were made for kings '
            'and temples); Oil Pressing becomes an AND: no free cell lies within reach of it; Distillation is a round-7 '
            'technology (frozen): required instead by Invention, which Distillation feeds' + R),
    'TECH_HZ_CENSUS': dict(
        or_='Monarchy', and_=['Writing'],
        dev='arrow from Monarchy (the count was the king\'s: Egypt dated reign years by the royal count of the herds, '
            'Palermo Stone); Writing becomes an AND: no free cell lies within reach of it; not required by Monarchy: it '
            'stands in column 32, left of or beside the free cells' + R),
    'TECH_HZ_PUBLIC_BATHS': dict(
        slot='28', row=1, or_='Leisure', and_=[],
        dev='not required by Classical Lifestyle: an era gateway keeps its prerequisites; arrow from Leisure (bathing as '
            'public leisure: the bath was where the city spent its free hours); Plumbing dropped as a prerequisite: it '
            'stands in column 30 behind a full column 32, so no cell right of it can take an arrow from a true '
            'predecessor (the old source, Water Clocks, had no real link)' + R),
    # ---------------------------------------------------------------- CLASSICAL
    'TECH_HZ_PROVINCIAL_ADMINISTRATION': dict(
        slot='38', row=3, or_='Siege Warfare', and_=['Monarchy'],
        dev='arrow from Siege Warfare (Tiglath-Pileser III made the cities his siege trains took into provinces under '
            'appointed governors, 745-727 BC); Monarchy becomes an AND: no free cell lies within reach of it; not '
            'required by Mail: it stands in column 35, left of or beside the free cells; not required by Road Building: '
            'it stands in column 36, left of or beside the free cells; required by Paved Roads instead (the Royal Road '
            'and the Roman viae served the governors)' + R),
    'TECH_HZ_MEMORY_ARTS': dict(
        slot='40+', row=5, or_='Poetry', and_=['Literature', 'Oratory'], to=[('Education', 'c')],
        dev='arrow from Poetry (the method of loci is credited to the poet Simonides of Ceos, c. 500 BC); Literature and '
            'Oratory become ANDs: no free cell lies within reach of them; Academies is a round-7 technology (frozen): '
            'required instead by Education (draft), which the memory arts served from the schools of rhetoric to the '
            'medieval masters' + R),
    'TECH_HZ_HISTORIOGRAPHY': dict(
        slot='36+', row=3, or_='Geography', and_=['Literature'],
        dev='arrow from Geography (history began as Ionian inquiry into lands and peoples: Herodotus used and corrected '
            'the Journey round the Earth of Hecataeus of Miletus, c. 500 BC); Literature becomes an AND: no free cell lies '
            'within reach of it; Archeology gets no icon: it already needs it through Geology' + R),
    'TECH_HZ_WINDOW_GLASS': dict(
        slot='40', row=7, or_='Mosaic Working', and_=['Glass Blowing'],
        dev='arrow from Mosaic Working (coloured glass set into the walls of a building: the mosaicist\'s glass '
            'tesserae, then the glazier\'s panes of the Roman baths and houses); Glass Blowing becomes an AND: no free '
            'cell lies within reach of it' + R),
    # ---------------------------------------------------------------- MEDIEVAL
    'TECH_HZ_KITES': dict(
        slot='42', row=3, or_='Medieval Lifestyle', and_=['Sericulture'],
        dev='arrow from the era gateway Medieval Lifestyle (the first dated kite flew at the siege of Taicheng, 549); '
            'Sericulture stays an AND (kites of silk and bamboo); Paper dropped as a prerequisite: the first kites were '
            'silk, and no cell right of Paper can take an arrow from a true predecessor (the old source, Woodblock '
            'Printing, came after the first kites)' + R),
    'TECH_HZ_MINERAL_ACIDS': dict(
        slot='49', row=19, or_='Banking', and_=['Alchemy', 'Distillation'],
        dev='arrow from Banking (aqua fortis parted gold from silver in the assay offices and mints of the banking '
            'cities); Alchemy becomes an AND: no free cell lies within reach of it; Chemistry gets no icon: it already '
            'needs it through Metallurgy' + R),
    'TECH_HZ_CHANCERY': dict(
        or_='Education', and_=['Civil Service'],
        dev='arrow from Education (the chancery was staffed by the schooled clerks, clerici, of the realm); Civil '
            'Service becomes an AND: no free cell lies within reach of it; not required by Charters: it stands in column '
            '52, left of or beside the free cells; not required by Warrants and Decrees: it stands in column 53, left of '
            'or beside the free cells; required by Political Philosophy, which builds on Charters: Charters stands in '
            'column 52, left of or beside the free cells' + R),
    'TECH_HZ_CASTLE_BUILDING': dict(
        or_='Chancery', and_=['Vassalage'],
        dev='arrow from Chancery (kings ruled the private castles by written act: Charles the Bald\'s Edict of Pitres '
            '(864) ordered unlicensed castles razed, and English licences to crenellate were chancery letters); '
            'Vassalage becomes an AND: no free cell lies within reach of it; not required by Feudalism: it stands in '
            'column 47, left of or beside the free cells; required by Gunpowder instead (siege cannon were built to '
            'break the castle); Vassalage and Feudalism stand in adjacent columns: there is no cell between them for a '
            'subdivision' + R),
    'TECH_HZ_QUARANTINE': dict(
        or_='Compass', and_=['Plague Medicine'],
        dev='arrow from Compass (quarantine kept open the ports of the sea-trading republics, Ragusa and Venice, whose '
            'ships sailed by the compass); Plague Medicine becomes an AND: no free cell lies within reach of it' + R),
    # ---------------------------------------------------------------- RENAISSANCE
    'TECH_HZ_RESIDENT_EMBASSIES': dict(
        or_='Jurisprudence', and_=['Political Philosophy', 'Cryptanalysis'],
        dev='arrow from Jurisprudence (the canon lawyers wrote the law of legation: Bernard du Rosier\'s treatise on '
            'ambassadors, 1436); Political Philosophy becomes an AND: no free cell lies within reach of it; Law of '
            'Nations is a round-7 technology (frozen): required instead by Enlightenment, which Law of Nations feeds; '
            'Cryptanalysis becomes an AND: the cipher secretaries of Milan and Venice read the dispatches of the '
            'resident ambassadors' + R),
    # ---------------------------------------------------------------- religion leaves: the faith authors changed
    # their tables (staging FA / FB techs_*.tsv, 2026-11-15 00:10-00:13): leaf_under is now the draft of these rows
    'TECH_HZ_THE_DREAMING': dict(and_=[]),
    'TECH_HZ_BON': dict(and_=[], dev=None),
    'TECH_HZ_MITHRAISM': dict(and_=[], dev=None),
    'TECH_HZ_MANICHAEISM': dict(
        and_=['The Codex', 'Dualism'],
        dev='arrow from Aesthetics (Mani was remembered as a painter, and his picture-book was a scripture of the '
            'faith); The Codex becomes an AND: no free cell lies within reach of it' + R),
    'TECH_HZ_GAIANISM': dict(and_=['Conservation Biology', 'Ecology']),
    # ---------------------------------------------------------------- INDUSTRIAL (x80 is full in all ten rows: a
    # tech at x81-84 can only take its arrow from x80-83; rows without a true predecessor there move era where the
    # real date allows)
    'TECH_HZ_NEUROLOGY': dict(
        slot='57', row=3, or_='Scientific Method', and_=['Anatomy'], to=[('Psychology', 'c')],
        era='RENAISSANCE',
        dev='ERA moved from Industrial to Renaissance: Thomas Willis named neurology in his Cerebri Anatome (1664) and '
            'Galvani found animal electricity (1791), and no Industrial cell can take an arrow from a true predecessor; '
            'arrow from Scientific Method (Willis worked in the experimental Oxford circle, Wren drew his plates); '
            'Voltaic Pile dropped as a prerequisite: Volta built the pile (1800) to answer Galvani, so it came after; '
            'required by Psychology (draft); Neural Networks gets no icon: it already needs it through Psychology' + R),
    'TECH_HZ_MODERN_POLICING': dict(
        slot='60+', row=11, or_='Representative Democracy', and_=[], to=[('Criminology', 'c')],
        era='RENAISSANCE',
        dev='ERA moved from Industrial to Renaissance: the Paris lieutenancy of police (1667), the Thames River Police '
            '(1798) and Glasgow (1800) came before the Industrial era, and no Industrial cell can take an arrow from a '
            'true predecessor; arrow from Representative Democracy (the Metropolitan Police of 1829 was created by Act '
            'of Parliament as a civilian force answerable to the law); Industrial Lifestyle dropped as a prerequisite '
            '(an era gateway of the later era); required by Criminology (draft); Forensics gets no icon: it already needs it through Criminology'
            + R),
    'TECH_HZ_AERODYNAMICS': dict(
        slot='60', row=13, or_='Hot Air Balloon', and_=['Physics'], era='RENAISSANCE',
        dev='ERA moved from Industrial to Renaissance: George Cayley separated lift, drag and thrust in 1799, and no '
            'Industrial cell can take an arrow from a true predecessor (the old source, Motorsports, came 90 years '
            'later); arrow from Hot Air Balloon (the Montgolfier brothers\' flights of 1783 began the age of flight that Cayley '
            'set on a science); Balloon dropped as a prerequisite: it stands in the Industrial era, right of the cell'
            + R),
    'TECH_HZ_CLIMATOLOGY': dict(
        slot='60+', row=19, or_='Scientific Expeditions', and_=[], era='RENAISSANCE',
        dev='ERA moved from Industrial to Renaissance: Hadley explained the trade winds (1735) and Humboldt drew his '
            'isotherms (1817) from the measurements of his American expedition (1799-1804); no Industrial cell can take '
            'an arrow from a true predecessor (the old source, Mechanical Computation, had no real link); arrow from '
            'Scientific Expeditions (Humboldt\'s voyage); Thermodynamics and Statistics dropped as prerequisites: both '
            'stand in the Industrial era, right of the cell' + R),
    'TECH_HZ_VARIETY_THEATRE': dict(
        slot='70+1', row=7, or_='Mass Transit', and_=['Gas Lighting'],
        dev='arrow from Mass Transit (the music halls and vaudeville houses filled with audiences that omnibus, tram '
            'and underground brought into town); Gas Lighting becomes an AND: no free cell lies within reach of it; not '
            'required by Motion Pictures: it stands in column 79, left of or beside the free cells; not required by '
            'Radio: it stands in column 80, left of or beside the free cells; required by Mass Media instead (variety '
            'performers became the stars of film, radio and television comedy)' + R),
    'TECH_HZ_PERIODIC_LAW': dict(
        slot='70+1', row=17, or_='International Organizations', and_=['Research Universities', 'Chemistry', 'Spectroscopy'],
        dev='arrow from International Organizations (chemistry\'s first international congress, Karlsruhe 1860, settled '
            'the atomic weights Mendeleev ordered in 1869); Research Universities becomes an AND: no free cell lies '
            'within reach of it; Spectroscopy becomes an AND (the elements Bunsen and Kirchhoff found by their spectra, '
            '1860-61, were among those Mendeleev placed); not required by Quantum Physics: it already shows the icon of '
            'X-Rays (round 7)' + R),
    # moved one column (x82 -> x83, same source) so that the inserted column 70+3 keeps three techs
    'TECH_HZ_SEASIDE_RESORTS': dict(slot='70+3', row=11),
    'TECH_HZ_OPEN_PIT_MINING': dict(slot='70+3', row=5),
}

from _rep_edits_b import EDITS_B as _B
EDITS.update(_B)
