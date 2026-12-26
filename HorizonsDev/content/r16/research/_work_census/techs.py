"""Live tech table (core + every module TechInfos), real parser. Writes techs.json. Read only."""
import glob
import json
import os
import re
import xml.etree.ElementTree as ET

A = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
W = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r16\research\_work_census"
ERA_PCT = {}


def strip_ns(root):
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


eras = strip_ns(ET.parse(os.path.join(A, r"XML\GameInfo\CIV4EraInfos.xml")).getroot())
for e in eras.iter('EraInfo'):
    ERA_PCT[e.findtext('Type')] = int(e.findtext('iResearchPercent') or 100)

files = [os.path.join(A, r"XML\Technologies\CIV4TechInfos.xml")] + sorted(glob.glob(os.path.join(A, 'Modules', '**', '*TechInfos.xml'), recursive=True))
techs = {}
for f in files:
    root = strip_ns(ET.parse(f).getroot())
    for t in root.iter('TechInfo'):
        ty = t.findtext('Type')
        d = techs.setdefault(ty, {'file': os.path.relpath(f, A)})
        for tag in ('iCost', 'iGridX', 'iGridY', 'Era', 'bDisable', 'Description', 'iAdvancedStartCost'):
            v = t.findtext(tag)
            if v is not None:
                d[tag] = v
        ands = [x.text for x in t.findall('AndPreReqs/PrereqTech')]
        ors = [x.text for x in t.findall('OrPreReqs/PrereqTech')]
        if ands:
            d['and'] = ands
        if ors:
            d['or'] = ors
for ty, d in techs.items():
    c = int(d.get('iCost', 0))
    d['iCost'] = c
    d['iGridX'] = int(d.get('iGridX', 0))
    d['dis'] = d.get('bDisable', '0') == '1'
    d['era_pct'] = ERA_PCT.get(d.get('Era'), 100)
    d['normal'] = c * 5 * d['era_pct'] // 100       # x TECH_COST_MODIFIER 500 % x era % x speed 100 %
    d['snail'] = d['normal'] * 6
json.dump(techs, open(W + r"\techs.json", 'w'), indent=0)
live = {k: v for k, v in techs.items() if not v['dis']}
print('techs', len(techs), 'live', len(live), 'max col', max(v['iGridX'] for v in live.values()))
