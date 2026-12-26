"""RZ probe (read-only): live astronomy content by live column. usage: probe_names.py <listfile> <out>"""
import io, json, os, sys, re
HZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
rows = []
for ln in io.open(sys.argv[1], encoding='utf-8'):
    p = ln.rstrip('\n').split('|')
    if len(p) < 4:
        continue
    t, n, b, tech = p[:4]
    i = R['techs'].get(tech)
    if not i or not i.get('enabled'):
        continue
    rows.append((i['gx'], t, n, b, tech))
rows.sort()
with io.open(sys.argv[2], 'w', encoding='utf-8') as f:
    for gx, t, n, b, tech in rows:
        f.write('%3d %-44s %-42s %-3s %s\n' % (gx, t[:44], n[:42], b, tech[5:]))
print(len(rows))
