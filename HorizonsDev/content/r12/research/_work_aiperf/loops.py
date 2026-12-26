"""loops.py - list every loop over all info types (buildings, units, techs, promotions, bonuses, civics...) in the
simulation sources, with its enclosing function. Output: loops.txt beside this script. Read-only helper of r12-aiperf."""
import re, os, collections
SRC = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\c2c\Sources"
FILES = ['CvCity.cpp', 'CvCityAI.cpp', 'CvPlayer.cpp', 'CvPlayerAI.cpp', 'CvTeam.cpp', 'CvTeamAI.cpp', 'CvGame.cpp',
         'CvGameAI.cpp', 'CvUnit.cpp', 'CvUnitAI.cpp', 'CvPlot.cpp', 'CvSelectionGroup.cpp', 'CvSelectionGroupAI.cpp',
         'CvMap.cpp', 'CvArea.cpp', 'CvPropertySolver.cpp', 'CvContractBroker.cpp', 'CvBuildingList.cpp', 'CvUnitList.cpp']
KINDS = {
    'BUILDING': re.compile(r'getNumBuildingInfos\(\)|getBuildingInfos\(\)|iNumBuildings\b'),
    'UNIT': re.compile(r'getNumUnitInfos\(\)|getUnitInfos\(\)'),
    'TECH': re.compile(r'getNumTechInfos\(\)|getTechInfos\(\)'),
    'PROMO': re.compile(r'getNumPromotionInfos\(\)|getPromotionInfos\(\)'),
    'BONUS': re.compile(r'getNumBonusInfos\(\)'),
    'CIVIC': re.compile(r'getNumCivicInfos\(\)'),
    'BUILD': re.compile(r'getNumBuildInfos\(\)'),
    'IMPROVEMENT': re.compile(r'getNumImprovementInfos\(\)'),
}
LOOP = re.compile(r'\bfor\s*\(|foreach_\s*\(|algo::')
FUNC = re.compile(r'^[A-Za-z_][\w<>:,\*&\s]*\b(\w+::~?\w+)\s*\(')

def blank_comments(t):
    out = []
    i = 0; n = len(t)
    while i < n:
        if t.startswith('//', i):
            j = t.find('\n', i)
            j = n if j < 0 else j
            out.append(' ' * (j - i)); i = j
        elif t.startswith('/*', i):
            j = t.find('*/', i + 2)
            j = n if j < 0 else j + 2
            out.append(re.sub(r'[^\n]', ' ', t[i:j])); i = j
        else:
            out.append(t[i]); i += 1
    return ''.join(out)

res = []
for f in FILES:
    p = os.path.join(SRC, f)
    if not os.path.exists(p):
        continue
    lines = blank_comments(open(p, encoding='latin-1').read()).split('\n')
    cur = '?'
    for i, ln in enumerate(lines):
        m = FUNC.match(ln)
        if m and not ln.rstrip().endswith(';'):
            cur = m.group(1)
        if LOOP.search(ln):
            for k, rx in KINDS.items():
                if rx.search(ln):
                    res.append((f, i + 1, k, cur, ln.strip()[:110]))
by = collections.OrderedDict()
for r in res:
    by.setdefault((r[0], r[3]), []).append(r)
with open(os.path.join(os.path.dirname(__file__), 'loops.txt'), 'w') as o:
    for (f, fn), rs in by.items():
        o.write('%s %s: %s\n' % (f, fn, ', '.join('%s@%d' % (r[2], r[1]) for r in rs)))
print(len(res), 'loops in', len(by), 'functions')
