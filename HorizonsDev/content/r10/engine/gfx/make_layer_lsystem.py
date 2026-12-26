# -*- coding: ascii -*-
"""Round 10 "Strata": the plot-art file (CIV4PlotLSystem.xml) for the complementary improvements.
Step E3 (2026-11-16) and its follow-up for layer table version 2 (homes CN / CW / CE, the three-piece BAND, the new
Types of batches GS / GL / GW / GO; decision 24 item 1, CONTENT_PLAN_R10.md sections 2 and 7).

Two modes:
  default (version 2)  table R10\\LAYERS_R10.tsv (v2) + the complementary rows of R10\\CONTENT_R10.tsv (new Types),
                       improvement / art-define files of Assets AND of HZ\\staging\\G*\\ (staged batches win),
                       the model makers' table gfx\\layer_models.tsv, BAND = three pieces
                       -> gfx\\out_v2\\Assets\\XML\\Buildings\\CIV4PlotLSystem.xml + gfx\\out_v2\\make_layer_lsystem.report.txt
  --v1                 exactly the E3 test file: table R10\\LAYERS_R10.v1.tsv, Assets only, no models table, BAND = one
                       block, home C -> gfx\\out\\Assets\\XML\\Buildings\\CIV4PlotLSystem.xml (byte-identical to the E3 file,
                       reference copy in gfx\\ref_e3\\)

Reads (read only): <mod>\\Assets\\XML\\Buildings\\CIV4PlotLSystem.xml (the live plot-art file); the tables above;
  <mod>\\Assets\\XML\\Terrain\\CIV4ImprovementInfos.xml + Modules\\**\\*CIV4ImprovementInfos.xml (ArtDefineTag);
  <mod>\\Assets\\XML\\Art\\CIV4ArtDefines_Improvement.xml + Modules\\**\\*CIV4ArtDefines_Improvement.xml (NIF / KFM / fScale);
  in v2 also HZ\\staging\\G*\\Modules\\**\\ (the same two kinds of file).

What changes against the live file (every change is anchored and fails loudly):
  1. bEnableLogging stays / is set 0.
  2. Every PLOT_ROOT production: a complementary Type is taken out of its positive Improvement list (a production
     left without a positive entry is removed), and the generic production (NO_IMPROVEMENT,IMPROVEMENT_ALL,...) gets
     !IMPROVEMENT_X for each.  So a proxy that draws X expands ONLY X's own production (no centre leaf, no 12x12 grid).
  3. Per complementary Type one production at its home (one LSystem unit = about 15 world units, ENGINE_PROBE_RUN.md):
       NE ( 4, 4)  NW (-4, 4)   back corners, tall things (proven in the game)
       CN ( 0, 4)               compact, back middle square (version 1 "C")
       CW (-5, 0)  CE ( 5, 0)   compact and LOW (at most 30 high), west / east of the centre: x = 75 world units, so
                                a model up to 30 wide spans 60..90 from the centre - clear of the mine's heaps (live
                                Mine.nif: -65..55 east-west) and of the corner models (y 30..90) and the front band
                                (y -90..-30); a town's houses fill the whole grid, so nothing clears them
       BAND                     version 2: three pieces SW (-4,-4), S (0,-4), SE (4,-4), each its own leaf with its
                                own model, translate, rotation and scale (layer_models.tsv); the space collectors are
                                one piece S (their models are single floating objects, plan group B)
                                version 1: one block at S (0,-4)
     A leaf holds the Type's LIVE goal ArtRefs (all era / art-style variants, e.g. the windmill's two eras) or the
     rows of layer_models.tsv, else one ArtRef with the art define's NIF / KFM.
  4. Scale: OVERRIDE below (per home), else the model makers' row, else for a NEW Type (CONTENT_R10 status NEW) the
     art define's fScale (the stand-in's scale chosen by its batch), else DEFAULT_SCALE of the home.  Stand-ins for a
     BAND piece: the art define's model at STANDIN_PIECE x its fScale, three times.
The option-off case (these Types as PRIMARIES, drawn at their home instead of the centre) is accepted as cosmetic
(decision 12, risk 7).
  5. (2026-12-23, art overhaul; version 2 only)  gfx\\ground_fields.tsv: MAIN improvements whose model is a picture of the
     whole tile get an entry with two pieces, so that rivers and roads run across the picture (field_entry below).
Run:  python -I make_layer_lsystem.py [--v1] [--live=<file>] [--table=<tsv>] [--content=<tsv>|--no-content]
                                      [--models=<tsv>] [--fields=<tsv>|--no-fields] [--no-staging] [--out=<file>]
"""
import io, os, re, sys, glob
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
R10 = os.path.normpath(os.path.join(HERE, '..', '..'))
HZ = os.path.normpath(os.path.join(R10, '..', '..'))
MOD = os.path.normpath(os.path.join(HZ, '..'))
ASSETS = os.path.join(MOD, 'Assets')
STAGING = os.path.join(HZ, 'staging')

HOME = {'NE': (4, 4), 'NW': (-4, 4), 'CN': (0, 4), 'C': (0, 4), 'CW': (-5, 0), 'CE': (5, 0), 'BAND': (0, -4)}
PIECES = {'SW': (-4, -4), 'S': (0, -4), 'SE': (4, -4)}
DEFAULT_SCALE = {'NE': None, 'NW': 0.7, 'CN': 0.5, 'C': 0.5, 'CW': 0.5, 'CE': 0.5, 'BAND': 0.45}
# version 2 after the rc3_gfx2 pictures (decision 36): the Stone Watchtower at 0.7 was the tallest thing on a mine
# tile - a little lower sits better; the --v1 file keeps the E3 values
DEFAULT_SCALE_V2 = dict(DEFAULT_SCALE, NW=0.6)
STANDIN_PIECE = 0.35		# a stand-in model used three times in the band: 0.35 x its fScale (soltown.nif: 127 -> 44 wide)
SINGLE_PIECE = ('SPACE_SOLAR_ARRAY', 'SOLAR_CONCENTRATOR', 'HZ_MIRROR_SWARM')	# BAND Types with ONE model (plan B1-B3)
# Per-Type corrections, from the measured raw model bounds (ENGINE_MAP_GFX section C, values there are after the art
# define's fScale; raw = value / fScale).  (scale, translate or None, reason); a dict maps home -> translate.
# ALL TO BE SETTLED WITH PICTURES.
OVERRIDE = {
    'WOODEN_WATCHTOWER': (1.5, None, 'raw model 42 high: 1.5 = about the stone tower at 0.7 (64)'),
    'RADAR_TOWER': (0.45, None, 'raw dish row 143 wide: 0.45 = 64 wide (ENGINE_MAP_GFX C)'),
    'LISTENING_NODE': (0.45, None, 'its live Radar.nif at 0.45, as the Radar Tower (plan section 7)'),
    'RADIO_TOWER': (1.4, (-3.6, 5.1), 'raw 44 high, authored off-centre (SW): translate compensates'),
    'HZ_BROADCAST_MAST': (1.8, (-3.4, 5.4), 'LIVE RadioTower.nif at 1.8 (plan section 7), authored off-centre: translate compensates'),
    'GROUNDWATER_WELL': (0.8, {'C': (-3.3, 0.6), 'CN': (-3.3, 0.6), 'CW': (-8.3, -3.4)},
                         'OilWell.nif is authored in the NE corner (raw centre 63,64): translate to its home'),
    'HZ_PUMPJACK': (0.7, {'CE': (2.1, -3.0)}, 'stand-in OilWell.nif (authored in the NE corner) at its batch scale 0.7: translate to CE'),
    'WATERMILL': (0.6, (0.8, 3.8), 'PLACEHOLDER: live model (68 x 80, centre -21,5) shrunk into N'),
    'HYDRO_DAM': (0.35, (-0.6, 3.9), 'PLACEHOLDER: live model (147 wide, centre 26,5) shrunk into N'),
    'ARCHEOLOGICAL_SITE': (0.4, (0.0, 3.8), 'PLACEHOLDER: ForestPreserve.nif (plot-filling) shrunk into N'),
    'FOSSIL_DIG_SITE': (0.4, (0.0, 3.8), 'PLACEHOLDER: ForestPreserve.nif (plot-filling) shrunk into N'),
    'TIDAL_HARNESS': (0.5, (0.6, 3.7), 'PLACEHOLDER: Tidal.nif (106 x 107, centre -18,10) shrunk into N'),
    'HZ_TIDE_MILL': (0.6, (0.8, 3.8), 'PLACEHOLDER: its art define names WaterMill.nif, placed as the watermill'),
}
ATTR_MARGIN = 512		# decision 36: an attribute value may exceed the live file's longest by at most this
# version 2 corrections after the rc3_gfx2 pictures (decision 36 item 2b): towers about 0.85 of the E3 values, the
# Wooden Watchtower (it towered over the mine at 1.5) at 0.8; translates of the off-centre radio model recomputed
OVERRIDE_V2 = {
    'WOODEN_WATCHTOWER': (0.8, None, 'rc3 picture: at 1.5 it towered over the mine; 0.8 (decision 36)'),
    'RADAR_TOWER': (0.4, None, 'towers lowered after the rc3 pictures (stone 0.7 -> 0.6)'),
    'LISTENING_NODE': (0.4, None, 'its live Radar.nif, as the Radar Tower'),
    'RADIO_TOWER': (1.2, (-3.6, 5.0), 'lowered with the towers; off-centre model: translate recomputed for 1.2'),
    'HZ_BROADCAST_MAST': (1.5, (-3.5, 5.2), 'RadioTower.nif lowered with the towers (plan 1.8); translate for 1.5'),
}
PLACEHOLDER_HOMES = ('BAND',)	# version 1: every BAND Type is a placeholder (one shrunk live model)


def arg(name, default):
    for a in sys.argv[1:]:
        if a.startswith('--%s=' % name):
            return a.split('=', 1)[1]
    return default


def flag(name):
    return ('--' + name) in sys.argv[1:]


def blank_comments(t):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), t, flags=re.S)


def local(tag):
    return tag.split('}', 1)[-1]


def read_table(path):
    rows = []
    for line in io.open(path, encoding='latin-1'):
        if line.startswith('#') or not line.strip():
            continue
        p = line.rstrip('\r\n').split('\t')
        if p[0] == 'type':
            continue
        p += [''] * (8 - len(p))
        if p[2] == 'C':
            rows.append({'type': p[0], 'file': p[1], 'home': p[3], 'family': p[4], 'note': p[7], 'new': False})
    return rows


def read_content(path, have):
    """Complementary rows of CONTENT_R10.tsv not yet in the layer table (the new Types), in the file's order."""
    lines = [l.rstrip('\r\n').split('\t') for l in io.open(path, encoding='latin-1') if l.strip() and not l.startswith('#')]
    hdr = lines[0]
    out = []
    for p in lines[1:]:
        d = dict(zip(hdr, p))
        t = d.get('type', '').replace('IMPROVEMENT_', '')
        if d.get('layer') != 'C' or not t or t in have:
            continue
        out.append({'type': t, 'file': d.get('batch', ''), 'home': d.get('home', ''), 'family': d.get('family', ''),
                    'note': (d.get('model') or '').strip(), 'new': d.get('status', '').startswith('NEW')})
    return out


def read_models(path):
    """layer_models.tsv: type, piece (- | SW | S | SE), nif, kfm, scale, translate (x,y), rotate, era, source."""
    res = {}
    if not path or not os.path.isfile(path):
        return res
    for line in io.open(path, encoding='latin-1'):
        if line.startswith('#') or not line.strip():
            continue
        p = line.rstrip('\r\n').split('\t')
        if p[0] == 'type':
            continue
        p += ['-'] * (10 - len(p))
        t = p[0].replace('IMPROVEMENT_', '')
        res.setdefault((t, p[1] or '-'), []).append({'nif': p[2], 'kfm': p[3] if p[3] not in ('', '-') else '',
            'scale': p[4] if p[4] not in ('', '-') else None,
            'translate': tuple(float(x) for x in p[5].split(',')) if p[5] not in ('', '-') else None,
            'rotate': p[6] if p[6] not in ('', '-') else None,
            'era': p[7] if p[7] not in ('', '-') else None, 'source': p[8],
            'scalars': [x.strip() for x in p[9].split(',') if x.strip() and x.strip() != '-']})
    return res


def module_files(root, suffix):
    out = []
    for r, dirs, files in os.walk(root):
        dirs.sort()
        for f in sorted(files):
            if f.endswith(suffix):
                out.append(os.path.join(r, f))
    return out


def scan(paths, kind):
    """kind 'imp': Type -> ArtDefineTag; kind 'art': Type -> (NIF, KFM, fScale).  Later files win (load order)."""
    res = {}
    for p in paths:
        try:
            root = ET.parse(p).getroot()
        except Exception as e:
            print('cannot parse %s: %s' % (p, e))
            continue
        want = 'ImprovementInfo' if kind == 'imp' else 'ImprovementArtInfo'
        for el in root.iter():
            if local(el.tag) != want:
                continue
            d = dict((local(c.tag), (c.text or '').strip()) for c in el)
            t = d.get('Type')
            if not t:
                continue
            if kind == 'imp':
                if d.get('ArtDefineTag'):
                    res[t] = d['ArtDefineTag']
                else:
                    res.setdefault(t, None)
            else:
                # art files are FULL definitions (CvArtInfoAsset::copyNonDefaults is empty): the later one replaces the
                # earlier one entirely - an empty <KFM/> in a later file means "no KFM" (decision 40)
                res[t] = (d.get('NIF') or '', d.get('KFM') or '', d.get('fScale') or '', p)
    return res


def fmt(v):
    s = ('%.2f' % v).rstrip('0').rstrip('.')
    return s if s not in ('-0', '') else '0'


KFM_LOG = []		# (improvement type, ArtRef has a KFM line, model) for every ArtRef written (decision 40 rule)


def artref(t, nif, kfm, sc, era=None, scalars=None, apply_rotation=True):
    KFM_LOG.append((t, bool(kfm), nif))
    b = ['\t\t<ArtRef Name="goal:%s">' % t,
         '\t\t\t<Attribute Class="Improvement">%s</Attribute>' % t]
    if era:
        b.append('\t\t\t<Attribute Class="Era">%s</Attribute>' % era)
    b += ['\t\t\t<Attribute Class="Scalar">bIsPartOfImprovement:1</Attribute>',
          '\t\t\t<Attribute Class="Scalar">bApplyRotation:%d</Attribute>' % (apply_rotation and 1 or 0)]
    # extra scalars only when the models table asks (bForceGround / bZMode_Ground: flat ground decals only - never by default)
    b += ['\t\t\t<Attribute Class="Scalar">%s</Attribute>' % s for s in (scalars or [])]
    b.append('\t\t\t<Attribute Class="Scalar">NIF:%s</Attribute>' % nif)
    if kfm:
        b.append('\t\t\t<Attribute Class="Scalar">KFM:%s</Attribute>' % kfm)
    if sc is not None:
        b.append('\t\t\t<Scale>%s</Scale>' % fmt(float(sc)))
    b.append('\t\t</ArtRef>')
    return b


def extraref(name, nif, sc, era=None):
    # a NON-goal piece, written as the live farm's extras (Leaf_Farm_1x1 'art:IMPROVEMENT_FARM1/2'): NIF, bExtraGoalOnly:1,
    # Scale; no Improvement attribute and no KFM (1,055 of the live file's 1,061 art: refs have no KFM; the farm's art
    # define has one and its extras draw without)
    b = ['\t\t<ArtRef Name="art:%s">' % name,
         '\t\t\t<Attribute Class="Scalar">NIF:%s</Attribute>' % nif]
    if era:
        b.append('\t\t\t<Attribute Class="Era">%s</Attribute>' % era)
    b.append('\t\t\t<Attribute Class="Scalar">bExtraGoalOnly:1</Attribute>')
    if sc is not None:
        b.append('\t\t\t<Scale>%s</Scale>' % fmt(float(sc)))
    b.append('\t\t</ArtRef>')
    return b


def leaf(name, body, extra=False):
    if extra:	# as the live Leaf_Farm_1x1 (fPriorityBoost 1000, bNotBFS), but RegionTest 0NW like every leaf of ours
        return ['\t<LNode Name="%s">' % name, '\t\t<Width>4</Width>', '\t\t<Height>4</Height>',
                '\t\t<Attribute Class="Scalar">fPriorityBoost:1000.0</Attribute>', '\t\t<Attribute Class="RegionTest">0NW</Attribute>',
                '\t\t<Attribute Class="Scalar">bNotBFS:1</Attribute>'] + body + ['\t</LNode>']
    return ['\t<LNode Name="%s">' % name, '\t\t<Width>4</Width>', '\t\t<Height>4</Height>',
            '\t\t<Attribute Class="Scalar">bNotBFS:1</Attribute>', '\t\t<Attribute Class="RegionTest">0NW</Attribute>'] \
        + body + ['\t</LNode>']


FIELD_PIECE = ['bExtraGoalOnly:1', 'bZMode_Ground:1', 'bForceGround:1']


def read_fields(path):
    """ground_fields.tsv: type, model (folder and name under Art/Terrain/Horizons), scale."""
    rows = []
    for line in io.open(path, encoding='ascii'):
        if line.startswith('#') or not line.strip():
            continue
        p = line.rstrip('\r\n').split('\t')
        if p[0] != 'type':
            rows.append({'type': p[0], 'model': p[1], 'scale': p[2]})
    return rows


def field_entry(typ, model, sc):
    """An improvement that is a picture of the whole tile, in two pieces -> (leaf and node lines, production lines).
    The exe draws rivers and roads BEFORE the improvements: a ground picture inside the model hides them, at any height and
    with any render state (runs v2cal1, v2ord1, v2lay2 of 2026-12-23: also with szForceContourGeometry).  Only an art: piece
    with bForceGround:1 + bZMode_Ground:1 - the live farm's crops - is drawn before them (v2lay2 to v2lay4).  No szBatchGroup: it
    bends the piece over hills, and the painted shadows leave the trees and houses, which stand level.  So:
      PLOT_ROOT -> HzField_<T>_4x4 at the centre -> the goal leaf (<model>_top.nif = everything but the ground, szExtra names
      the picture) + the extra leaf (<model>_field.nif = the ground alone).
    art3d/fields.py makes both files from <model>.nif, which stays the art define's model (Civilopedia)."""
    t, nif = 'IMPROVEMENT_' + typ, 'Art/Terrain/Horizons/%s/%s' % (model, model)
    goal, ground, node = 'Leaf_HzField_%s_4x4' % typ, 'Leaf_HzField_%s_GROUND_4x4' % typ, 'HzField_%s_4x4' % typ
    a = leaf(goal, artref(t, nif + '_top.nif', '', sc, scalars=['szExtra:art:%s_FIELD' % typ], apply_rotation=False))
    a += leaf(ground, ['\t\t<ArtRef Name="art:%s_FIELD">' % typ] +
              ['\t\t\t<Attribute Class="Scalar">%s</Attribute>' % s for s in ['NIF:%s_field.nif' % nif] + FIELD_PIECE] +
              ['\t\t\t<Scale>%s</Scale>' % fmt(float(sc)), '\t\t</ArtRef>'], extra=True)
    a += ['\t<LNode Name="%s">' % node, '\t\t<Width>4</Width>', '\t\t<Height>4</Height>', '\t</LNode>']
    b = ['\t<LProduction From="PLOT_ROOT" Name="HzFieldProd_%s">' % typ, '\t\t<Attribute Class="Improvement">%s</Attribute>' % t,
         '\t\t<Attribute Class="Scalar">bNotBFS:1</Attribute>', '\t\t<To Name="%s">' % node, '\t\t\t<Translate>0,0</Translate>',
         '\t\t</To>', '\t</LProduction>',
         '\t<LProduction From="%s">' % node, '\t\t<Attribute Class="Scalar">bNotBFS:1</Attribute>',
         '\t\t<To Name="%s"/>' % goal, '\t\t<To Name="%s"/>' % ground, '\t</LProduction>']
    return a, b


def main():
    v1 = flag('v1')
    live = arg('live', os.path.join(ASSETS, 'XML', 'Buildings', 'CIV4PlotLSystem.xml'))
    table = arg('table', os.path.join(R10, 'LAYERS_R10.v1.tsv' if v1 else 'LAYERS_R10.tsv'))
    content = None if (v1 or flag('no-content')) else arg('content', os.path.join(R10, 'CONTENT_R10.tsv'))
    models = {} if v1 else read_models(arg('models', os.path.join(HERE, 'layer_models.tsv')))
    staging = not (v1 or flag('no-staging'))
    out = arg('out', os.path.join(HERE, 'out' if v1 else 'out_v2', 'Assets', 'XML', 'Buildings', 'CIV4PlotLSystem.xml'))

    rows = read_table(table)
    if content:
        rows += read_content(content, set(r['type'] for r in rows))
    imp_files = [os.path.join(ASSETS, 'XML', 'Terrain', 'CIV4ImprovementInfos.xml')] + module_files(os.path.join(ASSETS, 'Modules'), 'CIV4ImprovementInfos.xml')
    art_files = [os.path.join(ASSETS, 'XML', 'Art', 'CIV4ArtDefines_Improvement.xml')] + module_files(os.path.join(ASSETS, 'Modules'), 'CIV4ArtDefines_Improvement.xml')
    if staging:
        for d in sorted(glob.glob(os.path.join(STAGING, 'G*'))):
            imp_files += module_files(os.path.join(d, 'Modules'), 'CIV4ImprovementInfos.xml')
            art_files += module_files(os.path.join(d, 'Modules'), 'CIV4ArtDefines_Improvement.xml')
    imps = scan(imp_files, 'imp')
    arts = scan(art_files, 'art')
    report = []
    # a Type that no loaded or staged file defines cannot be named in the plot-art file (the LSystem resolves the names)
    skipped = [r for r in rows if 'IMPROVEMENT_' + r['type'] not in imps]
    rows = [r for r in rows if 'IMPROVEMENT_' + r['type'] in imps]
    for r in skipped:
        report.append('SKIPPED %s (batch %s): no ImprovementInfo in Assets%s - not staged yet' % (r['type'], r['file'], staging and ' or staging' or ''))
    comp = ['IMPROVEMENT_' + r['type'] for r in rows]

    raw = io.open(live, encoding='latin-1', newline='').read()
    if 'Leaf_HzLayer_' in raw or 'HzLayerProd_' in raw:
        # the Assets file may be a staged / installed GENERATED file: generating on top of it doubles every production
        raise SystemExit('REFUSED: %s is already a generated plot-art file - pass --live=<the ORIGINAL file> (sha1 17fde5f0... in engine\\probe\\run\\backup)' % live)
    nl = '\r\n' if '\r\n' in raw else '\n'
    # 1. logging off
    n_on = raw.count('<Attribute Class="Scalar">bEnableLogging:1</Attribute>')
    n_off = raw.count('<Attribute Class="Scalar">bEnableLogging:0</Attribute>')
    if n_on + n_off != 1:
        raise SystemExit('bEnableLogging attribute found %d times' % (n_on + n_off))
    raw = raw.replace('bEnableLogging:1', 'bEnableLogging:0')

    # live goal ArtRefs per Type (comment-blanked search, raw text copied)
    bl = blank_comments(raw)
    goal = {}
    for m in re.finditer(r'<ArtRef Name="goal:(IMPROVEMENT_[A-Z0-9_]+)">.*?</ArtRef>', bl, re.S):
        # an ArtRef placed only as an szExtra / in goal-seek mode (the live watermill's bExtraGoalOnly:1) is not taken:
        # in a leaf of its own it might never be placed; the art define's model is used instead
        if m.group(1) in comp and 'GoalOnly:1' not in m.group(0):
            goal.setdefault(m.group(1), []).append(raw[m.start():m.end()])

    # 2. PLOT_ROOT productions (edited back to front so offsets stay valid)
    prods = list(re.finditer(r'[ \t]*<LProduction From="PLOT_ROOT"[^>]*>.*?</LProduction>[ \t]*\r?\n', bl, re.S))
    generic = 0
    edits = []
    for m in prods:
        block = raw[m.start():m.end()]
        am = re.search(r'(<Attribute Class="Improvement">)([^<]*)(</Attribute>)', block)
        if not am:
            continue
        items = [x.strip() for x in am.group(2).split(',') if x.strip()]
        if 'IMPROVEMENT_ALL' in items:
            generic += 1
            # --generic-budget=N (chars): add exclusions only while the attribute text stays at most N long.
            # DEFAULT 0 = none: the live text untouched (decision 36: the RC3 file's 59-item / 1,627-char list killed the
            # exe's reader; variant V1 = this default loads and draws).  'all' = every Type excluded (test only).
            budget = arg('generic-budget', '0')
            if budget == 'all':
                budget = None
            new = list(items)
            for c in comp:
                if '!' + c in new:
                    continue
                if budget is not None and len(','.join(new + ['!' + c])) > int(budget):
                    continue
                new.append('!' + c)
            removed = []
        else:
            new = [x for x in items if x not in comp]
            removed = [x for x in items if x in comp]
            if not removed:
                continue
        name = re.search(r'Name="([^"]*)"', block[:200])
        name = name.group(1) if name else '(unnamed)'
        if 'IMPROVEMENT_ALL' not in items and not [x for x in new if not x.startswith('!')]:
            edits.append((m.start(), m.end(), ''))
            report.append('production %s removed (only complementary Types: %s)' % (name, ','.join(removed)))
        else:
            nb = block[:am.start(2)] + ','.join(new) + block[am.end(2):]
            edits.append((m.start(), m.end(), nb))
            if removed:
                report.append('production %s: complementary Types taken out: %s' % (name, ','.join(removed)))
            else:
                report.append('generic production: %d complementary Types excluded (attribute %d chars, %d items)' % (len(new) - len(items), len(','.join(new)), len(new)))
    if generic != 1:
        raise SystemExit('generic PLOT_ROOT production (IMPROVEMENT_ALL) found %d times' % generic)
    for s, e, txt in reversed(edits):
        raw = raw[:s] + txt + raw[e:]

    # 2b. decision 40: art-define overrides.  A LIVE type (not NEW in CONTENT_R10) that gets a static model (no KFM) from
    # layer_models.tsv must have an art define with the same model and NO KFM, else the exe crashes drawing it
    # (exe+0x545cc7: it builds the animation object from the ArtRef because the art define says "animated").  The
    # list is written to artdefine_overrides.tsv; r10-tools apply it to the art defines at install.
    overrides = {}		# art define tag -> {'types': [...], 'nif': ...}
    errors = []
    if not v1:
        for r in rows:
            t = 'IMPROVEMENT_' + r['type']
            ms = models.get((r['type'], '-'))
            if r['new'] or not ms or [m for m in ms if m['kfm']]:
                continue
            nifs = sorted(set(m['nif'] for m in ms))
            tag = imps.get(t)
            if tag and tag.startswith('ART_DEF_IMPROVEMENT_HZ_'):
                continue		# a Horizons art define: its batch writes it (the KFM rule still checks it)
            if len(nifs) != 1:
                errors.append('%s: %d different static models in layer_models.tsv (%s) - one art define holds one model' % (t, len(nifs), ', '.join(nifs)))
                continue
            if not tag:
                errors.append('%s: no ArtDefineTag' % t)
                continue
            o = overrides.setdefault(tag, {'types': [], 'nif': nifs[0]})
            if o['nif'] != nifs[0]:
                errors.append('art define %s is shared by %s with different models (%s / %s)' % (tag, ', '.join(o['types'] + [t]), o['nif'], nifs[0]))
            o['types'].append(t)

    # 3. leaves + productions
    if v1:
        lines = ['\t<!-- Horizons round 10 "Strata" (rebuilt8, E3): complementary improvements at their homes. GENERATED by',
                 '\t     HorizonsDev/content/r10/engine/gfx/make_layer_lsystem.py from LAYERS_R10.tsv - do not edit. -->']
    else:
        lines = ['\t<!-- Horizons round 10 "Strata": complementary improvements at their homes (layer table v2). GENERATED by',
                 '\t     HorizonsDev/content/r10/engine/gfx/make_layer_lsystem.py from LAYERS_R10.tsv, CONTENT_R10.tsv and',
                 '\t     layer_models.tsv - do not edit. -->']
    plines = []
    report.append('')
    report.append('type\thome\ttranslate\tscale\tart\tplaceholder\tnote')
    for r in rows:
        t = 'IMPROVEMENT_' + r['type']
        home = r['home']
        if home not in HOME:
            raise SystemExit('%s: unknown home %r' % (t, home))
        tag = imps.get(t)
        art = arts.get(tag or '', None)
        tr = HOME[home]
        why = ''
        ov = OVERRIDE.get(r['type'])
        if not v1 and r['type'] in OVERRIDE_V2:
            ov = OVERRIDE_V2[r['type']]
        if ov:
            sc, tr2, why = ov
            if isinstance(tr2, dict):
                tr2 = tr2.get(home)
            if tr2 is not None:
                tr = tr2
        elif r['new'] and art and art[2]:
            sc = float(art[2])
            why = 'NEW Type: stand-in %s at its batch scale %s' % (art[0], art[2])
        else:
            sc = (v1 and DEFAULT_SCALE or DEFAULT_SCALE_V2)[home]

        # a BAND Type with a piece-"-" row is drawn by ONE merged model in tile coordinates (decision: rc3_gfx7 drew one
        # of three piece leaves per tile - every piece leaf held a goal ArtRef of the Type, and the builder places the
        # goal once); otherwise the three-piece mechanism below stays
        if home == 'BAND' and not v1 and not models.get((r['type'], '-')) and arg('band-prods', 'extra') == 'extra':
            # THE LIVE MULTI-MODEL CONSTRUCT (decision after rc3_gfx7: three leaves each with a goal ArtRef drew one piece -
            # the goal art of a Type is placed once).  Copied from the live farm (CIV4PlotLSystem.xml: production
            # From="Farm_4x4" 16126-16143 -> Leaf_Farm_4x4 with the goal ArtRef carrying szExtra:art:IMPROVEMENT_FARM1/2
            # (13844-13851) + Leaf_Farm_1x1 at five offsets holding the art: ArtRefs with bExtraGoalOnly:1 (11839 ff.)):
            #   PLOT_ROOT -> HzBand_<T>_4x4 at the S home; HzBand_<T>_4x4 -> the goal leaf (S piece, szExtra names the
            #   two others) + the SW / SE extra leaves at -4,0 / 4,0 from it.  Our intermediate node is DEFINED (the
            #   live Farm_4x4 is used without an LNode entry; Node_4x4 shows the plain form).
            names = r['type'] in SINGLE_PIECE and ['S'] or ['SW', 'S', 'SE']
            srcs = []
            pieces = {}
            for pc in names:
                rowsm = models.get((r['type'], pc))
                if rowsm:
                    pieces[pc] = (rowsm, rowsm[0]['translate'] or PIECES[pc], rowsm[0]['rotate'])
                    srcs.append('%s %s' % (pc, rowsm[0]['nif']))
                else:
                    if not art or not art[0]:
                        raise SystemExit('%s: no art (ArtDefineTag %s)' % (t, tag))
                    psc = (r['type'] in SINGLE_PIECE) and sc or round(STANDIN_PIECE * float(art[2] or 1.0), 3)
                    pieces[pc] = ([{'nif': art[0], 'kfm': art[1], 'scale': psc, 'era': None, 'scalars': []}], PIECES[pc], None)
                    srcs.append('%s stand-in x%s' % (pc, fmt(psc)))
            others = [pc for pc in names if pc != 'S']
            xnames = dict((pc, 'HZ_%s_BAND_%s' % (r['type'][3:] if r['type'].startswith('HZ_') else r['type'], pc)) for pc in others)
            gbody = []
            for m in pieces['S'][0]:
                gbody += artref(t, m['nif'], m['kfm'], m['scale'], m['era'],
                                list(m['scalars']) + ['szExtra:art:%s' % xnames[pc] for pc in others])
            gname = 'Leaf_HzLayer_%s_4x4' % r['type']
            lines += leaf(gname, gbody)
            str_ = pieces['S'][1]
            sub = []
            for pc in others:
                xbody = []
                for m in pieces[pc][0]:
                    xbody += extraref(xnames[pc], m['nif'], m['scale'], m['era'])
                xl = 'Leaf_HzLayer_%s_%s_4x4' % (r['type'], pc)
                lines += leaf(xl, xbody, extra=True)
                rel = (pieces[pc][1][0] - str_[0], pieces[pc][1][1] - str_[1])
                sub += ['\t\t<To Name="%s">' % xl, '\t\t\t<Translate>%s,%s</Translate>' % (fmt(rel[0]), fmt(rel[1]))]
                if pieces[pc][2]:
                    sub.append('\t\t\t<Rotate>%s</Rotate>' % pieces[pc][2])
                sub.append('\t\t</To>')
            if others:
                node = 'HzBand_%s_4x4' % r['type']
                lines += ['\t<LNode Name="%s">' % node, '\t\t<Width>4</Width>', '\t\t<Height>4</Height>', '\t</LNode>']
                plines += ['\t<LProduction From="PLOT_ROOT" Name="HzLayerProd_%s">' % r['type'],
                           '\t\t<Attribute Class="Improvement">%s</Attribute>' % t,
                           '\t\t<Attribute Class="Scalar">bNotBFS:1</Attribute>',
                           '\t\t<To Name="%s">' % node, '\t\t\t<Translate>%s,%s</Translate>' % (fmt(str_[0]), fmt(str_[1])), '\t\t</To>',
                           '\t</LProduction>',
                           '\t<LProduction From="%s">' % node,
                           '\t\t<Attribute Class="Scalar">bNotBFS:1</Attribute>',
                           '\t\t<To Name="%s"/>' % gname] + sub + ['\t</LProduction>']
            else:
                plines += ['\t<LProduction From="PLOT_ROOT" Name="HzLayerProd_%s">' % r['type'],
                           '\t\t<Attribute Class="Improvement">%s</Attribute>' % t,
                           '\t\t<Attribute Class="Scalar">bNotBFS:1</Attribute>',
                           '\t\t<To Name="%s">' % gname, '\t\t\t<Translate>%s,%s</Translate>' % (fmt(str_[0]), fmt(str_[1])), '\t\t</To>',
                           '\t</LProduction>']
            ready = len([s for s in srcs if 'stand-in' not in s])
            report.append('%s\t%s\t%s\t%s\t%s\t%s\t%s' % (r['type'], home, ' '.join(names) + (others and ' (goal S + szExtra)' or ''), '-',
                          '; '.join(srcs), ready < len(names) and 'PLACEHOLDER (%d of %d pieces stand-in)' % (len(names) - ready, len(names)) or '',
                          why or r['note']))
            continue
        if home == 'BAND' and not v1 and not models.get((r['type'], '-')):
            # OLD FORMS, test only (--band-prods=three|one|same-name): three pieces, each its own leaf with a goal ArtRef
            names = r['type'] in SINGLE_PIECE and ['S'] or ['SW', 'S', 'SE']
            tos = []
            srcs = []
            for pc in names:
                rowsm = models.get((r['type'], pc))
                if rowsm:
                    body = []
                    for m in rowsm:
                        body += artref(t, m['nif'], m['kfm'], m['scale'], m['era'], m['scalars'])
                    ptr = rowsm[0]['translate'] or PIECES[pc]
                    rot = rowsm[0]['rotate']
                    srcs.append('%s %s' % (pc, rowsm[0]['nif']))
                else:
                    if not art or not art[0]:
                        raise SystemExit('%s: no art (ArtDefineTag %s)' % (t, tag))
                    psc = (r['type'] in SINGLE_PIECE) and sc or round(STANDIN_PIECE * float(art[2] or 1.0), 3)
                    body = artref(t, art[0], art[1], psc)
                    ptr, rot = PIECES[pc], None
                    srcs.append('%s stand-in x%s' % (pc, fmt(psc)))
                lname = 'Leaf_HzLayer_%s_%s_4x4' % (r['type'], pc)
                lines += leaf(lname, body)
                to = ['\t\t<To Name="%s">' % lname, '\t\t\t<Translate>%s,%s</Translate>' % (fmt(ptr[0]), fmt(ptr[1]))]
                if rot:
                    to.append('\t\t\t<Rotate>%s</Rotate>' % rot)
                mode = arg('band-prods', 'three')
                if mode == 'one':
                    tos += to + ['\t\t</To>']		# --band-prods=one: one production, three To nodes (fewer PLOT_ROOT productions)
                else:
                    # one production per piece with its OWN name (default).  Decision 36 / the rc3_gfx2 pictures: three
                    # productions with the SAME name drew ONE piece (the S piece, site h) - same-named productions are
                    # alternatives, one of them is expanded (that is what the live WaterWorkedProd's five offsets are:
                    # one boat at one of five places).  Productions with different names all expand (every proxy drew
                    # beside the generic production).  --band-prods=same-name writes the old (rc3) form.
                    pname = mode == 'same-name' and 'HzLayerProd_%s' % r['type'] or 'HzLayerProd_%s_%s' % (r['type'], pc)
                    plines += ['\t<LProduction From="PLOT_ROOT" Name="%s">' % pname,
                               '\t\t<Attribute Class="Improvement">%s</Attribute>' % t,
                               '\t\t<Attribute Class="Scalar">bNotBFS:1</Attribute>'] + to + ['\t\t</To>', '\t</LProduction>']
            if tos:
                plines += ['\t<LProduction From="PLOT_ROOT" Name="HzLayerProd_%s">' % r['type'],
                           '\t\t<Attribute Class="Improvement">%s</Attribute>' % t,
                           '\t\t<Attribute Class="Scalar">bNotBFS:1</Attribute>'] + tos + ['\t</LProduction>']
            ready = len([s for s in srcs if 'stand-in' not in s])
            report.append('%s\t%s\t%s\t%s\t%s\t%s\t%s' % (r['type'], home, ' '.join(names), '-', '; '.join(srcs),
                          ready < len(names) and 'PLACEHOLDER (%d of %d pieces stand-in)' % (len(names) - ready, len(names)) or '',
                          why or r['note']))
            continue

        rowsm = models.get((r['type'], '-'))
        refs = goal.get(t, [])
        placeholder = (v1 and home in PLACEHOLDER_HOMES) or why.startswith('PLACEHOLDER') or why.startswith('NEW Type: stand-in')
        if rowsm:
            body = []
            for m in rowsm:
                # the band model must never turn (it would leave the front row and hit the corner homes): bApplyRotation:0,
                # as 17 ArtRefs of the live file write it; the production has no <Rotate>, so the cumulative rotation is 0
                body += artref(t, m['nif'], m['kfm'], m['scale'], m['era'], m['scalars'], apply_rotation=(home != 'BAND'))
            if rowsm[0]['translate']:
                tr = rowsm[0]['translate']
            src = 'models table: %s' % rowsm[0]['nif']
            sc = rowsm[0]['scale'] is not None and float(rowsm[0]['scale']) or None
            why = 'model: %s' % rowsm[0]['source']
            placeholder = False
            rot = rowsm[0]['rotate']
        elif refs:
            src = 'live ArtRefs x%d' % len(refs)
            body = []
            rot = None
            for ref in refs:
                ref = re.sub(r'<Attribute Class="Improvement">[^<]*</Attribute>',
                             '<Attribute Class="Improvement">%s</Attribute>' % t, ref, count=1)
                ref = re.sub(r'\s*<Attribute Class="Bonus">[^<]*</Attribute>', '', ref)
                if 'bIsPartOfImprovement:1' not in ref:
                    ref = ref.replace('</ArtRef>', '\t<Attribute Class="Scalar">bIsPartOfImprovement:1</Attribute>' + nl + '\t\t</ArtRef>')
                if sc is not None and '<Scale>' not in ref:
                    ref = re.sub(r'(\r?\n)(\s*)</ArtRef>$', r'\1\2\t<Scale>%s</Scale>\1\2</ArtRef>' % fmt(sc), ref)
                body.append('\t\t' + ref.strip())
                KFM_LOG.append((t, 'KFM:' in ref, 'live ArtRef'))
        else:
            if not art or not art[0]:
                raise SystemExit('%s: no art (ArtDefineTag %s)' % (t, tag))
            src = 'art define %s: %s' % (tag, art[0])
            body = artref(t, art[0], art[1], sc)
            rot = None
        lname = 'Leaf_HzLayer_%s_4x4' % r['type']
        lines += leaf(lname, body)
        to = ['\t\t<To Name="%s">' % lname, '\t\t\t<Translate>%s,%s</Translate>' % (fmt(tr[0]), fmt(tr[1]))]
        if rot:
            to.append('\t\t\t<Rotate>%s</Rotate>' % rot)
        plines += ['\t<LProduction From="PLOT_ROOT" Name="HzLayerProd_%s">' % r['type'],
                   '\t\t<Attribute Class="Improvement">%s</Attribute>' % t,
                   '\t\t<Attribute Class="Scalar">bNotBFS:1</Attribute>'] + to + ['\t\t</To>', '\t</LProduction>']
        report.append('%s\t%s\t%s,%s\t%s\t%s\t%s\t%s' % (r['type'], home, fmt(tr[0]), fmt(tr[1]),
                      sc is None and '-' or fmt(sc), src, placeholder and 'PLACEHOLDER' or '', why or r['note']))
    # 5. main improvements that are a picture of the whole tile
    fields = [] if (v1 or flag('no-fields')) else read_fields(arg('fields', os.path.join(HERE, 'ground_fields.tsv')))
    if fields:
        report += ['', 'improvements that are a picture of the whole tile (ground_fields.tsv): model without ground + ground piece']
        lines += ['\t<!-- Horizons, art overhaul (December 2026): improvements that are a picture of the whole tile, in two pieces:',
                  '\t     the picture is laid under rivers and roads. From ground_fields.tsv - do not edit. -->']
    for r in fields:
        t = 'IMPROVEMENT_' + r['type']
        nif = 'Art/Terrain/Horizons/%s/%s.nif' % (r['model'], r['model'])
        art = arts.get(imps.get(t) or '', ('', '', '', ''))
        if t in comp or art[0].replace('\\', '/').lower() != nif.lower() or art[1] or float(art[2] or 0) != 1.0:
            raise SystemExit('ground_fields.tsv, %s: must be a main improvement whose art define is %s, without KFM, fScale 1 '
                             '(it is %s) - nothing written' % (r['type'], nif, art[:3]))
        a, b = field_entry(r['type'], r['model'], r['scale'])
        lines += a
        plines += b
        report.append('%s\t%s\tscale %s' % (r['type'], r['model'], r['scale']))
    if raw.count('</LSystemInfos>') != 1:
        raise SystemExit('</LSystemInfos> not found once')
    raw = raw.replace('</LSystemInfos>', nl.join(lines + plines) + nl + '</LSystemInfos>')

    ET.fromstring(raw.encode('latin-1'))		# well-formed or exception
    # decision 40 RULE: an ArtRef has a KFM if and only if the improvement's art define (after the overrides) has one
    overridden = {}
    for tag, o in overrides.items():
        for x in o['types']:
            overridden[x] = tag
    warn = {}
    for typ, has, model in KFM_LOG:
        tag = imps.get(typ)
        art = arts.get(tag or '', None)
        adk = bool(art and art[1]) and typ not in overridden
        if not has and adk:
            errors.append('%s: ArtRef %s has NO KFM, its art define %s has %s (%s) - the exe crashes drawing it'
                          % (typ, model, tag, art[1], art[3]))
        elif has and not adk:
            warn.setdefault(typ, []).append(model)
    if errors:
        raise SystemExit('REFUSED (decision 40, KFM rule / overrides): ' + '; '.join(errors) + ' - nothing written')
    report.append('')
    report.append('KFM rule (decision 40): %d ArtRefs checked, 0 errors; ArtRef with KFM on an art define without: %s'
                  % (len(KFM_LOG), ', '.join('%s (%s)' % (k, ', '.join(v)) for k, v in sorted(warn.items())) or 'none'))
    for k, v in sorted(warn.items()):
        print('WARNING %s: ArtRef with a KFM, art define without (%s)' % (k, ', '.join(v)))
    if not v1:
        ovp = arg('overrides', os.path.join(HERE, 'artdefine_overrides.tsv'))
        ol = ['# Round 10 "Strata", decision 40: art-define overrides for the LIVE improvements that get a static model from',
              '# layer_models.tsv.  GENERATED by make_layer_lsystem.py with the plot-art file - do not edit.  r10-tools apply',
              '# these lines to the art defines at install (NIF = the model, no KFM, fScale 1) and take them back at removal.',
              '# Columns: art_define_type, improvement types (comma), nif, kfm ("-" = none), fscale',
              'art_define_type\timprovement_types\tnif\tkfm\tfscale']
        for tag in sorted(overrides):
            o = overrides[tag]
            ol.append('%s\t%s\t%s\t-\t1' % (tag, ','.join(o['types']), o['nif']))
        if not os.path.isdir(os.path.dirname(ovp)):
            os.makedirs(os.path.dirname(ovp))
        io.open(ovp, 'w', encoding='ascii', newline='\n').write('\n'.join(ol) + '\n')
        report.append('art-define overrides: %d (%s) -> %s' % (len(overrides), ', '.join(sorted(overrides)), ovp))
    # HARD CHECK (decision 36): the exe's plot-art reader dies on an over-long attribute value (silently, while reading).
    # No Attribute value may be longer than the live file's longest + ATTR_MARGIN.  --allow-long-attributes: test only.
    def longest(text):
        return max(len(v) for v in re.findall(r'<Attribute Class="[^"]*">([^<]*)</Attribute>', blank_comments(text)))
    lim = longest(io.open(live, encoding='latin-1').read()) + ATTR_MARGIN
    got = longest(raw)
    if got > lim and not flag('allow-long-attributes'):
        raise SystemExit('REFUSED: an Attribute value of %d characters (limit %d = the longest in the live file + %d); nothing written' % (got, lim, ATTR_MARGIN))
    report.append('')
    report.append('longest Attribute value %d characters (limit %d)' % (got, lim))
    if not os.path.isdir(os.path.dirname(out)):
        os.makedirs(os.path.dirname(out))
    io.open(out, 'w', encoding='latin-1', newline='').write(raw)
    rep = arg('report', os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(out)))), 'make_layer_lsystem.report.txt'))
    head = ['source %s' % live, 'table %s (%d complementary Types)' % (table, len(rows)), 'out %s (%d bytes, well-formed)' % (out, len(raw)), '']
    if not v1:
        head[1] = 'table %s + %s + models %s, staging %s (%d complementary Types drawn, %d skipped)' % (
            table, content or '-', arg('models', os.path.join(HERE, 'layer_models.tsv')), staging and STAGING or 'off', len(rows), len(skipped))
    io.open(rep, 'w', encoding='ascii', newline='\n').write('\n'.join(head + report) + '\n')
    print('wrote %s (%d bytes) and %s' % (out, len(raw), rep))
    print('\n'.join(report))


if __name__ == '__main__':
    main()
