# -*- coding: ascii -*-
"""Round 10 "Strata": writes the module MERGE entries that tag live improvements with the three layer tags of the
rebuilt8 DLL (bSecondaryLayer, LandUseMarks, RefusedLandUseMarks) from a layer table (default R10\\LAYERS_R10.tsv).
READS the live game (Assets\\XML, Assets\\Modules in module load order); writes only into --out.  NOT installed.

    python make_layer_merge.py                       test content: every row of the table
    python make_layer_merge.py --table T.tsv --out DIR --name zDepend_Horizons_GX_CIV4ImprovementInfos.xml
    python make_layer_merge.py --types WINDMILL,FARM  only these rows
    python make_layer_merge.py --no-marks            only bSecondaryLayer (layer test without land use)

Each entry holds Type, the live PropertyManipulators block restated VERBATIM where the improvement has one (an
improvement merge drops it otherwise: CvImprovementInfo::copyNonDefaults has no line for it; memory
c2c-merge-entry-losses, precedent Horizons_TR_CIV4ImprovementInfos.xml), then the three new tags at the END
(schema order).  Every other tag comes back from the live entry through the merge.  The three new tags merge by
hand in rebuilt8 (CvImprovementInfo.cpp copyNonDefaults: the flag is taken from the old entry when the new one left
it 0, mark lists are united), so a later sparse merge by another module keeps them.

Load order: the file name starts with "zDepend_Horizons_" so that it sorts after every Horizons_* file of the
Horizons folder (round 7 TX precedent); a Type that some module loading AFTER Horizons defines or merges is reported.
The report (same folder, <name>.report.txt) also lists: Types not found, primary-only flags (the DLL would clear
bSecondaryLayer), mark names outside the DLL list, and the families the DLL will derive from the live upgrade /
pillage edges against the table's intended family column.
"""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
R10 = os.path.normpath(os.path.join(HERE, '..', '..'))
MOD = os.path.normpath(os.path.join(R10, '..', '..', '..'))
ASSETS = os.path.join(MOD, 'Assets')
MLF = 'MLF_CIV4ModularLoadingControls.xml'
MARKS = ['CROPLAND', 'PASTURE', 'WOODLAND', 'PRESERVE', 'SOLAR', 'WIND', 'WIND_SEA', 'WATERWORKS', 'MINING',
         'INDUSTRY', 'SETTLEMENT', 'MILITARY', 'WATER_SURFACE', 'SEABED', 'AIRSPACE', 'SPACE_COLLECTOR']
PRIMARY_ONLY = ['bActsAsCity', 'bIsZOCSource', 'bGoody', 'bPlacesFeature', 'bPlacesTerrain', 'bPlacesBonus', 'bGraphicalOnly']


def blank_comments(t):
    return re.sub(r'<!--.*?-->', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), t, flags=re.S)


def read_mlf(d):
    p = os.path.join(d, MLF)
    if not os.path.isfile(p):
        return None
    t = blank_comments(io.open(p, encoding='utf-8', errors='replace').read())
    default = re.search(r'<DefaultConfiguration>\s*(\S+?)\s*</DefaultConfiguration>', t)
    out = []
    for ci in re.findall(r'<ConfigurationInfo>(.*?)</ConfigurationInfo>', t, flags=re.S):
        typ = re.search(r'<Type>\s*(\S+?)\s*</Type>', ci)
        if default and typ and typ.group(1) != default.group(1):
            continue
        for m in re.findall(r'<Module>(.*?)</Module>', ci, flags=re.S):
            dd = re.search(r'<Directory>\s*(.+?)\s*</Directory>', m)
            bl = re.search(r'<bLoad>\s*(\d)\s*</bLoad>', m)
            if dd:
                out.append((dd.group(1), bl is not None and bl.group(1) == '1'))
    return out


def module_leaves():
    leaves = []

    def walk(d):
        mlf = read_mlf(d)
        if mlf is None:
            leaves.append(d)
            return
        for sub, on in mlf:
            p = os.path.join(d, sub)
            if on and os.path.isdir(p):
                walk(p)
    walk(os.path.join(ASSETS, 'Modules'))
    return leaves


def improvement_files():
    """[(abs path, source label)] in load order: core, then each module leaf (files sorted like NTFS)."""
    out = [(os.path.join(ASSETS, 'XML', 'Terrain', 'CIV4ImprovementInfos.xml'), 'core')]
    for leaf in module_leaves():
        found = []
        for base, dirs, files in os.walk(leaf):
            dirs.sort(key=lambda s: s.upper())
            for f in files:
                if f.lower().endswith('_civ4improvementinfos.xml'):
                    found.append(os.path.join(base, f))
        found.sort(key=lambda s: s.upper())
        for f in found:
            out.append((f, os.path.relpath(f, ASSETS)))
    return out


def entries(path):
    raw = io.open(path, encoding='utf-8', errors='replace', newline='').read()
    bl = blank_comments(raw)
    for m in re.finditer(r'<ImprovementInfo>(.*?)</ImprovementInfo>', bl, flags=re.S):
        body_b = m.group(1)
        typ = re.search(r'<Type>\s*(\S+?)\s*</Type>', body_b)
        if not typ:
            continue
        s, e = m.start(1), m.end(1)
        yield typ.group(1), body_b, raw[s:e]


def tag(body, name):
    m = re.search(r'<%s>\s*(.*?)\s*</%s>' % (name, name), body, flags=re.S)
    return m.group(1) if m else None


def read_table(path, only):
    rows = []
    header = None
    for line in io.open(path, encoding='utf-8').read().splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        cols = line.split('\t')
        if header is None:
            header = cols
            continue
        cols += [''] * (len(header) - len(cols))
        r = dict(zip(header, cols))
        if only and r['type'] not in only:
            continue
        rows.append(r)
    return rows


def main():
    args = sys.argv[1:]

    def opt(name, default=None):
        for i, a in enumerate(args):
            if a == name and i + 1 < len(args):
                return args[i + 1]
            if a.startswith(name + '='):
                return a.split('=', 1)[1]
        return default
    table = opt('--table', os.path.join(R10, 'LAYERS_R10.tsv'))
    out = opt('--out', os.path.join(HERE, 'xml'))
    name = opt('--name', 'zDepend_Horizons_GX_CIV4ImprovementInfos.xml')
    only = [s.strip() for s in (opt('--types', '') or '').split(',') if s.strip()]
    no_marks = '--no-marks' in args
    rows = read_table(table, only)

    files = improvement_files()
    horizons_index = max([i for i, (p, lab) in enumerate(files) if os.sep + 'Horizons' + os.sep in p] or [len(files)])
    chain = {}      # Type -> [(file index, label, blanked body, raw body)]
    for i, (p, lab) in enumerate(files):
        if not os.path.isfile(p):
            continue
        for typ, body_b, body_raw in entries(p):
            chain.setdefault(typ, []).append((i, lab, body_b, body_raw))

    report = []
    xml = []
    c_types = set('IMPROVEMENT_' + r['type'] for r in rows if r.get('layer') == 'C')
    edges = {}
    for r in rows:
        typ = 'IMPROVEMENT_' + r['type']
        if typ not in chain:
            report.append('NOT FOUND %s (row skipped)' % typ)
            continue
        ch = chain[typ]
        later = [lab for (i, lab, b, raw) in ch if i > horizons_index]
        if later:
            report.append('LOAD ORDER %s is also defined / merged after Horizons by %s: check before installing' % (typ, ', '.join(later)))
        eff = {}
        for (i, lab, b, raw) in ch:
            for t in PRIMARY_ONLY + ['ImprovementUpgrade', 'ImprovementPillage']:
                v = tag(b, t)
                if v is not None:
                    eff[t] = v
            alt = re.search(r'<AlternativeImprovementUpgradeTypes>(.*?)</AlternativeImprovementUpgradeTypes>', b, flags=re.S)
            if alt and 'alt' not in eff:   # copied by the merge only while the new entry's list is empty
                eff['alt'] = re.findall(r'<ImprovementType>\s*(\S+?)\s*</ImprovementType>', alt.group(1))
        last_i, last_lab, last_b, last_raw = ch[-1]
        pm = re.search(r'<PropertyManipulators>.*?</PropertyManipulators>', last_b, flags=re.S)
        pm_raw = last_raw[pm.start():pm.end()] if pm else None
        secondary = r.get('layer') == 'C'
        bad = [t for t in PRIMARY_ONLY if eff.get(t) == '1']
        if secondary and bad:
            report.append('PRIMARY ONLY %s has %s: bSecondaryLayer left out (the DLL would clear it)' % (typ, ', '.join(bad)))
            secondary = False
        carries = [] if no_marks else r.get('carries', '').split()
        refuses = [] if no_marks else r.get('refuses', '').split()
        for m in carries + refuses:
            if m not in MARKS:
                report.append('BAD MARK %s on %s (not one of the 16 DLL marks) - left out' % (m, typ))
        carries = [m for m in carries if m in MARKS]
        refuses = [m for m in refuses if m in MARKS]
        if not secondary and not carries and not refuses:
            continue
        if secondary:
            edges[typ] = [e for e in [eff.get('ImprovementUpgrade'), eff.get('ImprovementPillage')] + eff.get('alt', []) if e and e != 'NONE']
        lines = ['\t\t<!-- %s (%s; live entries: %s)%s -->' % (typ, 'complementary' if secondary else 'primary with marks',
                 ', '.join(lab for (i, lab, b, raw) in ch), '; PropertyManipulators restated from ' + last_lab if pm_raw else ''),
                 '\t\t<ImprovementInfo>', '\t\t\t<Type>%s</Type>' % typ]
        if pm_raw:
            lines.append('\t\t\t' + pm_raw.strip())
        if secondary:
            lines.append('\t\t\t<bSecondaryLayer>1</bSecondaryLayer>')
        for tagname, marks in (('LandUseMarks', carries), ('RefusedLandUseMarks', refuses)):
            if marks:
                lines.append('\t\t\t<%s>' % tagname)
                for m in marks:
                    lines.append('\t\t\t\t<LandUseMark>LANDUSE_%s</LandUseMark>' % m)
                lines.append('\t\t\t</%s>' % tagname)
        lines.append('\t\t</ImprovementInfo>')
        xml.extend(lines)

    # families the DLL derives (union-find over edges between complementary types), against the table's column
    parent = dict((t, t) for t in edges)

    def find(t):
        while parent[t] != t:
            parent[t] = parent[parent[t]]
            t = parent[t]
        return t
    for t, es in edges.items():
        for e in es:
            if e in parent:
                a, b = find(t), find(e)
                if a != b:
                    parent[max(a, b)] = min(a, b)
            elif e in chain:
                report.append('CROSS-LAYER EDGE %s -> %s (a primary type): the DLL logs it and does not follow it' % (t, e))
    fam = {}
    for t in edges:
        fam.setdefault(find(t), []).append(t)
    intended = dict(('IMPROVEMENT_' + r['type'], r.get('family', '')) for r in rows if r.get('layer') == 'C')
    for root, members in sorted(fam.items()):
        names = sorted(set(intended.get(m, '?') for m in members))
        report.append('FAMILY %s: %s (table: %s)%s' % (root, ', '.join(sorted(members)), ', '.join(names),
                      '' if len(names) == 1 else '  <-- the table names several families for one derived family'))
    by_intended = {}
    for m, f in intended.items():
        if m in edges:
            by_intended.setdefault(f, set()).add(find(m))
    for f, roots in sorted(by_intended.items()):
        if len(roots) > 1:
            report.append('FAMILY SPLIT table family "%s" is %d derived families (missing upgrade edge?): %s' % (f, len(roots), ', '.join(sorted(roots))))

    if not os.path.isdir(out):
        os.makedirs(out)
    head = ('<?xml version="1.0"?>\n'
            '<!-- Horizons round 10 "Strata" (DLL rebuilt8): MERGE entries tagging live improvements with the layer tags.\n'
            '     Written by HorizonsDev\\content\\r10\\engine\\core2\\make_layer_merge.py from %s. Each entry: Type, the live\n'
            '     PropertyManipulators restated verbatim where the improvement has them, then bSecondaryLayer / LandUseMarks /\n'
            '     RefusedLandUseMarks. Needs the rebuilt8 DLL and the schema lines of core1\\xml\\C2C_CIV4TerrainSchema.xml. -->\n'
            '<Civ4ImprovementInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">\n\t<ImprovementInfos>\n') % os.path.basename(table)
    io.open(os.path.join(out, name), 'w', encoding='utf-8', newline='\n').write(head + '\n'.join(xml) + '\n\t</ImprovementInfos>\n</Civ4ImprovementInfos>\n')
    io.open(os.path.join(out, name + '.report.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(report) + '\n')
    print('wrote %s (%d entries) and its report (%d lines)' % (os.path.join(out, name), sum(1 for l in xml if l.strip() == '<ImprovementInfo>'), len(report)))


if __name__ == '__main__':
    main()
