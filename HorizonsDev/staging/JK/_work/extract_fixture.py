"""Extract the test fixture of batch JK from a COPY of the player's save (read only; Python 3).

    python -I extract_fixture.py <save copy> [--names]

Writes next to this script:
  fixture_replay.tsv   every replay message: turn, type, player, x, y, colour, text (tabs and newlines in a text are
                       written as spaces) - the same fields CyGame.getReplayMessage*() return in the game
  fixture_ledger.tsv   every building of every city: owner, city id, building Type, built by (player), year built
  fixture_buildings.tsv  the building Types of the ledger: Type, English name, max global / player instances, era of
                       the prerequisite technology, movie / painting path, prerequisite technology, special building
                       Type, bAutoBuild, iCost (from the XML)
  fixture_eras.tsv     era Type and English name, in order
  fixture_events.tsv   every pack event (EVENT_HZ_*): Type and the English text of its choice
  fixture_cities.tsv   every city: id, owner, x, y, name, turn founded, turn acquired, original owner, previous owner,
                       population, highest population (fields that the save does not hold are written as -1)
--names prints the element names of the first city object (to find the field names) and stops.
Source save: HorizonsDev\\content\\r12\\research\\_work_ui\\save_copy.CivBeyondSwordSave (the UI paper's copy of the
player's newest save, turn 1485).
"""
import os
import struct
import sys

SAVETOOLS = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/engine/savetools"
sys.path.insert(0, SAVETOOLS)
import c2csave  # noqa: E402
import save_rows  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
path = sys.argv[1]
raw = c2csave.raw_body(path)
names = save_rows.all_names(path, raw)
u = struct.unpack_from


def clean(s):
    return s.replace('\t', ' ').replace('\r', ' ').replace('\n', ' ')


def val(t, off, n):
    if n == 1:
        return u('<b', raw, off)[0]
    if n == 2:
        return u('<h', raw, off)[0]
    if n == 4:
        return u('<i', raw, off)[0]
    return None


if '--names' in sys.argv:
    for start, end in save_rows.objects(raw, 'CvCity::write'):
        for name, t, off, n in save_rows.elements(raw, start, end, names):
            print(name, t, n)
        break
    sys.exit(0)

# ---------------------------------------------------------------- replay (as replay_in_save.py of the UI paper)
p = c2csave.Parser(raw, c2csave.shell_names(path))
msgs = []
cur = None
for ev in p.events():
    if ev[0] != 'elem':
        continue
    name, t, pos, size, off = ev[1], ev[2], ev[3], ev[4], ev[5]
    if not name.startswith('CvReplayMessage'):
        continue
    field = name.split('::')[-1]
    if field == 'm_iTurn':
        cur = {}
        msgs.append(cur)
    if cur is None:
        continue
    if t in c2csave.FIXED and c2csave.FIXED[t] == 4:
        cur[field] = struct.unpack_from('<i', raw, off)[0]
    elif t in (c2csave.T_WSTRING, c2csave.T_STD_WSTRING):
        ln = struct.unpack_from('<i', raw, off)[0]
        cur[field] = raw[off + 4:off + 4 + 2 * ln].decode('utf-16-le', 'replace')
out = []
for m in msgs:
    out.append('\t'.join([str(m.get('m_iTurn', -1)), str(m.get('m_eType', -1)), str(m.get('m_ePlayer', -1)),
                          str(m.get('m_iPlotX', -1)), str(m.get('m_iPlotY', -1)), str(m.get('m_eColor', -1)),
                          clean(m.get('m_szText') or '')]))
f = open(os.path.join(HERE, 'fixture_replay.tsv'), 'w', encoding='utf-8', newline='\n')
f.write('\n'.join(out) + '\n')
f.close()

# ---------------------------------------------------------------- cities
WANT = ('m_iID', 'm_eOwner', 'm_iX', 'm_iY', 'm_iGameTurnFounded', 'm_iGameTurnAcquired', 'm_eOriginalOwner',
        'm_ePreviousOwner', 'm_iPopulation', 'm_iHighestPopulation')
def class_map(ct_want):
    """the save's own index -> Type table of one info class (0 = buildings), from the save's header"""
    data = open(path, 'rb').read()
    head = data[:c2csave._body_start(data)]
    pos = 0
    while True:
        at = head.find(b'\xfd\xff\xff\xff', pos)
        if at < 0:
            return []
        ct, cnt = struct.unpack_from('<ii', head, at + 4)
        if ct == ct_want and 0 < cnt < 20000:
            res = []
            q = at + 12
            for _ in range(cnt):
                n = struct.unpack_from('<i', head, q)[0]
                res.append(head[q + 4:q + 4 + n].decode('latin-1'))
                q += 4 + n
            return res
        pos = at + 4


BTYPES = class_map(0)
rows = []
ledger = []
for start, end in save_rows.objects(raw, 'CvCity::write'):
    c = {}
    cur = None
    for name, t, off, n in save_rows.elements(raw, start, end, names):
        k = name.split('::')[-1]
        if k in WANT:
            c[k] = val(t, off, n)
        elif k == 'm_szName':
            cnt = u('<i', raw, off)[0]
            c['name'] = raw[off + 4:off + 4 + 2 * cnt].decode('utf-16-le', 'replace')
        elif k == 'BuildingLedgerType':
            cur = [val(t, off, n), -1, None]
            ledger.append((c, cur))
        elif k == 'BuildingLedgerBuiltBy' and cur is not None:
            cur[1] = val(t, off, n)
        elif k == 'BuildingLedgerTimeBuilt' and cur is not None:
            cur[2] = val(t, off, n)
    rows.append('\t'.join([str(c.get('m_iID', -1)), str(c.get('m_eOwner', -1)), str(c.get('m_iX', -1)),
                           str(c.get('m_iY', -1)), clean(c.get('name', '?')), str(c.get('m_iGameTurnFounded', -1)),
                           str(c.get('m_iGameTurnAcquired', -1)), str(c.get('m_eOriginalOwner', -1)),
                           str(c.get('m_ePreviousOwner', -1)), str(c.get('m_iPopulation', -1)),
                           str(c.get('m_iHighestPopulation', -1))]))
f = open(os.path.join(HERE, 'fixture_cities.tsv'), 'w', encoding='utf-8', newline='\n')
f.write('\n'.join(rows) + '\n')
f.close()

# ---------------------------------------------------------------- building ledger: owner, city id (ids are per owner), Type, built by, year
lrows = []
used = set()
for c, (bt, by, yr) in ledger:
    if bt is None or not (0 <= bt < len(BTYPES)) or yr is None:
        continue
    used.add(BTYPES[bt])
    lrows.append('%d\t%d\t%s\t%d\t%d' % (c.get('m_eOwner', -1), c.get('m_iID', -1), BTYPES[bt], by, yr))
f = open(os.path.join(HERE, 'fixture_ledger.tsv'), 'w', encoding='utf-8', newline='\n')
f.write('\n'.join(lrows) + '\n')
f.close()

# ---------------------------------------------------------------- building infos of the used Types (from the XML)
import glob  # noqa: E402
import re  # noqa: E402
ASSETS = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', 'Assets'))


def blank(t):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), t, flags=re.S)


def xml_files(pattern):
    out_ = []
    for root in ('XML', 'Modules'):
        out_ += glob.glob(os.path.join(ASSETS, root, '**', pattern), recursive=True)
    return [x for x in out_ if x.lower().endswith('.xml')]


TEXT = {}
for fn in xml_files('*GameText*.xml') + xml_files('*Text*.xml'):
    t = blank(open(fn, encoding='latin-1', errors='replace').read())
    for m in re.finditer(r'<Tag>(\w+)</Tag>\s*<English>(.*?)</English>', t, re.S):
        TEXT.setdefault(m.group(1), m.group(2).strip())
TECH_ERA = {}
ERAS = []
for fn in xml_files('*CIV4EraInfos.xml'):
    t = blank(open(fn, encoding='latin-1', errors='replace').read())
    for m in re.finditer(r'<EraInfo>.*?<Type>(\w+)</Type>.*?<Description>(\w+)</Description>', t, re.S):
        if m.group(1) not in [e for e, d in ERAS]:
            ERAS.append((m.group(1), TEXT.get(m.group(2), m.group(1))))
for fn in xml_files('*CIV4TechInfos.xml'):
    t = blank(open(fn, encoding='latin-1', errors='replace').read())
    for b in t.split('<TechInfo>')[1:]:
        ty = re.search(r'<Type>(\w+)</Type>', b)
        er = re.search(r'<Era>(\w+)</Era>', b)
        if ty and er:
            TECH_ERA.setdefault(ty.group(1), er.group(1))
MOVIE = {}
for fn in xml_files('*ArtDefines_Movie.xml'):
    t = blank(open(fn, encoding='latin-1', errors='replace').read())
    for m in re.finditer(r'<Type>(\w+)</Type>\s*<Path>([^<]*)</Path>', t):
        MOVIE.setdefault(m.group(1), m.group(2).strip())
binfo = {}
for fn in xml_files('*CIV4BuildingInfos.xml'):
    t = blank(open(fn, encoding='latin-1', errors='replace').read())
    for b in t.split('<BuildingInfo>')[1:]:
        ty = re.search(r'<Type>(\w+)</Type>', b)
        if not ty or ty.group(1) not in used or ty.group(1) in binfo:
            continue
        g = lambda tag, d='': (re.search(r'<%s>([^<]*)</%s>' % (tag, tag), b) or [None, d])[1]  # noqa: E731
        desc = TEXT.get(g('Description'), ty.group(1))
        era = TECH_ERA.get(g('PrereqTech'), '')
        binfo[ty.group(1)] = (desc, g('iMaxGlobalInstances', '-1'), g('iMaxPlayerInstances', '-1'), era,
                              MOVIE.get(g('MovieDefineTag'), ''), g('PrereqTech'), g('SpecialBuildingType'),
                              g('bAutoBuild', '0'), g('iCost', '0'))
brows = ['\t'.join([ty] + [clean(str(x)) for x in binfo.get(ty, (ty, '-1', '-1', '', '', '', '', '0', '0'))]) for ty in sorted(used)]  # noqa: E501
f = open(os.path.join(HERE, 'fixture_buildings.tsv'), 'w', encoding='utf-8', newline='\n')
f.write('\n'.join(brows) + '\n')
f.close()
evrows = []
for fn in xml_files('Horizons_*_CIV4EventInfos.xml'):
    t = blank(open(fn, encoding='latin-1', errors='replace').read())
    for m in re.finditer(r'<EventInfo>\s*<Type>(EVENT_HZ_\w+)</Type>\s*<Description>(\w*)</Description>', t):
        evrows.append('%s\t%s' % (m.group(1), clean(TEXT.get(m.group(2), ''))))
f = open(os.path.join(HERE, 'fixture_events.tsv'), 'w', encoding='utf-8', newline='\n')
f.write('\n'.join(sorted(evrows)) + '\n')
f.close()
f = open(os.path.join(HERE, 'fixture_eras.tsv'), 'w', encoding='utf-8', newline='\n')
f.write('\n'.join(['%s\t%s' % e for e in ERAS]) + '\n')
f.close()
print('replay messages %d, cities %d, ledger rows %d, building types %d (%d found in the XML), eras %d'
      % (len(out), len(rows), len(lrows), len(used), len(binfo), len(ERAS)))
