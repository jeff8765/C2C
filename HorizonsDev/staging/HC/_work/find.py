# python find.py REGEX [REGEX ...]   -> live buildings whose Type or English name matches (case-insensitive)
# python find.py --tech TECH_X [...]  -> live buildings whose effective tech is TECH_X
import csv, sys, os, re
S = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
rows = list(csv.DictReader(open(os.path.join(S, 'survey', 'buildings_all.tsv'), encoding='utf-8'), delimiter='\t'))
args = sys.argv[1:]
bytech = False
if args and args[0] == '--tech':
    bytech = True
    args = args[1:]
for a in args:
    print('== ' + a)
    if bytech:
        sel = [r for r in rows if r['EffTech'] == a or r['PrereqTech'] == a or a in (r['TechTypes(extra AND techs)'] or '')]
    else:
        rx = re.compile(a, re.I)
        sel = [r for r in rows if rx.search(r['Type']) or rx.search(r['EnglishName'])]
    sel.sort(key=lambda r: (int(r['EffGridX'] or -1), r['Type']))
    for r in sel:
        src = r['SourceFile'].replace('/', os.sep).split(os.sep)[-1].replace('_CIV4BuildingInfos.xml', '')
        print('  %-44s %-34s %-3s %-8s %-28s x%-4s cost=%-6s obs=%-28s %s %s' % (
            r['Type'], r['EnglishName'].encode('ascii', 'replace').decode()[:34], r['Class'], r['SubClass'], r['EffTech'], r['EffGridX'], r['iCost'], r['ObsoleteTech'],
            src, ('rel=' + (r['PrereqReligion'] or r['ReligionType'])) if (r['PrereqReligion'] or r['ReligionType']) else ''))
