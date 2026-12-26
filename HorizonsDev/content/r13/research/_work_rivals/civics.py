"""Non-default tags of the civics the AIs run.  Read only."""
import glob
import os
import re
import xml.etree.ElementTree as ET
A = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
want = {'CIVIC_HZ_KIN_BAND', 'CIVIC_HZ_ORGANIC_GROWTH', 'CIVIC_HZ_CUSTOMARY_WAR', 'CIVIC_HZ_ISOLATION', 'CIVIC_HZ_BLOOD_FEUD',
        'CIVIC_HZ_ENDURANCE', 'CIVIC_HZ_TRIBUTE', 'CIVIC_CHIEFDOM', 'CIVIC_ANARCHISM', 'CIVIC_TRIBAL', 'CIVIC_PRIMITIVE',
        'CIVIC_HUNTER_GATHERING', 'CIVIC_CURRENCY_LESS', 'CIVIC_BORDERLESS', 'CIVIC_BARTER', 'CIVIC_SURVIVAL'}
skip = {'Type', 'Description', 'Civilopedia', 'Strategy', 'Help', 'Button', 'CivicOptionType', 'iAIWeight', 'Flavors'}
for f in glob.glob(os.path.join(A, 'XML', '**', '*CivicInfos*.xml'), recursive=True) + glob.glob(os.path.join(A, 'Modules', '**', '*CivicInfos*.xml'), recursive=True):
    if 'zWIP' in f:
        continue
    root = ET.fromstring(re.sub(r'\sxmlns(:\w+)?="[^"]*"', '', open(f, encoding='utf-8', errors='replace').read(), count=5))
    for c in root.iter('CivicInfo'):
        t = c.findtext('Type')
        if t not in want:
            continue
        items = []
        for ch in c:
            if ch.tag in skip:
                continue
            if len(ch) == 0 and (ch.text or '').strip() not in ('', '0', 'NONE'):
                items.append('%s=%s' % (ch.tag, ch.text.strip()))
            elif len(ch):
                items.append('%s{%s}' % (ch.tag, ' '.join((x.text or '').strip() for x in ch.iter() if (x.text or '').strip())[:80]))
        print(t, os.path.basename(f), '|', '; '.join(items)[:600])
