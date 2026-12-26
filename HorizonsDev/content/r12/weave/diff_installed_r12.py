# -*- coding: utf-8 -*-
"""diff_installed_r12.py - the proof lines of the round-12 weave against the INSTALLED game (read only).

    python diff_installed_r12.py          -> diff_installed_last.txt (and stdout); exit 1 on a difference in columns 1-26

1. Builds the emitted core file on a SCRATCH copy (weave\\_diff\\root: the pristine pre-horizons backup + out\\'s
   apply_core_patch_techs.py apply --no-module-check) and compares it, TechInfo by TechInfo (raw entry text), with the
   INSTALLED <mod>\\Assets\\XML\\Technologies\\CIV4TechInfos.xml.  Every entry whose installed iGridX is 1..CUTOFF_COL
   must be byte-identical (rule: no tech at column 26 or earlier changes in any way); every other difference is listed.
2. Compares the emitted module file out\\Horizons_TX_CIV4TechInfos.xml with the INSTALLED module file, entry by entry:
   new Types, changed Types (with the changed child tags), Types lost (must be none).
Nothing under Assets is written; the scratch folder is deleted at the end.
"""
import os
import re
import shutil
import subprocess
import sys

import weave_conf as conf

HERE = conf.HERE
MOD = conf.MOD
LIVE_CORE = os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')
LIVE_BAK = LIVE_CORE + '.pre-horizons.bak'
LIVE_MODULE = os.path.join(MOD, 'Assets', 'Modules', 'Horizons', conf.MODULE_XML)
OUT = conf.OUT
SCR = os.path.join(HERE, '_diff')
LOG = os.path.join(HERE, 'diff_installed_last.txt')
ENTRY = re.compile(r'<TechInfo>.*?</TechInfo>', re.S)
COMMENT = re.compile(r'<!--.*?-->', re.S)


def entries(path):
    raw = open(path, encoding='utf-8', errors='replace').read()
    raw = COMMENT.sub(lambda m: ' ' * len(m.group(0)), raw)       # blank comments, same length (rule 4)
    out = {}
    order = []
    for m in ENTRY.finditer(raw):
        e = m.group(0)
        t = re.search(r'<Type>\s*(\w+)\s*</Type>', e).group(1)
        out[t] = e
        order.append(t)
    return out, order


def tag(e, name):
    m = re.search(r'<%s>\s*([^<]*?)\s*</%s>' % (name, name), e)
    return m.group(1) if m else None


def lists(e, outer):
    m = re.search(r'<%s>(.*?)</%s>' % (outer, outer), e, re.S)
    return re.findall(r'<PrereqTech>\s*(\w+)\s*</PrereqTech>', m.group(1)) if m else []


def children(e):
    """tag -> text of the direct children (nested lists flattened to their text)."""
    body = e[len('<TechInfo>'):-len('</TechInfo>')]
    out = {}
    for m in re.finditer(r'<(\w+)>(.*?)</\1>', body, re.S):
        out[m.group(1)] = re.sub(r'\s+', ' ', m.group(2)).strip()
    return out


def main():
    lines = []

    def say(s=''):
        lines.append(s)
        print(s)
    if os.path.isdir(SCR):
        shutil.rmtree(SCR)
    tdir = os.path.join(SCR, 'root', 'Assets', 'XML', 'Technologies')
    os.makedirs(tdir)
    shutil.copyfile(LIVE_BAK, os.path.join(tdir, 'CIV4TechInfos.xml'))
    r = subprocess.run([sys.executable, os.path.join(OUT, 'apply_core_patch_techs.py'), 'apply', '--root',
                        os.path.join(SCR, 'root'), '--no-module-check'], capture_output=True, text=True)
    say('scratch apply: exit %d %s' % (r.returncode, (r.stdout.strip().splitlines() or [''])[-1][:160]))
    emitted, eorder = entries(os.path.join(tdir, 'CIV4TechInfos.xml'))
    live, lorder = entries(LIVE_CORE)
    say('core entries: installed %d, emitted %d; same Types in the same order: %s'
        % (len(live), len(emitted), lorder == eorder))
    cut = conf.CUTOFF_COL
    bad = 0
    n_cut = 0
    changed = []
    for t in lorder:
        a, b = live[t], emitted.get(t)
        x = int(tag(a, 'iGridX') or 0)
        if 1 <= x <= cut:
            n_cut += 1
            if a != b:
                bad += 1
                say('DIFFERENCE at column %d: %s' % (x, t))
        elif a != b:
            changed.append((t, x, a, b))
    say('columns 1-%d: %d installed core entries, %d differences (raw entry text, comments blanked)' % (cut, n_cut, bad))
    say('core entries that change (all right of column %d): %d' % (cut, len(changed)))
    for t, x, a, b in changed:
        d = []
        for outer in ('OrPreReqs', 'AndPreReqs'):
            la, lb = lists(a, outer), lists(b, outer)
            if la != lb:
                d.append('%s %s -> %s' % (outer, ' '.join(la) or '-', ' '.join(lb) or '-'))
        ca, cb = children(a), children(b)
        other = [k for k in set(ca) | set(cb) if k not in ('OrPreReqs', 'AndPreReqs') and ca.get(k) != cb.get(k)]
        if other:
            d.append('OTHER TAGS CHANGED: %s' % ', '.join(sorted(other)))
        say('   %-40s x=%3d  %s' % (t, x, '; '.join(d)))
    # module file
    me, morder = entries(os.path.join(OUT, conf.MODULE_XML))
    ml, mlorder = entries(LIVE_MODULE)
    lost = [t for t in ml if t not in me]
    new = [t for t in morder if t not in ml]
    say('')
    say('module file: installed %d entries, emitted %d; new %d, lost %d' % (len(ml), len(me), len(new), len(lost)))
    for t in lost:
        say('   LOST %s' % t)
        bad += 1
    for t in mlorder:
        if t in me and ml[t] != me[t]:
            ca, cb = children(ml[t]), children(me[t])
            d = []
            for outer in ('OrPreReqs', 'AndPreReqs'):
                la, lb = lists(ml[t], outer), lists(me[t], outer)
                if la != lb:
                    d.append('%s %s -> %s' % (outer, ' '.join(la) or '-', ' '.join(lb) or '-'))
            other = [k for k in set(ca) | set(cb) if k not in ('OrPreReqs', 'AndPreReqs') and ca.get(k) != cb.get(k)]
            if other:
                d.append('OTHER TAGS CHANGED: %s' % ', '.join(sorted(other)))
            x = int(tag(ml[t], 'iGridX') or 0)
            if x <= cut:
                bad += 1
                d.append('AT OR BEFORE THE CUT-OFF')
            say('   changed %-40s x=%3d  %s' % (t, x, '; '.join(d)))
    for t in new:
        e = me[t]
        say('   new     %-40s (%s,%s) cost %s %s  OR %s  AND %s' % (t, tag(e, 'iGridX'), tag(e, 'iGridY'), tag(e, 'iCost'),
                                                                 tag(e, 'Era'), ' '.join(lists(e, 'OrPreReqs')),
                                                                 ' '.join(lists(e, 'AndPreReqs')) or '-'))
    shutil.rmtree(SCR)
    say('')
    say('RESULT: %s' % ('columns 1-%d identical to the installed game; no installed Type lost' % cut if not bad else
                        '%d PROBLEMS' % bad))
    open(LOG, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
