# -*- coding: utf-8 -*-
"""READ-ONLY survey of unit art defines and unit models. Writes art_summary.txt here."""
import os, sys, json, csv, collections
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M

leaves, _ = M.module_leaf_dirs('listed')


def files(suffix, coredir):
    out = M.files_matching(os.path.join(M.XML, coredir), suffix, recursive=True)
    for d in leaves:
        out += M.files_matching(d, suffix, recursive=True)
    return out


am, alog = M.load_infos(files('CIV4ArtDefines_Unit.xml', 'Art'), 'UnitArtInfo')
S = []
p = S.append
p('unit art define files: ' + '; '.join(os.path.basename(x) + ' (%d)' % n for x, n in alog['file_counts'] if n))
p('UnitArtInfo Types: %d' % len(am))

# which defines are used: unit mesh groups + art styles
used = collections.defaultdict(set)
uf = files('CIV4UnitInfos.xml', 'Units')
um, _ = M.load_infos([f for f in uf if not os.path.basename(f).lower().startswith('zdepend')] + [f for f in uf if os.path.basename(f).lower().startswith('zdepend')], 'UnitInfo')
units = dict((r['Type'], r) for r in csv.DictReader(open(os.path.join(HERE, 'units_r8.tsv'), encoding='utf-8'), delimiter='\t'))
for t, e in um.items():
    mg = e.el('UnitMeshGroups')
    if mg is None:
        continue
    for g in M.kids(mg, 'UnitMeshGroup'):
        for tag in ('EarlyArtDefineTag', 'MiddleArtDefineTag', 'LateArtDefineTag'):
            v = M.kidtxt(g, tag)
            if v:
                used[v].add(t)
styles = files('CIV4UnitArtStyleTypeInfos.xml', 'Civilizations')
nstyle = 0
for f in styles:
    root = M.parse_xml(f)
    for el in root.iter():
        n = M.ln(el)
        if n in ('EarlyArtDefineTag', 'MiddleArtDefineTag', 'LateArtDefineTag'):
            used[M.txt(el)].add('STYLE')
            nstyle += 1
p('art defines referenced by a unit mesh group: %d; by unit art styles only: %d; by nobody: %d' % (
    sum(1 for a in am if any(u != 'STYLE' for u in used.get(a, ()))),
    sum(1 for a in am if used.get(a) == {'STYLE'}),
    sum(1 for a in am if not used.get(a))))

nif = collections.defaultdict(list)
kfm_other = 0
shader_diff = 0
scales = collections.defaultdict(set)
for t, e in am.items():
    n = (e.get('NIF') or '').replace('\\', '/').lower()
    k = (e.get('KFM') or '').replace('\\', '/').lower()
    s = (e.get('SHADERNIF') or '').replace('\\', '/').lower()
    nif[n].append(t)
    scales[n].add(e.get('fScale') or '')
    if k and n and os.path.dirname(k) != os.path.dirname(n):
        kfm_other += 1
    if s and s != n:
        shader_diff += 1
p('distinct NIF paths over all defines: %d' % len(nif))
p('defines whose KFM sits in a different folder than the NIF (KFM reuse): %d' % kfm_other)
p('defines whose SHADERNIF differs from NIF: %d' % shader_diff)
multi = [(n, ts) for n, ts in nif.items() if len(ts) > 1]
p('NIFs used by more than one define: %d (of which with differing fScale: %d)' % (len(multi), sum(1 for n, ts in multi if len(scales[n]) > 1)))
ex = [(n, sorted(scales[n])) for n, ts in multi if len(scales[n]) > 1][:12]
p('  examples (nif, scales): ' + '; '.join('%s %s' % (a, b) for a, b in ex))

# live-model kinds: NIFs that a LIVE general/pack/culture/hero unit shows
kinds = collections.Counter()
live_nifs = collections.defaultdict(set)
for t, e in am.items():
    n = (e.get('NIF') or '').replace('\\', '/').lower()
    for u in used.get(t, ()):
        r = units.get(u)
        if r and r['status'] in ('live', 'notech'):
            live_nifs[n].add((r['kind'], r['Domain'], r['Combat']))
bykind = collections.Counter()
for n, s in live_nifs.items():
    k = sorted(s)[0]
    dom = k[1]
    cat = k[0]
    bykind['%s/%s' % (cat, dom)] += 1
p('distinct NIFs shown by LIVE units (any kind): %d' % len(live_nifs))
p('  by first user kind/domain: ' + ', '.join('%s %d' % kv for kv in bykind.most_common()))
# combat-class detail for general units
cc = collections.Counter()
for n, s in live_nifs.items():
    for (kd, dom, cb) in s:
        if kd in ('general', 'pack'):
            cc[cb] += 1
p('  NIF count per combat class of general/pack users (a NIF can count in several): ' + ', '.join('%s %d' % kv for kv in cc.most_common(40)))

# FPK catalogue: unit nifs on disk
cat = json.load(open(os.path.join(HZ, 'tools', 'art_catalog.json'), encoding='utf-8'))
unifs = [k for k in cat if k.startswith('art/units/') and k.endswith('.nif')]
p('NIF files under art/units/ in the mod FPKs: %d (plus BtS / Warlords / vanilla base assets, not counted)' % len(unifs))
top = collections.Counter(k.split('/')[2] for k in unifs)
p('  top folders: ' + ', '.join('%s %d' % kv for kv in top.most_common(40)))
# defines whose NIF is not in the FPK catalogue (base game asset or loose)
notcat = sum(1 for n in nif if n and n not in cat)
p('distinct define NIFs not in the mod FPKs (base-game assets or missing): %d' % notcat)
# texture-only variant estimate: unit nifs in FPK with identical size in same folder
bysize = collections.defaultdict(list)
for k in unifs:
    bysize[(os.path.dirname(k), cat[k][1])].append(k)
pairs = [v for v in bysize.values() if len(v) > 1]
p('FPK unit NIF groups with identical size in the same folder (likely texture variants): %d groups, %d files' % (len(pairs), sum(len(v) for v in pairs)))
p('  examples: ' + '; '.join(', '.join(v[:3]) for v in pairs[:8]))
open(os.path.join(HERE, 'art_summary.txt'), 'w', encoding='utf-8').write('\n'.join(S) + '\n')
print('\n'.join(S))
