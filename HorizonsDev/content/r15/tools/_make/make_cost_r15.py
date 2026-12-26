# one-off: content\r14\tools\cost_r14.py -> content\r15\tools\cost_r15.py (round-15 facts + projects x8)
import io, os
HERE = os.path.dirname(os.path.abspath(__file__))
T15 = os.path.dirname(HERE)
SRC = os.path.join(os.path.dirname(os.path.dirname(T15)), 'r14', 'tools', 'cost_r14.py')
s = io.open(SRC, encoding='utf-8').read()
REPL = [
    ('House prices and wonder strength for round 14 (r14-tools, 2026-12-05).',
     'House prices and wonder strength for round 15 (2026-12-06; a copy of content\\\\r14\\\\tools\\\\cost_r14.py).'),
    ("<kind> <TECH>                        one price: kind = REG | NW | WW | CAPSTONE (prints iCost)",
     "<kind> <TECH>                        one price: kind = REG | NW | WW | CAPSTONE | PROJECT (prints iCost)"),
    ("every building of a staged batch: iCost against the house",
     "every building and project of a staged batch: iCost against the house"),
    ('ordinary x1, National Wonder (and capstone) x2, World Wonder x6 (PRIMER_R11 3 "Costs", 4.2, 4.3).',
     'ordinary x1, National Wonder (and capstone) x2, World Wonder x6, project x8 (PRIMER_R11 3 "Costs", 4.2, 4.3, 4.13).'),
    ('hz_refs_r14.json', 'hz_refs_r15.json'),
    ('round-14 planned technology', 'round-15 planned technology'),
    ('content\\\\r14\\\\plan\\\\techs_r14.tsv', 'content\\\\r15\\\\plan\\\\techs_r15.tsv'),
    ('content\\\\r14\\\\tools', 'content\\\\r15\\\\tools'),
    ('(ROUND14_GUIDE 4.3, HZ', '(ROUND14_GUIDE "House numbers", HZ'),
    ('validate_r14 runs', 'validate_r15 runs'),
    ("MULT = {'REG': 1, 'NW': 2, 'CAPSTONE': 2, 'WW': 6}", "MULT = {'REG': 1, 'NW': 2, 'CAPSTONE': 2, 'WW': 6, 'PROJECT': 8}"),
    ('import hz_r14  # noqa: E402', 'import hz_r15  # noqa: E402'),
    ('hz_r14.', 'hz_r15.'),
    ('STAGING14', 'STAGING15'),
    ("'round-14 plan'", "'round-15 plan'"),
    ('neither live nor in plan\\\\techs_r14.tsv', 'neither live nor in plan\\\\techs_r15.tsv'),
    ('no round-14 home (DECISIONS_R14 7)', 'no round-15 home (DECISIONS_R15 4)'),
    ("'  ordinary iCost %d | National Wonder %d | World Wonder %d | capstone (national) %d'\n          % (base, 2 * base, 6 * base, 2 * base))",
     "'  ordinary iCost %d | National Wonder %d | World Wonder %d | capstone (national) %d | project %d'\n          % (base, 2 * base, 6 * base, 2 * base, 8 * base))"),
    ('python build_refs_r14.py', 'python -B build_refs_r15.py'),
    ('python cost_r14.py %s', 'python -B cost_r15.py %s'),
]
for a, b in REPL:
    if a not in s:
        raise SystemExit('anchor missing: %r' % a)
    s = s.replace(a, b)
# projects: priced at x8 of their TechPrereq's cost column (checked in check())
a = "    if warn:\n        print('%d CAPSTONE-LOW"
b = ("    for t, (k, p) in sorted(staged_projects([folder]).items()):\n"
     "        tech = W.text(k.get('TechPrereq'))\n"
     "        info = tech_info(tech) if tech else None\n"
     "        cost = W.num(k, 'iCost')\n"
     "        if info is None or info[1] is None:\n"
     "            print('?     %-44s PRJ: technology %s has no cost_col' % (t, tech or '-'))\n"
     "            continue\n"
     "        want = refs()['cost_base'].get(info[1], 0) * MULT['PROJECT']\n"
     "        ok = cost == want\n"
     "        if not ok:\n"
     "            bad += 1\n"
     "        print('%s %-44s PRJ %-28s col %-4s cost_col %-4s iCost %-6d house %-6d (project x8)' % (\n"
     "            'ok   ' if ok else 'PRICE', t, tech, info[0], info[1], cost, want))\n"
     + a)
assert s.count(a) == 1
s = s.replace(a, b)
a = "def check(folder):"
b = ('def staged_projects(dirs):\n'
     '    """Type -> (kids dict, file) of every ProjectInfo under the folders"""\n'
     '    out = {}\n'
     '    for d in dirs:\n'
     '        for base, ds, fs in os.walk(d):\n'
     "            ds[:] = [x for x in ds if not x.startswith('_')]\n"
     '            for f in fs:\n'
     "                if f.lower().endswith('_civ4projectinfo.xml') or f.lower().endswith('_civ4projectinfos.xml'):\n"
     '                    try:\n'
     '                        root = ET.parse(os.path.join(base, f)).getroot()\n'
     '                    except ET.ParseError as e:\n'
     "                        print('PARSE ERROR %s: %s' % (f, e))\n"
     '                        continue\n'
     '                    for b in root.iter():\n'
     "                        if local(b.tag) == 'ProjectInfo':\n"
     '                            k = W.kids(b)\n'
     "                            t = W.text(k.get('Type'))\n"
     '                            if t:\n'
     '                                out.setdefault(t, (k, os.path.join(base, f)))\n'
     '    return out\n\n\n' + a)
s = s.replace(a, b)
s = s.replace("print('%d building(s) in %s; %d PRICE / WEAK line(s)' % (len(mine), folder, bad))",
              "print('%d building(s), %d project(s) in %s; %d PRICE / WEAK line(s)' % (len(mine), len(staged_projects([folder])), folder, bad))")
io.open(os.path.join(T15, 'cost_r15.py'), 'w', encoding='utf-8', newline='\n').write(s)
print('wrote cost_r15.py')
