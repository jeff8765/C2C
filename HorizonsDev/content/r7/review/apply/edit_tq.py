# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST
apply(ST + r'\TQ\_work\gen_tq.py', [
    # Ropewalk: no free Rope (the live Roper / Factory (Rope) supply it); flammability as a static property
    ("         yields=(0, 2, 0), domprod=10, freebonus=[('BONUS_ROPE', 1)], props=[('PROPERTY_FLAMMABILITY', 3)],",
     "         yields=(0, 2, 0), domprod=10, sprops=[('PROPERTY_FLAMMABILITY', 3)],"),
    ('         strategy="Adds production and speeds the building of ships near a shipyard, and supplies the empire with "\n'
     '                  "rope; the hemp dust raises the risk of fire. Needs hemp or cotton fibres."),',
     '         strategy="Adds production and speeds the building of ships near a shipyard; the hemp dust raises the risk "\n'
     '                  "of fire. Needs hemp or cotton fibres."),'),
    # Trinity House: the +2 gold become +1
    ("         gbec=[('BUILDING_HZ_SAIL_LOFT', (2, 0, 0, 0)), ('BUILDING_HZ_ROPEWALK', (2, 0, 0, 0)),",
     "         gbec=[('BUILDING_HZ_SAIL_LOFT', (1, 0, 0, 0)), ('BUILDING_HZ_ROPEWALK', (1, 0, 0, 0)),"),
    # emitter: static Properties (live form of flammability), before the per-turn PropertyManipulators
    ("    if b.get('props'):\n        L.append('\\t\\t\\t<PropertyManipulators>')",
     "    if b.get('sprops'):\n        L.append('\\t\\t\\t<Properties>')\n        for p, n in b['sprops']:\n"
     "            L += ['\\t\\t\\t\\t<Property>', tl(5, 'PropertyType', p), tl(5, 'iPropertyValue', n), '\\t\\t\\t\\t</Property>']\n"
     "        L.append('\\t\\t\\t</Properties>')\n"
     "    if b.get('props'):\n        L.append('\\t\\t\\t<PropertyManipulators>')"),
])
apply(ST + r'\TQ\notes_TQ.md', [
    ("+2 production, +10 percent ship production, 1 free Rope, +3 flammability; obsolete with Polymerization |",
     "+2 production, +10 percent ship production, flammability 3 (static property); obsolete with Polymerization (review R7: the free Rope went, the live Roper supplies it; flammability was a +3 per-turn source) |"),
])
