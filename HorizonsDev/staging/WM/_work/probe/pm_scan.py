"""Read-only: for each improvement named, every live file (core + loaded modules, load order) that holds an entry of
it, whether the entry carries PropertyManipulators, and whether that block equals the core block (whitespace-normalised)."""
import os, re, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bonus_tables import files_for  # noqa: E402

IMPS = sys.argv[1:]


def blank(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)


def norm(s):
    return re.sub(r'\s+', '', s or '')


core = {}
for f in files_for(r"CIV4ImprovementInfos\.xml$"):
    raw = open(f, encoding='utf-8', errors='replace').read()
    bl = blank(raw)
    for m in re.finditer(r'<ImprovementInfo>(.*?)</ImprovementInfo>', bl, flags=re.S):
        body = m.group(1)
        t = re.search(r'<Type>(\w+)</Type>', body)
        if not t or t.group(1) not in IMPS:
            continue
        pm = re.search(r'<PropertyManipulators>.*?</PropertyManipulators>', body, flags=re.S)
        rel = os.path.relpath(f, os.path.join(os.path.dirname(f), '..', '..', '..'))
        tags = sorted(set(re.findall(r'^\s*<(\w+)[ >/]', body, flags=re.M)))
        key = t.group(1)
        blk = pm.group(0) if pm else None
        if key not in core:
            core[key] = blk
            same = 'CORE'
        else:
            same = 'same as core' if norm(blk) == norm(core[key]) else ('NONE' if blk is None else 'DIFFERENT')
        print('%-34s %-70s PM=%-12s top tags: %s' % (key, rel[-70:], same if blk is not None or same == 'CORE' else 'absent',
                                                      ','.join(x for x in tags if x in ('Type', 'PropertyManipulators', 'BonusTypeStructs', 'bForceOverwrite'))))
