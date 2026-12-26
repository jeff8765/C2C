# -*- coding: utf-8 -*-
"""r15_rows.py - round 15's tech plan as rows for the DRY-RUN weave in this work copy (content\\r15\\plan\\_work\\wv\\r14x).
Same line form as r14_rows.py:
  thread | name | ERA | slot | row | OR (the arrow) | ANDs (;) | dependents (; name:c) | why (the weave edge in words)
slot = a column of the layout this generation is built on (generation r12): live column (generation r14) minus 7 for
live columns 171-188.  So 164 = live 171, 165 = 172, 166 = 173, 175 = 182, 176 = 183, 177 = 184.
The real round-15 weave makes a generation r15 with round 14 frozen; then the slots are the live columns themselves.
Edit here, then in this folder: python techweave.py build | layout | check"""

ROWS = r"""
LT|Mission Autonomy|TRANSHUMAN|164|17|Automated Mathematics||Embryo Colonization:c|a craft hours or years of light from home must decide for itself (Remote Agent on Deep Space 1, May 1999); a seedship has no crew to ask
LT|Delay-Tolerant Networking|TRANSHUMAN|165|17|Mission Autonomy||Interstellar Laser Links:c|store and forward with custody transfer (the Bundle Protocol, RFC 4838 of 2007 and RFC 5050; on the space station since 2016): a link whose answer takes years
LT|Local Interstellar Medium|TRANSHUMAN|166|17|Delay-Tolerant Networking|Interstellar Precursors;Heliophysics|Interstellar Deceleration:c|the gas and dust between the Sun and the near stars (the IBEX ribbon, 2009; Voyager 1 beyond the heliopause, 2012); a magnetic sail brakes against that gas
LT|Interstellar Dust Shielding|TRANSHUMAN|166|7|Nanotroids|Advanced Shielding;Nuclear Pulse Propulsion|Generation Ships:c|at a few percent of light speed a grain of dust is a shell (the beryllium erosion shield of Project Daedalus, 1978, kept in repair by its robot wardens): no worldship without it
LT|Atmospheric Biosignatures|GALACTIC|175|19|Lunar Biorepository|Exo-Earth Imaging;Gravitational Lensing|Planet Scanning:c|reading a planet's air for life (Lovelock, 1965; the Galileo flyby of Earth, Sagan and others, 1993); the catalogue of Earth's own life is the reference (layout arrow)
LT|Exocartography|GALACTIC|176|11|Planet Cracking|Hypertelescopes|Jovian Terraforming:c|maps of a world from the changing light of one point; the first map of a planet of another star was of a gas giant (HD 189733 b, Knutson and others, 2007; Earth seen by EPOXI, 2009); the arrow follows the core tree, which hangs Planet Scanning on Planet Cracking (layout arrow)
LT|Wait Calculation|GALACTIC|177|3|Antimatter Rockets|Millennial Institutions;Generation Ships|Stellar Husbandry:c|launch now, or wait for a faster ship that overtakes (Kennedy, JBIS 2006): the discipline of works that outlast their planners
LT|Deep-Space Parallax|GALACTIC|177|17|Pulsar Timescale|Interstellar Laser Links|Artificial Stars:c|two observers far apart see the near stars shifted (New Horizons, 22-23 April 2020: Proxima Centauri and Wolf 359); what is known of any star rests on its distance
LT|Red Dwarf Habitability|GALACTIC|177|19|Engineered Radioresistance|Atmospheric Biosignatures;Planet Scanning|Stellar Husbandry:c|worlds locked to a flaring star (Joshi, Haberle and Reynolds, 1997; the Proxima superflare of March 2016): most of the near stars are red dwarfs, and they outlive the Sun
"""


def tech_type(name):
    import re
    return 'TECH_HZ_' + re.sub(r'[^A-Z0-9]+', '_', name.upper()).strip('_')


def rows():
    out = []
    for ln in ROWS.strip().splitlines():
        f = [x.strip() for x in ln.split('|')]
        if len(f) != 9:
            raise SystemExit('bad row: ' + ln)
        th, name, era, slot, row, or_, ands, to, why = f
        out.append({'thread': th, 'name': name, 'type': tech_type(name), 'era': era, 'slot': slot, 'row': int(row),
                    'or': or_, 'and': [a for a in ands.split(';') if a],
                    'to': [tuple(t.rsplit(':', 1)) for t in to.split(';') if t], 'why': why})
    return out


def add(N, COLUMNS):
    for r in rows():
        N(r['type'], int(r['slot']), r['row'], r['or'], r['and'], r['to'], name=r['name'], era=r['era'],
          note=r['why'], thread=r['thread'])
