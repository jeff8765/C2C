# Validate a GameText file against the game's own schema (Assets\XML\Schema\Civ4Gametext.xsd), as the game does.
import os, sys
from lxml import etree
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
for cand in (os.path.join(MOD, 'Assets', 'XML', 'Schema', 'Civ4Gametext.xsd'), os.path.join(MOD, 'Assets', 'XML', 'Schema', 'Civ4GameText.xsd')):
    if os.path.isfile(cand):
        xsd = cand
        break
schema = etree.XMLSchema(etree.parse(xsd))
for p in sys.argv[1:]:
    doc = etree.parse(p)
    ok = schema.validate(doc)
    print('%s: %s' % (os.path.basename(p), 'valid against ' + os.path.basename(xsd) if ok else 'INVALID: %s' % schema.error_log.last_error))
