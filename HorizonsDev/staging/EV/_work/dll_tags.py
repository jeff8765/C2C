# -*- coding: utf-8 -*-
"""dll_tags.py - confirm that every XML tag name used by the EV files occurs as a string in the INSTALLED game DLL
(the DLL is older than the GitHub source that was read, so this guards against tags the old DLL does not read)."""
import os, re, sys
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
dll = os.path.join(MOD, 'Assets', 'CvGameCoreDLL.dll')
data = open(dll, 'rb').read()
print('DLL %s: %d bytes, mtime %s' % (dll, len(data), __import__('time').strftime('%Y-%m-%d', __import__('time').localtime(os.path.getmtime(dll)))))


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


tags = set()
for f in ('Horizons_EV_CIV4EventTriggerInfos.xml', 'Horizons_EV_CIV4EventInfos.xml'):
    root = etree.parse(os.path.join(OUT, 'Modules', 'Horizons', f), etree.XMLParser(remove_comments=True)).getroot()
    for el in root.iter():
        n = ln(el)
        if n:
            tags.add(n)
missing = []
for t in sorted(tags):
    a = t.encode('ascii')
    w = t.encode('utf-16-le')
    na, nw = data.count(a + b'\x00'), data.count(w + b'\x00\x00')
    print('  %-28s ascii %-3d wide %-3d' % (t, na, nw))
    if na + nw == 0:
        missing.append(t)
# wrapper / positional children are read without their own name (GetChildXmlVal / TryMoveToXmlFirstChild())
positional = {'Civ4EventInfos', 'Civ4EventTriggerInfos', 'EventInfos', 'EventTriggerInfos', 'EventInfo', 'EventTriggerInfo',
              'TriggerText', 'Text', 'Era', 'Building', 'Event', 'ObsoleteTech', 'BuildingExtraYield', 'YieldType', 'iExtraYield',
              'BuildingExtraCommerce', 'CommerceType', 'iExtraCommerce', 'FreeSpecialistCount', 'SpecialistType', 'iFreeSpecialistCount',
              'EventChance', 'iEventChance'}
real_missing = [t for t in missing if t not in positional]
print('tags without a string in the DLL: %s' % missing)
print('of those, not positional/wrapper tags (would be a real problem): %s' % real_missing)
for probe in ('TXT_KEY_EVENT_TEMP_HAPPY_CITY', 'TXT_KEY_EVENT_ADDITIONAL_CHANCE', 'TXT_KEY_EVENT_REVOLT_TURNS', 'TXT_KEY_MISC_PROGRESS_TOWARDS_TECH',
              'TXT_KEY_EVENT_FREE_SPECIALIST', 'TXT_KEY_EVENT_GOLDEN_AGE', 'NotImprovementsRequired', 'bNotOnCity', 'PrereqGameOption'):
    print('  probe %-36s ascii %d wide %d' % (probe, data.count(probe.encode('ascii')), data.count(probe.encode('utf-16-le'))))
sys.exit(1 if real_missing else 0)
