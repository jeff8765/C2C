import re
from xml.etree import ElementTree as ET
p = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets\XML\Buildings\Civ4CityLSystem.xml"
t = re.sub(r'xmlns="[^"]*"', '', open(p, encoding='utf-8').read())
r = ET.fromstring(t.encode())
for pr in r.findall('LProduction'):
    at = ' '.join('%s' % a.text for a in pr.findall('Attribute'))
    tos = ' '.join('%s@%s%s' % (x.get('Name'), (x.findtext('Translate') or '0,0').replace('.000000',''), ('r'+x.findtext('Rotate')) if x.findtext('Rotate') else '') for x in pr.findall('To'))
    nref = len(pr.findall('ArtRef'))
    print(pr.get('From'), '[%s]' % at if at else '', '->', tos, ('(+%d decoration refs)' % nref) if nref else '')
