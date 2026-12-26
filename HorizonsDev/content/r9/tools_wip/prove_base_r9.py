# -*- coding: utf-8 -*-
"""Which judging base is right for round 9? Compares the two candidates against the installed game.

    python prove_base_r9.py

 B = round 8's base: tools\\hz_refs.json (the game WITHOUT the Horizons module, built 2026-11-14 before round 8 was
     installed) + every staged batch folder HZ\\staging\\<XX> + the round-7 / round-8 tech plans
 A = round 9's base: hz_refs_r9_installed.json (build_refs_r9.py: the installed game WITH the Horizons module)
Truth = the Types of the installed game as names_existing_r9.tsv and a fresh read of Assets\\Modules\\Horizons show them.
"""
import collections
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r9  # noqa: E402
from lxml import etree  # noqa: E402

PARSER = etree.XMLParser(remove_comments=True, recover=True, huge_tree=True)


def types_in(files):
    out = {}
    for p in files:
        if 'gametext' in os.path.basename(p).lower():
            continue
        try:
            r = etree.parse(p, PARSER).getroot()
        except Exception:
            continue
        if r is None:
            continue
        for el in r.iter():
            if isinstance(el.tag, str) and el.tag.rsplit('}', 1)[-1] == 'Type' and el.getparent() is not None:
                v = (el.text or '').strip()
                if v:
                    out.setdefault(v, p)
    return out


def main():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    B = json.load(io.open(os.path.join(hz_r9.HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
    A = json.load(io.open(os.path.join(HERE, 'hz_refs_r9_installed.json'), encoding='utf-8'))
    hz_mod = os.path.join(hz_r9.MOD, 'Assets', 'Modules', 'Horizons')
    inst = types_in(glob.glob(os.path.join(hz_mod, '**', '*.xml'), recursive=True))
    stag_files = []
    for d in sorted(os.listdir(hz_r9.STAGING)):
        if re.match(r'^[A-Z]{2}$', d) and d not in hz_r9.BATCHES:
            stag_files += [p for p in glob.glob(os.path.join(hz_r9.STAGING, d, '**', '*.xml'), recursive=True)
                           if os.sep + '_' not in os.path.relpath(p, hz_r9.STAGING)]
    staged = types_in(stag_files)
    plan_techs = set()
    for f, rnd in (('r7', '7'), ('r8', '8')):
        for r in hz_r9.read_tsv(os.path.join(hz_r9.HZ, 'content', f, 'TECH_PLAN_R%s.tsv' % rnd)) or []:
            if r.get('type', '').startswith('TECH_HZ_'):
                plan_techs.add(r['type'])
    b_known = set(B['types']) | set(staged) | plan_techs
    a_known = set(A['types'])
    print('installed Horizons module: %d Types' % len(inst))
    miss_b = sorted(t for t in inst if t not in b_known)
    miss_a = sorted(t for t in inst if t not in a_known)
    print('  unknown to base B (round 8\'s): %d' % len(miss_b))
    by = collections.Counter(os.path.basename(inst[t]) for t in miss_b)
    for f, n in by.most_common(12):
        print('      %4d from %s' % (n, f))
    for t in miss_b[:10]:
        print('      e.g. %s' % t)
    print('  unknown to base A (round 9\'s): %d' % len(miss_a))
    # technologies
    ta, tb = A['techs'], B['techs']
    print('technologies: base A %d (enabled %d), base B %d core/modules + %d plan TECH_HZ_'
          % (len(ta), sum(1 for v in ta.values() if v['enabled']), len(tb), len(plan_techs)))
    diff_en = sorted(t for t in tb if t in ta and tb[t]['enabled'] != ta[t]['enabled'])
    print('  enabled flag differs B -> installed: %d %s' % (len(diff_en), ' '.join(
        '%s(%s->%s)' % (t, tb[t]['enabled'], ta[t]['enabled']) for t in diff_en[:8])))
    gone = sorted(t for t in tb if t not in ta)
    print('  in B but not installed: %d %s' % (len(gone), ' '.join(gone[:8])))
    newt = sorted(t for t in ta if t not in tb and t not in plan_techs)
    print('  installed but neither in B nor in a plan: %d %s' % (len(newt), ' '.join(newt[:8])))
    era_d = sorted(t for t in tb if t in ta and tb[t]['era'] != ta[t]['era'])
    print('  era differs B -> installed: %d %s' % (len(era_d), ' '.join(era_d[:8])))
    # live (non-pack) buildings whose technology / life changed with the round-8 install
    ba, bb = A['buildings'], B['buildings']
    ch = sorted(t for t in bb if t in ba and (bb[t]['tech'] != ba[t]['tech'] or bb[t]['live'] != ba[t]['live']))
    print('non-pack buildings whose PrereqTech or live flag differs B -> installed: %d %s'
          % (len(ch), ' '.join('%s(%s->%s)' % (t, bb[t]['tech'], ba[t]['tech']) for t in ch[:5])))
    # cost columns of the slot plan
    slots = hz_r9.load_slots()
    depth = hz_r9.load_depth()
    bad = []
    for t, s in list(slots.items()) + [(k, {'cost_col': hz_r9._int(v.get('cost_col'))}) for k, v in depth.items()]:
        cc = ta.get(t, {}).get('x')
        if cc != s['cost_col']:
            bad.append('%s slots %s refs %s' % (t, s['cost_col'], cc))
    print('cost_col of SLOTS_R9 / TECH_DEPTH_R9 vs the frozen cost column in base A: %d differ %s'
          % (len(bad), '; '.join(bad[:6])))
    dis = [t for t in list(slots) + list(depth) if not ta.get(t, {}).get('enabled')]
    print('slot / depth technologies not enabled in the installed game: %d %s' % (len(dis), ' '.join(dis[:6])))


if __name__ == '__main__':
    main()
