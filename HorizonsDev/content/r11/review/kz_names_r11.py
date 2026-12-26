"""Round 11 integration, item 10: batch KZ's guide pages against the CURRENT names (read-only).

1. every [LINK=<Type>]<label>[\\LINK] in staging\\KZ's GameText: the label must be the Type's current display name - the
   text of TXT_KEY_<Type without its kind prefix>... as the staged round-11 batches define it (Description key of the
   staged entry), else the installed game's names (content\\r11\\names_existing_r11.tsv);
2. no Type of a technology the final plan dropped (decision 18) and no Type that no staged batch / plan / game defines;
3. the names decision 20-26 changed appear under their NEW form only (old forms listed below).
Last line: KZ NAMES: n problems.
"""
import csv
import glob
import io
import os
import re
import sys

HZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
R11 = os.path.join(HZ, 'content', 'r11')
KZ = os.path.join(HZ, 'staging', 'KZ', 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_KZ_CIV4GameText.xml')
DROPPED = ['OPERATIONAL_ART', 'REMEMBRANCE', 'MASS_EMIGRATION', 'REFUGEE_PROTECTION', 'MATERIALS_HANDLING',
           'STEAM_DREDGING', 'INTERSPECIES_COMMUNICATION', 'SWARM_ROBOTICS', 'INDUCED_TORPOR', 'CRYOGENIC_DEPOTS',
           'CREWED_OUTER_PLANET_EXPEDITIONS']
OLD_FORMS = ['Grand Boulevards', 'Habitat Clusters', 'Pony Express', 'Interspecies Accord', 'Geodesic Mission',
             'Mechanized Corps', 'Line Infantry', 'Oxford English Dictionary']


def texts():
    out = {}
    for p in glob.glob(os.path.join(HZ, 'staging', '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
        s = io.open(p, encoding='utf-8', errors='replace').read()
        for m in re.finditer(r'<Tag>(\w+)</Tag>\s*<English>(.*?)</English>', s, re.S):
            out.setdefault(m.group(1), m.group(2).strip())
    return out


def descriptions():
    """Type -> Description key, from every staged round-11 module file"""
    codes = [l.split('\t')[0] for l in io.open(os.path.join(R11, 'BATCHES_R11.tsv'), encoding='utf-8').read().splitlines()[1:]]
    out = {}
    for b in codes:
        for p in glob.glob(os.path.join(HZ, 'staging', b, 'Modules', '**', '*.xml'), recursive=True):
            s = re.sub(r'<!--.*?-->', '', io.open(p, encoding='utf-8', errors='replace').read(), flags=re.S)
            for m in re.finditer(r'<Type>(\w+)</Type>(.*?)<Description>(\w+)</Description>', s, re.S):
                if '<Type>' not in m.group(2):
                    out.setdefault(m.group(1), m.group(3))
    return out


def main():
    T = texts()
    D = descriptions()
    live = {}
    for r in csv.DictReader(io.open(os.path.join(R11, 'names_existing_r11.tsv'), encoding='utf-8'), delimiter='\t'):
        if r.get('type') and r.get('name'):
            live.setdefault(r['type'], r['name'])
    plan = {}
    for r in csv.DictReader(io.open(os.path.join(R11, 'TECH_PLAN_R11.tsv'), encoding='utf-8'), delimiter='\t'):
        plan[r['type']] = r['name']
    s = io.open(KZ, encoding='utf-8').read()
    probs, n = [], 0
    for m in re.finditer(r'\[LINK=(\w+)\](.*?)\[\\LINK\]', s):
        typ, label = m.group(1), m.group(2)
        if typ.startswith('CONCEPT_HZ_GRANDEUR'):
            continue                    # the guide's own page links carry short labels ("Grandeur 2")
        n += 1
        if any(o.lower() == label.lower() for o in OLD_FORMS):
            probs.append('OLD FORM "%s" as the label of %s' % (label, typ))
        want = None
        if typ in D and D[typ] in T:
            want = T[D[typ]]
        elif typ in plan:
            want = plan[typ]
        elif typ in live:
            want = live[typ]
        if want is None:
            probs.append('UNKNOWN %s (label "%s")' % (typ, label))
        elif re.sub(r'\W', '', want.lower()) != re.sub(r'\W', '', label.lower()):
            probs.append('NAME %s: label "%s", current name "%s"' % (typ, label, want))
    for d in DROPPED:
        if 'TECH_HZ_' + d in s:
            probs.append('DROPPED TECH_HZ_%s named' % d)
    for o in OLD_FORMS:
        if o in ('Grand Boulevards',):
            continue                    # also the plural of the Street's building Grand Boulevard (RY's hint): labels only
        if o.lower() in s.lower():
            probs.append('OLD FORM "%s" appears' % o)
    for p in probs:
        print(p)
    print('KZ NAMES: %d links checked, %d problems' % (n, len(probs)))
    return 1 if probs else 0


if __name__ == '__main__':
    sys.exit(main())
