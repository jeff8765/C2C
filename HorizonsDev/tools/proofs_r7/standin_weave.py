# -*- coding: utf-8 -*-
"""Round 7 tool proofs: a STAND-IN for the output of `content/r7/weave/techweave.py emit`.

    python tools/proofs_r7/standin_weave.py <out dir> [--only N | --only TECH_HZ_A,TECH_HZ_B,...] [--break KIND]

Writes into <out dir> (never into content/r7/weave/out - that folder belongs to the tech-tree architect):
    Horizons_TX_CIV4TechInfos.xml     one entry per new technology of content/r7/TECH_PLAN_R7.tsv (minimal safe entry
                                      of ENGINE_FACTS_R7_TECH (c); texts and buttons are only named)
    apply_core_patch_techs.py         check | apply | revert [--root <mod root>] - rewrites
                                      Assets/XML/Technologies/CIV4TechInfos.xml from its backup
                                      CIV4TechInfos.xml.pre-horizons.bak: the grid columns of weave/grid_after.tsv and
                                      the prerequisite lists of weave/changes_existing.tsv; revert = the backup, byte
                                      for byte, and the backup removed
It exists so that the install tools can be built and proven before the real emit step is there, and it follows the
same contract. It is NOT the weave: no rule of the weave is checked here, only that the result is well-formed.

  --only N            the first N new technologies of the plan (a small probe); --only <types> names them
                      (prerequisites on new technologies outside the set are dropped; an existing technology keeps
                      its old lists unless every new technology its new lists name is in the set)
  --break dangling    the patch makes a core technology require TECH_HZ_NOT_THERE   (negative test: crash state)
  --break revert      the script's revert leaves the file patched                   (negative test)
  --break apply       the script's apply exits 1 without changing anything          (negative test)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(HERE))
R7 = os.path.join(HZ, 'content', 'r7')
ERA = {'STELLAR': 'GALACTIC'}
ASSET = {'PREHISTORIC': 4, 'ANCIENT': 8, 'CLASSICAL': 16, 'MEDIEVAL': 24, 'RENAISSANCE': 32, 'INDUSTRIAL': 40}


def tsv(path):
    lines = [l for l in open(path, encoding='utf-8-sig').read().splitlines() if l.strip() and not l.startswith('#')]
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t') + [''] * len(head))) for l in lines[1:]]


SCRIPT = r'''# -*- coding: utf-8 -*-
"""STAND-IN core patch of the tech file (written by HorizonsDev/tools/proofs_r7/standin_weave.py - not the weave).

    python apply_core_patch_techs.py check | apply | revert [--root <mod root>]
"""
import json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REL = 'Assets/XML/Technologies/CIV4TechInfos.xml'
BAK = '.pre-horizons.bak'
BREAK = %(brk)r
MOD = %(mod)r
EDITS = json.loads(%(edits)r)      # {type: {"x": new iGridX or null, "or": [...] or null, "and": [...] or null}}


def game_running():
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'],
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return None
    return 'civ4beyondsword.exe' in out.lower()


def is_live(root):
    return os.path.isdir(os.path.join(root, 'HorizonsDev'))      # the mod itself; sandbox copies never hold HorizonsDev


def patched(text):
    """The original text with every edit applied; (new text, number of entries changed, problems)."""
    out, pos, n, problems, seen = [], 0, 0, [], set()
    for m in re.finditer(r'\t\t<TechInfo>[^\n]*\n.*?\t\t</TechInfo>[^\n]*\n', text, re.S):     # marker comments may follow a tag
        entry = m.group(0)
        t = re.search(r'<Type>([A-Z0-9_]+)</Type>', entry).group(1)
        e = EDITS.get(t)
        if e:
            seen.add(t)
            new = entry
            if '<bDisable>1</bDisable>' in entry:
                problems.append('%%s is disabled - not touched' %% t)
                e = None
        if e:
            if e.get('x') is not None:
                new, k = re.subn(r'<iGridX>-?\d+</iGridX>', '<iGridX>%%d</iGridX>' %% e['x'], new)
                if k != 1:
                    problems.append('%%s: <iGridX> found %%d times' %% (t, k))
            if e.get('or') is not None or e.get('and') is not None:
                blocks = list(re.finditer(r'\t\t\t<(OrPreReqs|AndPreReqs)>[^\n]*\n.*?\t\t\t</\1>[^\n]*\n|\t\t\t<(?:OrPreReqs|AndPreReqs)/>[^\n]*\n', new, re.S))
                cur = {'OrPreReqs': None, 'AndPreReqs': None}
                for b in blocks:
                    cur[b.group(1) or re.search(r'<(\w+)/>', b.group(0)).group(1)] = re.findall(r'<PrereqTech>([^<]*)</PrereqTech>', b.group(0))
                want = {'OrPreReqs': e['or'] if e.get('or') is not None else cur['OrPreReqs'],
                        'AndPreReqs': e['and'] if e.get('and') is not None else cur['AndPreReqs']}
                at = blocks[0].start() if blocks else (new.index('\t\t\t<Quote>') if '\t\t\t<Quote>' in new else new.rindex('\t\t</TechInfo>'))
                for b in reversed(blocks):
                    new = new[:b.start()] + new[b.end():]
                ins = ''
                for tag in ('OrPreReqs', 'AndPreReqs'):
                    if want[tag]:
                        ins += '\t\t\t<%%s>\n%%s\t\t\t</%%s>\n' %% (tag, ''.join('\t\t\t\t<PrereqTech>%%s</PrereqTech>\n' %% p for p in want[tag]), tag)
                new = new[:at] + ins + new[at:]
            if new != entry:
                n += 1
            entry = new
        out.append(text[pos:m.start()])
        out.append(entry)
        pos = m.end()
    out.append(text[pos:])
    for t in sorted(set(EDITS) - seen):
        problems.append('%%s is not in the core tech file' %% t)
    return ''.join(out), n, problems


def main(argv):
    args = list(argv)
    root = MOD
    if '--root' in args:
        i = args.index('--root')
        root = args[i + 1]
        del args[i:i + 2]
    mode = args[0] if args else 'check'
    path = os.path.join(root, REL.replace('/', os.sep))
    bak = path + BAK
    print('mod root: %%s' %% root)
    if not os.path.isfile(path):
        print('%%s: FILE NOT FOUND' %% REL)
        return 1
    if mode in ('apply', 'revert') and is_live(root) and game_running() is not False:
        print('REFUSED: Civ4BeyondSword.exe is running (or cannot tell)')
        return 2
    live = open(path, 'rb').read()
    base = open(bak, 'rb').read() if os.path.isfile(bak) else live
    text = base.decode('utf-8')
    if '\r\n' in text:
        print('%%s: CRLF line ends - this script expects the LF file' %% REL)
        return 1
    new, n, problems = patched(text)
    data = new.encode('utf-8')
    for p in problems:
        print('PROBLEM %%s' %% p)
    state = 'applied' if live == data and os.path.isfile(bak) else ('pending' if live == base else 'DIFFERS from both the original and the patched file')
    print('%%s: %%d of %%d edits change an entry; state: %%s; backup: %%s' %% (REL, n, len(EDITS), state, 'exists' if os.path.isfile(bak) else 'none yet'))
    if mode == 'check':
        return 1 if problems else 0
    if mode == 'apply':
        if problems or BREAK == 'apply':
            print('NOT APPLIED - nothing was changed')
            return 1
        if not os.path.isfile(bak):
            shutil.copy2(path, bak)
            print('backup %%s created' %% os.path.basename(bak))
        tmp = path + '.hz-tmp'
        open(tmp, 'wb').write(data)
        os.replace(tmp, path)
        print('%%s: patched (%%d bytes)' %% (REL, len(data)))
        return 0
    if mode == 'revert':
        if not os.path.isfile(bak):
            print('%%s: no backup - nothing to revert' %% REL)
            return 0
        if BREAK == 'revert':
            print('%%s: (stand-in, --break revert) left as it is' %% REL)
            return 0
        tmp = path + '.hz-tmp'
        shutil.copy2(bak, tmp)
        os.replace(tmp, path)
        os.remove(bak)
        print('%%s: restored from its backup; backup removed' %% REL)
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
'''


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    if not args:
        raise SystemExit(__doc__)
    out = args[0]
    only = argv[argv.index('--only') + 1] if '--only' in argv else None
    brk = argv[argv.index('--break') + 1] if '--break' in argv else ''
    if os.path.normcase(os.path.abspath(out)) == os.path.normcase(os.path.join(R7, 'weave', 'out')):
        raise SystemExit('refusing to write the stand-in into content/r7/weave/out (the architect\'s folder)')
    plan = tsv(os.path.join(R7, 'TECH_PLAN_R7.tsv'))
    if only:
        if only.isdigit():
            plan = plan[:int(only)]
        else:
            want = set(only.split(','))
            plan = [r for r in plan if r['type'] in want]
    new_types = set(r['type'] for r in plan)
    all_new = set(r['type'] for r in tsv(os.path.join(R7, 'TECH_PLAN_R7.tsv')))
    keep = lambda names: [n for n in names if n not in all_new or n in new_types]
    x = ['<?xml version=\'1.0\' encoding=\'UTF-8\'?>\n<!-- STAND-IN tech file written by HorizonsDev/tools/proofs_r7/standin_weave.py '
         '(tool proofs only; the real file comes from content/r7/weave/techweave.py emit) -->\n'
         '<Civ4TechInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TechnologiesSchema.xml">\n\t<TechInfos>\n']
    for r in plan:
        era = r['era'].strip().upper()
        era = ERA.get(era, era)
        t = r['type']
        ors, ands = keep(r['or'].split()), keep(r['and'].split())
        x.append('\t\t<TechInfo>\n\t\t\t<Type>%s</Type>\n\t\t\t<Description>TXT_KEY_%s</Description>\n'
                 '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>\n\t\t\t<Advisor>ADVISOR_SCIENCE</Advisor>\n'
                 '\t\t\t<iCost>%s</iCost>\n\t\t\t<Era>C2C_ERA_%s</Era>\n\t\t\t<iAsset>%d</iAsset>\n\t\t\t<bTrade>1</bTrade>\n'
                 '\t\t\t<iGridX>%s</iGridX>\n\t\t\t<iGridY>%s</iGridY>\n'
                 '\t\t\t<Flavors>\n\t\t\t\t<Flavor>\n\t\t\t\t\t<FlavorType>FLAVOR_SCIENCE</FlavorType>\n\t\t\t\t\t<iFlavor>5</iFlavor>\n'
                 '\t\t\t\t</Flavor>\n\t\t\t</Flavors>\n' % (t, t, t, r['cost'], era, ASSET.get(era, 48), r['x_new'], r['y']))
        for tag, names in (('OrPreReqs', ors), ('AndPreReqs', ands)):
            if names:
                x.append('\t\t\t<%s>\n%s\t\t\t</%s>\n' % (tag, ''.join('\t\t\t\t<PrereqTech>%s</PrereqTech>\n' % n for n in names), tag))
        x.append('\t\t\t<Quote>TXT_KEY_%s_QUOTE</Quote>\n\t\t\t<Sound>AS2D_TECH_GENERIC</Sound>\n\t\t\t<SoundMP>AS2D_TECH_GENERIC</SoundMP>\n'
                 '\t\t\t<Button>Art/Interface/Buttons/Horizons/hz_tech_%s.dds</Button>\n\t\t</TechInfo>\n' % (t, t[len('TECH_HZ_'):].lower()))
    x.append('\t</TechInfos>\n</Civ4TechInfos>\n')
    edits = {}
    graph = dict((r['type'], r) for r in tsv(os.path.join(R7, 'tech_graph.tsv')))
    for r in tsv(os.path.join(R7, 'weave', 'grid_after.tsv')):
        g = graph.get(r['type'])
        if g is None or g['disabled'].strip() != '0':
            continue                                    # new technologies and the disabled ones are not core edits
        if r['x_new'] != r['x_old']:
            edits.setdefault(r['type'], {})['x'] = int(r['x_new'])
    for r in tsv(os.path.join(R7, 'weave', 'changes_existing.tsv')):
        names = r['new_or'].split() + r['new_and'].split()
        if any(n in all_new and n not in new_types for n in names):
            continue                                    # a probe subset: this technology keeps its old lists
        if r['new_or'].split() != r['old_or'].split() or r['new_and'].split() != r['old_and'].split():
            e = edits.setdefault(r['type'], {})
            e['or'], e['and'] = r['new_or'].split(), r['new_and'].split()
    if brk == 'dangling':
        first = sorted(edits)[0]
        e = edits[first]
        cur = e['and'] if e.get('and') is not None else graph[first]['and'].split()
        e['and'] = list(cur) + ['TECH_HZ_NOT_THERE']
        e.setdefault('or', None)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'Horizons_TX_CIV4TechInfos.xml'), 'w', encoding='ascii', newline='\n') as f:
        f.write(''.join(x))
    # the placeholder texts: every text key of the new technologies (the thread batches bring the real ones)
    ph = ['<?xml version=\'1.0\' encoding=\'UTF-8\'?>\n<!-- STAND-IN placeholder texts (tool proofs) -->\n<Civ4GameText xmlns="http://www.firaxis.com" '
          'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">\n']
    for r in plan:
        for suffix, val in (('', r['name']), ('_PEDIA', 'Placeholder.'), ('_QUOTE', 'Placeholder.'), ('_STRATEGY', 'Placeholder.')):
            ph.append('\t<TEXT>\n\t\t<Tag>TXT_KEY_%s%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % (r['type'], suffix, val))
    ph.append('</Civ4GameText>\n')
    with open(os.path.join(out, 'Horizons_TX_placeholder_CIV4GameText.xml'), 'w', encoding='ascii', newline='\n') as f:
        f.write(''.join(ph))
    with open(os.path.join(out, 'apply_core_patch_techs.py'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(SCRIPT % {'edits': json.dumps(edits, sort_keys=True), 'brk': brk, 'mod': os.path.dirname(HZ)})
    print('stand-in weave output in %s: %d new technologies, %d core technologies edited (%d grid shifts, %d prerequisite '
          'changes)%s' % (out, len(plan), len(edits), sum(1 for e in edits.values() if e.get('x') is not None),
                          sum(1 for e in edits.values() if e.get('or') is not None or e.get('and') is not None),
                          ('; BROKEN on purpose: ' + brk) if brk else ''))


if __name__ == '__main__':
    main(sys.argv[1:])
