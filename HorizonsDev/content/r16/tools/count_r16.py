"""Round 16 "Sunward" - the numbers, counted from the assembled HZ\\final (r16-census, Stage B 2026-12-08; round 15's
count_r15.py idea). Read only; prints Markdown (COUNTS_R16.md is written from it).

    python -B count_r16.py [<final root>]

Counted: the module / text files of the six batches of the unit (SW SU ST MF DY SF; SP is pictures only) as final\\Assets
holds them, MF's model files, the round-16 pictures and the generated art-define entries of the shared files.
A World Wonder is a building with iMaxGlobalInstances 1, a National Wonder one with iMaxPlayerInstances 1, a marker a
building without PrereqTech and with iCost <= 0 (set by HzSunward, never built). Entries of zDepend_ files are sparse
merge entries onto existing Types (counted apart, never as new things).
"""
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
FINAL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HZ, 'final')
A = os.path.join(FINAL, 'Assets')
STAGING = os.path.join(HZ, 'content', 'r16', 'staging')
UNIT = ['SW', 'SU', 'ST', 'MF', 'DY', 'SF']
MODDIR = os.path.join(A, 'Modules', 'Horizons')
TXTDIR = os.path.join(A, 'XML', 'GameText', 'Modules', 'Horizons')


def strip_ns(t):
    for e in t.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return t


def entries(path):
    """[(entry tag, {child tag: text})] - the children of the file's *Infos / *s container."""
    root = strip_ns(ET.parse(path).getroot())
    out = []
    for cont in root:
        for e in cont:
            if not isinstance(e.tag, str):
                continue
            out.append((e.tag, dict((c.tag, ' '.join(''.join(c.itertext()).split())) for c in e if isinstance(c.tag, str))))
    if root.tag.endswith('GameText') or root.tag == 'Civ4GameText':
        out = [('TEXT', dict((c.tag, (c.text or '').strip()) for c in e if isinstance(c.tag, str)))
               for e in root if isinstance(e.tag, str) and e.tag == 'TEXT']
    return out


def batch_files(b):
    out = []
    for d, sub in ((MODDIR, ('Modules', 'Horizons')), (TXTDIR, ('XML', 'GameText', 'Modules', 'Horizons'))):
        sd = os.path.join(STAGING, b, *sub)
        for f in sorted(os.listdir(sd)) if os.path.isdir(sd) else []:
            if f.lower().endswith('.xml'):
                out.append(os.path.join(d, f))
    return out


def kind_of_file(fn):
    m = re.search(r'_CIV4(\w+?)\.xml$', fn, re.I) or re.search(r'_(\w+)\.xml$', fn)
    return m.group(1) if m else fn


def main():
    rows, total, sparse, bkinds, texts, missing = [], {}, [], [], {}, []
    for b in UNIT:
        what = {}
        nfiles = 0
        for p in batch_files(b):
            fn = os.path.basename(p)
            if not os.path.isfile(p):
                missing.append(fn)
                continue
            nfiles += 1
            es = entries(p)
            k = kind_of_file(fn)
            if fn.lower().startswith('zdepend_'):
                for tag, d in es:
                    sparse.append((b, tag, d.get('Type', '?'), ', '.join('%s %s' % (t, v) for t, v in d.items() if t != 'Type')))
                continue
            if k.lower() == 'gametext':
                texts[b] = len(es)
                continue
            if k.lower() == 'buildinginfos':
                for tag, d in es:
                    if d.get('iMaxGlobalInstances') == '1':
                        kk = 'World Wonder'
                    elif d.get('iMaxPlayerInstances') == '1':
                        kk = 'National Wonder'
                    elif d.get('PrereqTech', 'NONE') in ('', 'NONE') and int(d.get('iCost', '0') or 0) <= 0:
                        kk = 'marker building'
                    else:
                        kk = 'building'
                    what[kk] = what.get(kk, 0) + 1
                    bkinds.append((b, kk, d.get('Type'), d.get('PrereqTech', 'NONE') or 'NONE', d.get('iCost', '')))
                continue
            name = {'EventInfos': 'event outcome', 'EventTriggerInfos': 'event trigger', 'FeatureInfos': 'map feature',
                    'ImprovementInfos': 'improvement', 'BuildInfos': 'worker build', 'UnitInfos': 'unit',
                    'Hints': 'hint', 'NewConceptInfos': 'Pedia concept', 'ArtDefines_Building': 'building art define',
                    'ArtDefines_Feature': 'feature art define', 'ArtDefines_Unit': 'unit art define'}.get(k, k)
            what[name] = what.get(name, 0) + len(es)
        art = 0
        ad = os.path.join(STAGING, b, 'Assets', 'art')
        for dp, dns, fns in os.walk(ad):
            for f in fns:
                art += 1
                rel = os.path.relpath(os.path.join(dp, f), os.path.join(STAGING, b, 'Assets'))
                if not os.path.isfile(os.path.join(A, rel)):
                    missing.append(rel)
        py = []
        pd = os.path.join(STAGING, b, 'Python', 'Contrib')
        for f in sorted(os.listdir(pd)) if os.path.isdir(pd) else []:
            q = os.path.join(A, 'Python', 'Contrib', f)
            if os.path.isfile(q):
                raw = open(q, 'rb').read()
                py.append('%s (%s bytes, %d lines)' % (f, format(len(raw), ','), raw.count(b'\n')))
            else:
                missing.append('Python/Contrib/' + f)
        for k, v in what.items():
            total[k] = total.get(k, 0) + v
        if art:
            total['model / texture files'] = total.get('model / texture files', 0) + art
        rows.append((b, nfiles, what, art, py, texts.get(b, 0)))
    # pictures in final and the generated shared art-define entries
    btn = sorted(f for f in os.listdir(os.path.join(A, 'art', 'Interface', 'Buttons', 'Horizons')) if f.lower().startswith('hz_sw_'))
    evp = sorted(f for f in os.listdir(os.path.join(A, 'art', 'Event_Images', 'Horizons')) if f.lower().startswith('hz_sw_'))
    btypes = set(t for _, _, t, _, _ in bkinds)
    gen = 0
    shared = os.path.join(MODDIR, 'Horizons_CIV4ArtDefines_Building.xml')
    if os.path.isfile(shared):
        for tag, d in entries(shared):
            if d.get('Type', '').replace('ART_DEF_', '', 1) in btypes:
                gen += 1
    print('## By kind\n')
    print('| Kind | Number |\n|---|---:|')
    order = ['building', 'World Wonder', 'National Wonder', 'marker building', 'map feature', 'improvement',
             'worker build', 'unit', 'event trigger', 'event outcome', 'building art define', 'feature art define',
             'unit art define', 'hint', 'Pedia concept', 'model / texture files']
    for k in order + sorted(k for k in total if k not in order):
        if total.get(k):
            print('| %s | %d |' % (k, total[k]))
    print('| technologies of its own | 0 (the tech unit stays round 15\'s) |')
    print('| sparse merge entries (zDepend_ files, onto existing Types) | %d |' % len(sparse))
    print('| text entries | %d |' % sum(texts.values()))
    print('| generated entries in the shared building art-define file (final) | %d |' % gen)
    print('| pictures in final: buttons / event pictures | %d / %d |' % (len(btn), len(evp)))
    print('\n## By batch\n')
    print('| Batch | Files in final (module + text) | What | Model files | Python | Text entries |\n|---|---:|---|---:|---|---:|')
    for b, nf, what, art, py, nt in rows:
        print('| %s | %d | %s | %d | %s | %d |' % (b, nf, ', '.join('%d %s' % (v, k) for k, v in sorted(what.items())) or '-',
                                                art, '; '.join(py) or '-', nt))
    print('\n## The buildings\n')
    print('| Batch | Kind | Type | Technology | iCost |\n|---|---|---|---|---:|')
    for b, kk, t, tech, cost in bkinds:
        print('| %s | %s | %s | %s | %s |' % (b, kk, t, tech, cost))
    print('\n## Sparse merge entries (zDepend_ files)\n')
    print('| Batch | Entry | Type | Tags it sets |\n|---|---|---|---|')
    for b, tag, t, rest in sparse:
        print('| %s | %s | %s | %s |' % (b, tag, t, rest[:120]))
    print('\n## Pictures in final\n')
    print('Buttons (`Art/Interface/Buttons/Horizons`): ' + ', '.join(btn))
    print('\nEvent pictures (`Art/Event_Images/Horizons`): ' + ', '.join(evp))
    print('\nMISSING in final: %s' % (', '.join(missing) if missing else 'none'))
    return 1 if missing else 0


if __name__ == '__main__':
    sys.exit(main())
