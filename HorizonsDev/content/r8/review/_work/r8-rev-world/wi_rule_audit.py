# Audit of WI's rule proof: re-run rule_wi.check() with the live candidates restricted to improvements that are valid
# on a PLAIN plot without help (no irrigation requirement, no river requirement, not peak-only, no feature required,
# no bonus required) and list, per WI improvement, which live improvements carry the "better" side of the proof
# together with their constraint flags.
import os
import sys

WI = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\staging\WI\_work"
sys.path.insert(0, WI)
os.chdir(WI)
import competitors as C  # noqa: E402
import rule_wi as RW      # noqa: E402

D = C.D
FLAGS = ('reqirr', 'peakimp', 'reqfeat', 'notonbonus', 'nofresh', 'fresh', 'hills', 'outside', 'flat', 'nbonus')


def flags(imp):
    v = D['imp'][imp]
    return {k: v.get(k) for k in FLAGS if v.get(k) not in (None, '', '0', 0)}


# 1. the constraint flags of every live candidate on every WI terrain
seen = set()
import wi_numbers as N  # noqa: E402
for m in N.IMPS:
    for ter in m['terrains']:
        for imp in C.candidates(ter):
            if imp in seen:
                continue
            seen.add(imp)
            f = flags(imp)
            extra = [t for t in D['imp'][imp]['tags'] if t.startswith('bRequires') or t in ('bPeakImprovement',
                                                                                          'bNotOnAnyBonus',
                                                                                          'iMinimumDistance',
                                                                                          'PrereqNatureYields')]
            if f.get('reqirr') or f.get('peakimp') or extra:
                print('CONSTRAINED %-40s %s %s' % (imp, f, extra))

# 2. re-run the proof with the constrained candidates removed (worst case: they are not valid on the plot)
_orig = C.candidates


def strict(terrain):
    out = []
    for imp in _orig(terrain):
        v = D['imp'][imp]
        if v.get('reqirr') == '1' or v.get('peakimp') == '1':
            continue
        if any(t.startswith('bRequiresRiver') for t in v['tags']):
            continue
        out.append(imp)
    return out


RW.C.candidates = strict
probs, rep = RW.check()
for p in probs:
    print('STRICT RULE', p)
print('\n'.join(rep))
print('STRICT RULE PROBLEMS %d' % len(probs))
