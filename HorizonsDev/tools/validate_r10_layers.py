# -*- coding: ascii -*-
"""Round 10 "Strata": the four validator checks of CONTENT_PLAN_R10.md section 10, on staged batches. READ-ONLY.

    python -I validate_r10_layers.py [staging dirs ...]      default: HZ\\staging\\GX GS GL GW GO (missing ones are skipped)
    python -I validate_r10_layers.py --pairs ...             also print every legal same-home pair with its places

Model: the live improvements and builds (core XML + every loaded module, in module load order, read with
R10\\engine\\core2\\make_layer_merge.py's readers), then the staged files of the given batches in the order the
Horizons folder would load them (file names sorted as NTFS does), with the loader's rules: a known Type with
bForceOverwrite replaces the entry, otherwise a sparse entry MERGES (a given value wins, an absent one keeps the old;
LandUseMarks / RefusedLandUseMarks are united, bSecondaryLayer is kept once set: rebuilt8's copyNonDefaults).
Homes and families come from LAYERS_R10.tsv (live Types) and CONTENT_R10.tsv (new Types).

Checks (ERROR fails the run, exit 1; WARN / INFO are for a reader):
  C1  a complementary Type's upgrade / pillage / alternative-upgrade target exists and is complementary   ERROR
  C2  same-home pairs: two complementary Types of DIFFERENT families with the same home that no land-use mark
      keeps apart and whose places overlap (same terrain, or a wildcard: any-hills, feature-, bonus-, water-made
      validity) are LEGAL pairs; each is compared with the list plan section 2 accepts                      WARN / INFO
  C3  every LandUseMark carried or refused is one of the 16 DLL marks (decision 14), only inside the two lists ERROR
  C4  a build of a NEW improvement removes a feature (FeatureStructs bRemove 1) only where CONTENT_R10.tsv's
      build_extra says it does; and one the table says removes features does remove some                  ERROR / WARN
plus, cheap and useful: every staged file is well-formed (ERROR); every TECH_ / TERRAIN_ / FEATURE_ / BONUS_ /
IMPROVEMENT_ / BUILD_ / UNIT_ / ROUTE_ / PROPERTY_ name a staged file uses exists live or staged (ERROR); every
TXT_KEY_ a staged improvement / build names has a text live or staged (WARN); the derived families against the
tables' family column (WARN).
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
# moved into HZ/tools by r10-tools (2026-11-17) from content/r10/stage4/r10-wr-xs/validate_r10.py (kept there as it
# was); only these paths and the usage lines differ: the folder of this file is HZ/tools
HZ = os.path.dirname(HERE)
R10 = os.path.join(HZ, 'content', 'r10')
sys.path.insert(0, os.path.join(R10, 'engine', 'core2'))
import make_layer_merge as M  # noqa: E402

ASSETS = M.ASSETS
MARKS = set(M.MARKS)
LAYERS = os.path.join(R10, 'LAYERS_R10.tsv')
CONTENT = os.path.join(R10, 'CONTENT_R10.tsv')
DEFAULT = ['GX', 'GS', 'GL', 'GW', 'GO']
# plan section 2, "Legal pairs that share a home (all uncommon; accepted)", by family
ACCEPTED = {frozenset(p) for p in [('lookout', 'broadcast'), ('lookout', 'airwind'), ('inn', 'airwind'),
                                   ('waterpower', 'shrine'), ('apiary', 'prospect'), ('qanat', 'pivot'),
                                   ('qanat', 'well')]}

errors, warns, infos = [], [], []
# round 11 (tools-B 2026-11-28): --r11 (passed by tools/validate_r11.py part B) - C4 leaves new improvements of non-G
# batches to round 11 (INFO), the reference check knows the round-11 technologies. Without it: round 10's behaviour.
R11 = '--r11' in sys.argv


def err(s):
    errors.append(s)


def warn(s):
    warns.append(s)


def info(s):
    infos.append(s)


# ------------------------------------------------------------------------------------------------ reading
def parse(raw, where):
    try:
        t = re.sub(r'\s(?:xmlns(?::\w+)?|xsi:\w+)="[^"]*"', '', M.blank_comments(raw))
        t = re.sub(r'^\s*<\?xml[^>]*\?>', '', t)
        return ET.fromstring(t)
    except ET.ParseError as e:
        err('XML %s: %s' % (where, e))
        return None


def txt(el, tag):
    x = el.find(tag)
    return x.text.strip() if x is not None and x.text and x.text.strip() else None


def imp_fields(el):
    f = {}
    for t in ('ImprovementUpgrade', 'ImprovementPillage', 'PrereqTech'):
        f[t] = txt(el, t)
    for t in ('bSecondaryLayer', 'bForceOverwrite', 'bHillsMakesValid', 'bPeakMakesValid', 'bPeakImprovement',
              'bRequiresFlatlands', 'bWaterImprovement', 'bFreshWaterMakesValid', 'bRiverSideMakesValid',
              'bExtraterresial'):
        f[t] = txt(el, t) == '1'
    f['alt'] = [x.text.strip() for x in el.findall('AlternativeImprovementUpgradeTypes/ImprovementType')]
    f['carries'] = set(x.text.strip() for x in el.findall('LandUseMarks/LandUseMark') if x.text)
    f['refuses'] = set(x.text.strip() for x in el.findall('RefusedLandUseMarks/LandUseMark') if x.text)
    f['terrains'] = set(x.find('TerrainType').text.strip() for x in el.findall('TerrainMakesValids/TerrainMakesValid')
                        if x.find('TerrainType') is not None and txt(x, 'bMakesValid') == '1')
    f['features'] = set(x.find('FeatureType').text.strip() for x in el.findall('FeatureMakesValids/FeatureMakesValid')
                        if x.find('FeatureType') is not None and txt(x, 'bMakesValid') == '1')
    f['bonus'] = set(x.find('BonusType').text.strip() for x in el.findall('BonusTypeStructs/BonusTypeStruct')
                     if x.find('BonusType') is not None and txt(x, 'bBonusMakesValid') == '1')
    return f


LISTS = ('alt', 'terrains', 'features', 'bonus')


def merge(old, new):
    if new['bForceOverwrite'] or old is None:
        return dict(new)
    out = dict(old)
    for k, v in new.items():
        if k in ('carries', 'refuses'):
            out[k] = old[k] | v
        elif k in LISTS:
            if v:
                out[k] = v
        elif isinstance(v, bool):
            out[k] = old[k] or v
        elif v is not None:
            out[k] = v
    return out


def staged_files(dirs, suffix):
    out = []
    for d in dirs:
        base = os.path.join(d, 'Modules', 'Horizons')
        if os.path.isdir(base):
            out += [os.path.join(base, f) for f in os.listdir(base) if f.lower().endswith(suffix.lower())]
    return sorted(out, key=lambda p: os.path.basename(p).upper())


def table(path, key, prefix=''):
    out = {}
    lines = [l for l in io.open(path, encoding='utf-8').read().splitlines() if l.strip() and not l.startswith('#')]
    head = lines[0].split('\t')
    for l in lines[1:]:
        c = dict(zip(head, l.split('\t') + [''] * len(head)))
        out[prefix + c[key]] = c
    return out


def all_live_types():
    names = set()
    for base, dirs, files in os.walk(ASSETS):
        if os.sep + 'GameText' in base:
            continue
        for f in files:
            if f.lower().endswith('.xml'):
                try:
                    t = io.open(os.path.join(base, f), encoding='utf-8', errors='replace').read()
                except IOError:
                    continue
                names.update(re.findall(r'<Type>\s*([A-Z][A-Z0-9_]+)\s*</Type>', t))
    return names


def text_keys(paths):
    keys = set()
    for base in paths:
        for b, dirs, files in os.walk(base):
            for f in files:
                if f.lower().endswith('.xml'):
                    keys.update(re.findall(r'<Tag>\s*(TXT_KEY_[A-Z0-9_]+)\s*</Tag>',
                                           io.open(os.path.join(b, f), encoding='utf-8', errors='replace').read()))
    return keys


# ------------------------------------------------------------------------------------------------ places (C2)
def places(f):
    """Approximate kinds of plot: (terrain or wildcard, form). Wildcards: '*' any land terrain with hills, '*F' a
    feature / fresh-water / river made valid (any terrain of that form), '*B' resource-made (any terrain)."""
    s = set()
    water = f['bWaterImprovement']
    forms = ['flat'] if (f['bRequiresFlatlands'] or water) else ['flat', 'hills']
    for t in f['terrains']:
        for fm in forms:
            if fm == 'hills' and re.search(r'SPACE|ORBIT|SOLAR_SYSTEM|TRANSNEPTUNIAN|SUN', t):
                continue    # open space is never a hill (the Sol map lays it flat)
            s.add(('T', t, fm))
    if f['bHillsMakesValid']:
        s.add(('H', '*', 'hills'))
    if f['bPeakMakesValid'] or f['bPeakImprovement']:
        s.add(('P', 'PEAK', 'peak'))
    for x in f['features']:
        for fm in forms:
            s.add(('F', x, fm))
    if f['bFreshWaterMakesValid'] or f['bRiverSideMakesValid']:
        for fm in forms:
            s.add(('R', 'river/fresh water', fm))
    for x in f['bonus']:
        for fm in forms:
            s.add(('B', x, fm))
    return s, water


def overlap(a, b):
    """[(where, common)]: common = a plain terrain / hills / peak plot; rare = only where a feature, a resource or a
    river makes one of them valid. A plot holds one feature and one resource, so two different features (or two
    different resources) never meet."""
    (pa, wa), (pb, wb) = a, b
    if wa != wb:
        return []
    out = set()
    plain = ('T', 'H', 'P')
    for ka, xa, fa in pa:
        for kb, xb, fb in pb:
            if fa != fb:
                continue
            if ka in plain and kb in plain:
                if ka == 'T' and kb == 'T' and xa != xb:
                    continue
                if 'P' in (ka, kb) and ka != kb:
                    continue
                out.add(('%s/%s' % (xa if ka == 'T' else xb, fa), True))
            elif ka == kb and ka in ('F', 'B') and xa != xb:
                continue
            elif 'P' in (ka, kb):
                continue
            else:
                out.add(('%s/%s' % (xa if ka not in plain else xb, fa), False))
    return sorted(out)


# ------------------------------------------------------------------------------------------------ main
def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    show_pairs = '--pairs' in sys.argv
    dirs = []
    for a in args or DEFAULT:
        d = a if os.path.isabs(a) or os.path.isdir(a) else os.path.join(HZ, 'staging', a)
        if os.path.isdir(d):
            dirs.append(os.path.abspath(d))
        else:
            info('skipped %s: no such staging folder' % a)
    print('validate_r10: %s' % ', '.join(os.path.basename(d) for d in dirs))
    LY = table(LAYERS, 'type', 'IMPROVEMENT_')
    CT = table(CONTENT, 'type')
    # live model
    imp = {}
    for p, lab in M.improvement_files():
        if os.path.isfile(p):
            for typ, b, raw in M.entries(p):
                el = parse('<ImprovementInfo>%s</ImprovementInfo>' % raw, '%s %s' % (lab, typ))
                if el is not None:
                    imp[typ] = merge(imp.get(typ), imp_fields(el))
    live_imp = set(imp)
    # every staged xml: well-formed, its marks
    staged_types = set()
    for d in dirs:
        for b, ds, fs in os.walk(d):
            if os.sep + '_work' in b:
                continue
            for f in fs:
                if not f.lower().endswith('.xml'):
                    continue
                p = os.path.join(b, f)
                raw = io.open(p, encoding='utf-8', errors='replace').read()
                root = parse(raw, os.path.relpath(p, HZ))
                if root is None:
                    continue
                staged_types.update(x.text.strip() for x in root.iter() if x.tag.split('}')[-1] == 'Type' and x.text)
                # C3: marks
                for parent in root.iter():
                    for ch in list(parent):
                        if ch.tag == 'LandUseMark':
                            v = (ch.text or '').strip()
                            if parent.tag not in ('LandUseMarks', 'RefusedLandUseMarks'):
                                err('C3 %s: LandUseMark %s outside LandUseMarks / RefusedLandUseMarks' % (f, v))
                            if not v.startswith('LANDUSE_') or v[8:] not in MARKS:
                                err('C3 %s: mark %r is not one of the 16 DLL marks' % (f, v))
    # staged improvements over the live model
    for p in staged_files(dirs, '_CIV4ImprovementInfos.xml'):
        root = parse(io.open(p, encoding='utf-8', errors='replace').read(), p)
        if root is None:
            continue
        for el in root.iter('ImprovementInfo'):
            typ = txt(el, 'Type')
            new = imp_fields(el)
            imp[typ] = merge(imp.get(typ), new)
    comp = set(t for t, f in imp.items() if f['bSecondaryLayer'])

    def home(t):
        if t in CT and CT[t].get('home') not in (None, '', '-'):
            return CT[t]['home']
        return LY.get(t, {}).get('home', '?')

    def family_col(t):
        if t in CT and CT[t].get('family') not in (None, '', '-'):
            return CT[t]['family']
        return LY.get(t, {}).get('family', '?')

    # C1
    edges = {}
    for t in sorted(comp):
        f = imp[t]
        es = [e for e in [f['ImprovementUpgrade'], f['ImprovementPillage']] + f['alt'] if e and e != 'NONE']
        edges[t] = es
        for e in es:
            if e not in imp:
                err('C1 %s -> %s: target does not exist (live or staged)' % (t, e))
            elif e not in comp:
                err('C1 %s -> %s: target is a PRIMARY Type (the DLL logs the cross-layer edge and does not follow it)' % (t, e))
    parent = dict((t, t) for t in comp)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for t, es in edges.items():
        for e in es:
            if e in parent:
                a, b = find(t), find(e)
                if a != b:
                    parent[max(a, b)] = min(a, b)
    fam_members = {}
    for t in comp:
        fam_members.setdefault(find(t), []).append(t)
    for root, ms in sorted(fam_members.items()):
        cols = sorted(set(family_col(m) for m in ms))
        if len(cols) > 1:
            warn('FAMILY derived family of %s holds table families %s' % (', '.join(sorted(ms)), ', '.join(cols)))
    by_col = {}
    for t in comp:
        by_col.setdefault(family_col(t), set()).add(find(t))
    for c, roots in sorted(by_col.items()):
        if len(roots) > 1 and c not in ('?',):
            warn('FAMILY table family "%s" is split into %d derived families (missing edge?): %s' % (c, len(roots), ', '.join(sorted(roots))))
    # C2
    P = dict((t, places(imp[t])) for t in comp)
    legal = []
    ts = sorted(comp)
    for i, a in enumerate(ts):
        for b in ts[i + 1:]:
            if home(a) != home(b) or home(a) in ('?', '-'):
                continue
            if find(a) == find(b):
                continue
            fa, fb = imp[a], imp[b]
            if (fa['carries'] & fb['refuses']) or (fb['carries'] & fa['refuses']):
                continue
            ov = overlap(P[a], P[b])
            if not ov:
                continue
            legal.append((home(a), a, b, family_col(a), family_col(b), ov))
    seen_acc = set()
    for h, a, b, ca, cb, ov in legal:
        key = frozenset((ca, cb))
        common = [w for w, c in ov if c]
        rare = [w for w, c in ov if not c]
        line = 'C2 %s: %s (%s) + %s (%s): %s' % (h, a[12:], ca, b[12:], cb, '%d kinds of plain plot' % len(common)
                                                if common else 'RARE, only where %s' % ', '.join(rare[:4]))
        if show_pairs:
            line += ' [' + ' '.join((common or rare)[:12]) + (' ...' if len(common or rare) > 12 else '') + ']'
        if key in ACCEPTED:
            seen_acc.add(key)
            info(line + '  (accepted in plan section 2)')
        elif common:
            warn(line + '  (NOT in plan section 2\'s accepted list)')
        else:
            info(line + '  (not in plan section 2\'s list; needs a feature / resource / river, so uncommon)')
    for key in ACCEPTED - seen_acc:
        fams = sorted(key)
        present = [f for f in fams if f in by_col]
        if len(present) == 2:
            info('C2 accepted pair %s + %s of plan section 2 does not occur (homes differ or a mark keeps them apart)' % tuple(fams))
    # C4 + references
    for p in staged_files(dirs, '_CIV4BuildInfos.xml'):
        root = parse(io.open(p, encoding='utf-8', errors='replace').read(), p)
        if root is None:
            continue
        for el in root.iter('BuildInfo'):
            bt, it = txt(el, 'Type'), txt(el, 'ImprovementType')
            removes = [txt(x, 'FeatureType') for x in el.findall('FeatureStructs/FeatureStruct') if txt(x, 'bRemove') == '1']
            row = CT.get(it)
            new_type = it is not None and it not in live_imp
            if row is None:
                if new_type and R11 and not os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(p)))).upper().startswith('G'):
                    # round 11 (tools-B 2026-11-28, --r11): a NEW improvement of a non-G batch is no round-10 layer Type -
                    # CONTENT_R10.tsv describes round 10's content only (the plot-art generator reads staging\G* only)
                    info('C4 %s builds %s: a new improvement of a round-11 batch, not in CONTENT_R10.tsv (round 10\'s '
                         'table) - not judged here' % (bt, it))
                elif new_type:
                    err('C4 %s builds %s, which has no row in CONTENT_R10.tsv' % (bt, it))
                continue
            extra = row.get('build_extra', '')
            says = bool(re.search(r'\bremoves\b', extra)) and not re.search(r'removes (no|NO) feature', extra)
            if removes and not says:
                err('C4 %s removes %d features (%s ...) but CONTENT_R10.tsv says: %r' % (bt, len(removes), ', '.join(removes[:3]), extra))
            elif says and not removes and new_type:
                warn('C4 %s removes no feature but CONTENT_R10.tsv says: %r' % (bt, extra))
            else:
                info('C4 %s: %s (table: %s)' % (bt, '%d features removed' % len(removes) if removes else 'removes no feature', extra[:60]))
    known = all_live_types() | staged_types
    if R11:
        # round 11 (tools-B, --r11): the round-11 technologies of the plan / the draft (tools/hz_r11.load_tech_plan -
        # the same set validate_r11.py knows; a draft one is its R11-K1 warning there)
        sys.path.insert(0, HERE)
        import hz_r11
        known |= set(hz_r11.load_tech_plan()[0])
        if '--r12' in sys.argv:
            # round 12 (r12-tools, passed by tools/validate_r12.py): the round-12 technologies too (tools/r12_as_r11.py;
            # round 11's are live since the round-11 install)
            import r12_as_r11
            known |= set(r12_as_r11.load_tech_plan()[0])
    keys = text_keys([os.path.join(ASSETS, 'XML', 'GameText')] + [os.path.join(d, 'XML') for d in dirs])
    for d in dirs:
        for b, ds, fs in os.walk(os.path.join(d, 'Modules')):
            for f in fs:
                if not f.lower().endswith('.xml'):
                    continue
                t = M.blank_comments(io.open(os.path.join(b, f), encoding='utf-8', errors='replace').read())
                for name in sorted(set(re.findall(r'>\s*((?:TECH|TERRAIN|FEATURE|BONUS|IMPROVEMENT|BUILD|UNIT|ROUTE|PROPERTY)_[A-Z0-9_]+)\s*<', t))):
                    if name not in known:
                        err('REF %s/%s: %s is not defined live or staged' % (os.path.basename(d), f, name))
                if 'ArtDefines' in f:
                    continue
                for k in sorted(set(re.findall(r'<(?:Description|Civilopedia|Help)>\s*(TXT_KEY_[A-Z0-9_]+)\s*<', t))):
                    if k not in keys:
                        warn('TEXT %s/%s: %s has no text live or staged' % (os.path.basename(d), f, k))
    for s in infos:
        print('INFO  ' + s)
    for s in warns:
        print('WARN  ' + s)
    for s in errors:
        print('ERROR ' + s)
    print('complementary Types in the model: %d (%d staged as new); legal same-home pairs: %d (%d accepted in plan section 2)'
          % (len(comp), len([t for t in comp if t not in live_imp]), len(legal),
             sum(1 for l in legal if frozenset((l[3], l[4])) in ACCEPTED)))
    print('ERRORS: %d, WARNINGS: %d' % (len(errors), len(warns)))
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
