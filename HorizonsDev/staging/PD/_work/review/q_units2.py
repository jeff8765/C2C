import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pd_lib import *
def load(files, tag):
    merged, log = M.load_infos([f for f in files if os.path.isfile(f)], tag)
    return merged
unit_files = M.files_matching(os.path.join(M.XML, 'Units'), 'CIV4UnitInfos.xml', recursive=False)
for d in m.leaves:
    unit_files += M.files_matching(d, '_CIV4UnitInfos.xml')
UNITS = load(unit_files, 'UnitInfo')
def xml(e, tag):
    el = e.el(tag)
    return re.sub(r'\s+', ' ', re.sub(r'</?[A-Za-z]+[^>]*>', ' ', etree.tostring(el, encoding='unicode'))).strip() if el is not None else None
for t in sys.argv[1:]:
    e = UNITS['UNIT_' + t]
    print(t, '"%s"' % eng(e.get('Description')), '| and:', xml(e, 'PrereqAndBuildings'), '| or:', xml(e, 'PrereqOrBuildings'), '| bonus:', e.get('BonusType'), xml(e, 'PrereqBonuses'),
          '| tech:', e.get('PrereqTech'), '| maxInst:', e.get('iMaxPlayerInstances'), '| builds:', (xml(e, 'Builds') or '').replace('BUILD_', ''))
    for b in re.findall(r'BUILDING_[A-Z0-9_]+', (xml(e, 'PrereqAndBuildings') or '') + ' ' + (xml(e, 'PrereqOrBuildings') or '')):
        r = BYT.get(b)
        if r:
            print('      %s "%s" live=%s cats=%s tech=%s' % (b, eng(r['e'].get('Description')), r['live'], cat_s(r), techs.get(r['pt'], {}).get('en')))
