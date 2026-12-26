# -*- coding: utf-8 -*-
"""Generates batch FG: the in-game guide to round 17 "Mosaic" (Civilopedia, Concepts: "Mosaic 1 - The round" and one
page per era, split in two where an era is long) and its loading-screen hints - on the model of tools/gen_dx.py /
gen_ky.py (r17-tools, Stage B 2026-12-19).

    python -B gen_fg.py            write content/r17/staging/FG (the authors' tree; the mirror follows by
                                   sync_staging_r17.py)
    python -B gen_fg.py --check    build in memory, compare with the staged files (exit 1 when they differ)

Reads AT RUN TIME (no number is typed into this script; run it again after any batch changes):
    content/r17/BATCHES_R17.tsv                  the eleven infill batches
    content/r17/staging/<B> BuildingInfos        Type, PrereqTech, class (iMaxGlobalInstances / iMaxPlayerInstances),
                                                 MapCategoryTypes, Description / Strategy keys
    content/r17/staging/<B> GameText             the English name and the one-line strategy of each item
    content/r17/tools/hz_refs_r17.json           each technology's era and live column
    content/r17/tools/names_existing_r17.tsv     display names of technologies and eras
    content/r17/research/thin_techs_r17.tsv      the plan (number of thin technologies)
and writes
    staging/FG/Modules/Horizons/Horizons_FG_CIV4NewConceptInfos.xml    CONCEPT_HZ_MOSAIC_OVERVIEW + one per era page
    staging/FG/Modules/Horizons/Horizons_FG_CIV4Hints.xml              one hint for the round + one per era
    staging/FG/XML/GameText/Modules/Horizons/Horizons_FG_CIV4GameText.xml
    staging/FG/_work/notes_FG.md, staging/FG/_work/art_FG.tsv (header only: the guide has no picture)
A value that cannot be read stops the run. ASCII only, no percent sign, no ':' in a Description.
"""
import csv
import io
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.dirname(HERE)
STAGING = os.environ.get('HZ_R17_STAGING') or os.path.join(R17, 'staging')
FG = os.path.join(STAGING, 'FG')
OUT_M = os.path.join(FG, 'Modules', 'Horizons')
OUT_T = os.path.join(FG, 'XML', 'GameText', 'Modules', 'Horizons')
PAGE_LIMIT = 8000
P, NL, BU = '[PARAGRAPH:2]', '[NEWLINE]', '[ICON_BULLET]'
ERAS = ['C2C_ERA_PREHISTORIC', 'C2C_ERA_ANCIENT', 'C2C_ERA_CLASSICAL', 'C2C_ERA_MEDIEVAL', 'C2C_ERA_RENAISSANCE',
        'C2C_ERA_INDUSTRIAL', 'C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION', 'C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN',
        'C2C_ERA_GALACTIC', 'C2C_ERA_COSMIC', 'C2C_ERA_TRANSCENDENT', 'C2C_ERA_FUTURE']
PLACE = {'MAPCATEGORY_CISLUNAR': 'in cislunar space', 'MAPCATEGORY_LUNAR': 'on the Moon', 'MAPCATEGORY_MARTIAN': 'on Mars',
         'MAPCATEGORY_SOLAR_SYSTEM': 'across the Solar System', 'MAPCATEGORY_VENUSIAN': 'on Venus'}
PLACE_ORDER = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
               'MAPCATEGORY_SOLAR_SYSTEM']
KIND = {'WW': 'World Wonder', 'NW': 'National Wonder', 'REG': 'building'}


def die(msg):
    raise SystemExit('gen_fg: ' + msg)


def ln(t):
    return t.split('}')[-1] if isinstance(t, str) else ''


def codes():
    with open(os.path.join(R17, 'BATCHES_R17.tsv'), encoding='utf-8-sig', newline='') as f:
        return [r['code'].strip() for r in csv.DictReader(f, delimiter='\t') if r.get('group', '').strip() == 'infill']


def texts(b):
    out = {}
    for p in sorted(os.listdir(os.path.join(STAGING, b, 'XML', 'GameText', 'Modules', 'Horizons'))):
        for el in ET.parse(os.path.join(STAGING, b, 'XML', 'GameText', 'Modules', 'Horizons', p)).getroot().iter():
            if ln(el.tag) == 'TEXT':
                k = dict((ln(c.tag), (c.text or '').strip()) for c in el)
                if k.get('Tag'):
                    out[k['Tag']] = k.get('English', '')
    return out


def items():
    refs = json.load(open(os.path.join(HERE, 'hz_refs_r17.json'), encoding='utf-8'))
    out = []
    for b in codes():
        tx = texts(b)
        d = os.path.join(STAGING, b, 'Modules', 'Horizons')
        for f in sorted(os.listdir(d)):
            if not f.lower().endswith('_civ4buildinginfos.xml'):
                continue
            for el in ET.parse(os.path.join(d, f)).getroot().iter():
                if ln(el.tag) != 'BuildingInfo':
                    continue
                k = dict((ln(c.tag), (c.text or '').strip()) for c in el)
                cats = [(c.text or '').strip() for c in el.iter() if ln(c.tag) == 'MapCategoryType']
                t = k.get('Type', '')
                cls = 'WW' if k.get('iMaxGlobalInstances') == '1' else ('NW' if k.get('iMaxPlayerInstances') == '1' else 'REG')
                tech = k.get('PrereqTech', '')
                if tech not in refs['techs']:
                    die('%s %s: PrereqTech %r is no live technology' % (b, t, tech))
                name, strat = tx.get(k.get('Description', '')), tx.get(k.get('Strategy', ''))
                if not name or not strat:
                    die('%s %s: no English name / strategy text' % (b, t))
                out.append(dict(b=b, type=t, cls=cls, tech=tech, era=refs['techs'][tech]['era'],
                                col=refs['techs'][tech]['gx'], name=name, strat=strat, cats=cats))
    if not out:
        die('no staged building')
    return out


def names():
    out = {}
    with open(os.path.join(HERE, 'names_existing_r17.tsv'), encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['kind'] in ('tech', 'era'):
                out.setdefault(r['type'], r['name'])
    return out


def plan_techs():
    with open(os.path.join(R17, 'research', 'thin_techs_r17.tsv'), encoding='utf-8-sig', newline='') as f:
        return set(r['tech'] for r in csv.DictReader(f, delimiter='\t'))


def counts(its):
    c = dict((k, sum(1 for i in its if i['cls'] == k)) for k in ('REG', 'NW', 'WW'))
    return c


def plural(n, one, many):
    return '%d %s' % (n, one if n == 1 else many)


def mix(its):
    c = counts(its)
    return ', '.join(x for x in (plural(c['REG'], 'building', 'buildings'), plural(c['NW'], 'National Wonder', 'National Wonders'),
                                 plural(c['WW'], 'World Wonder', 'World Wonders')) if not x.startswith('0 '))


def join(xs, word='and'):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' ' + word + ' ' + xs[-1]


def where(i):
    pl = [PLACE[c] for c in PLACE_ORDER if c in i['cats']]
    if 'MAPCATEGORY_EARTH' in i['cats'] and pl:
        pl.insert(0, 'on Earth')
    return (' - built %s' % join(pl, 'or')) if pl else ''


def item_line(i):
    return '%s[LINK=%s]%s[\\LINK] (%s%s). %s' % (BU, i['type'], i['name'], KIND[i['cls']], where(i), i['strat'])


def era_blocks(its, nm):
    """[(tech, text)] in column order; each tech's text is its heading + its items (wonders first)."""
    out = []
    for tech in sorted(set(i['tech'] for i in its), key=lambda t: (min(i['col'] for i in its if i['tech'] == t), nm.get(t, t))):
        ti = sorted((i for i in its if i['tech'] == tech), key=lambda i: ({'WW': 0, 'NW': 1, 'REG': 2}[i['cls']], i['name']))
        out.append((tech, '[BOLD][LINK=%s]%s[\\LINK][\\BOLD]%s%s' % (tech, nm[tech], NL, NL.join(item_line(i) for i in ti))))
    return out


def build():
    its = items()
    nm = names()
    for i in its:
        if i['tech'] not in nm:
            die('no display name for %s' % i['tech'])
    eras = [e for e in ERAS if any(i['era'] == e for i in its)]
    for e in eras:
        if e not in nm:
            die('no display name for %s' % e)
    short = dict((e, e.replace('C2C_ERA_', '')) for e in eras)
    techs = set(i['tech'] for i in its)
    plan = plan_techs()
    if not techs <= plan:
        die('items on technologies outside the plan: %s' % ' '.join(sorted(techs - plan)))
    # ---- era pages (split when long)
    pages = []          # (key, title, body)
    no = 2
    for e in eras:
        ei = [i for i in its if i['era'] == e]
        head = ('Round 17 "Mosaic" adds %s to %s of the %s era: %s. Each technology below is listed with what it now '
                'unlocks, in the order of the technology tree; a link opens the item or technology.'
                % (plural(len(ei), 'item', 'items'), plural(len(set(i['tech'] for i in ei)), 'technology', 'technologies'),
                   nm[e], mix(ei)))
        blocks = [txt for t, txt in era_blocks(ei, nm)]
        total = len(head) + sum(len(x) + len(P) for x in blocks)
        n = -(-total // (PAGE_LIMIT - 400))         # pages needed; then fill them evenly
        target = total / float(n)
        parts, cur, size = [], [], len(head)
        for txt in blocks:
            if cur and len(parts) < n - 1 and (size + len(txt) + len(P) > PAGE_LIMIT - 300 or
                                               size + (len(txt) + len(P)) / 2.0 > target):
                parts.append(cur)
                cur, size = [], 60
            cur.append(txt)
            size += len(txt) + len(P)
        parts.append(cur)
        for k, part in enumerate(parts):
            key = short[e] + ('' if k == 0 else '_%d' % (k + 1))
            title = 'Mosaic %d - %s%s' % (no, nm[e], '' if len(parts) == 1 else ' (%d of %d)' % (k + 1, len(parts)))
            body = (head if k == 0 else 'The %s era, continued.' % nm[e]) + P + P.join(part)
            if len(parts) > 1 and k + 1 < len(parts):
                body += P + 'Continued on the next page.'
            pages.append((key, title, body))
            no += 1
    # ---- overview
    c = counts(its)
    spaced = [PLACE[c] for c in PLACE_ORDER if any(c in i['cats'] for i in its)]
    era_lines = []
    for e in eras:
        ei = [i for i in its if i['era'] == e]
        first = [p for p in pages if p[0] == short[e]][0]
        era_lines.append('%s[LINK=CONCEPT_HZ_MOSAIC_%s]%s[\\LINK] - %s on %s' % (
            BU, first[0], first[1], mix(ei), plural(len(set(i['tech'] for i in ei)), 'technology', 'technologies')))
    ov = ('Round 17 of the Horizons pack, "Mosaic", fills in the technologies that unlocked too little. Many '
          'technologies of the tree gave no building worth having, or only one; each of them now unlocks at least two. '
          'The round adds %s to %s: %s.' % (plural(len(its), 'item', 'items'), plural(len(techs), 'technology', 'technologies'),
                                            mix(its)))
    ov += P + ('[BOLD]What changes[\\BOLD]%sOnly buildings. No technology, unit, civic, resource or rule is added or changed, '
               'and no existing building is touched: every new item stands on a technology already in the game, at the '
               'usual price of its place in the tree. None needs a religion, a corporation or a civic; a few need a '
               'resource they cannot exist without, and some work better with one.' % NL)
    ov += P + ('[BOLD]What they are[\\BOLD]%s%sA World Wonder is a real monument, work or feat of its technology\'s age, '
               'built once in the world.%s%sA National Wonder is an institution any nation could found, once per nation.'
               '%s%sAn ordinary building is the place where the technology was put to work - a workshop, a school, a '
               'store, a yard. Most workplaces add production.' % (NL, BU, NL, BU, NL, BU))
    if spaced:
        ov += P + ('[BOLD]Beyond Earth[\\BOLD]%sIn the space eras an item is built where its technology\'s own buildings '
                   'are: on Earth, %s. Its line in the list says where.' % (NL, join(spaced, 'or')))
    ov += P + '[BOLD]The pages, by era[\\BOLD]' + NL + NL.join(era_lines)
    pages.insert(0, ('OVERVIEW', 'Mosaic 1 - The round', ov))
    for key, title, body in pages:
        if len(body) > PAGE_LIMIT:
            die('page %s is %d characters (limit %d)' % (key, len(body), PAGE_LIMIT))
    # ---- hints
    hints = ['Round 17 "Mosaic" adds %d buildings and wonders to %s that unlocked too little - see the Concepts pages '
             '"Mosaic" in the Civilopedia.' % (len(its), plural(len(techs), 'technology', 'technologies'))]
    for e in eras:
        ei = [i for i in its if i['era'] == e]
        ww = sorted(i['name'] for i in ei if i['cls'] == 'WW')
        nw = sorted(i['name'] for i in ei if i['cls'] == 'NW')
        pick, what = (ww, 'World Wonders') if ww else (nw, 'National Wonders')
        if not pick:
            pick, what = sorted(i['name'] for i in ei), 'buildings'
        shown = pick[:4]
        more = len(pick) - len(shown)
        lst = join(shown + (['%d more' % more] if more else []))
        hints.append('Mosaic, %s era: new %s include %s.' % (nm[e], what, lst) if more else
                     'Mosaic, %s era: the new %s are %s.' % (nm[e], what, lst) if len(pick) > 1 else
                     'Mosaic, %s era: the new %s is %s.' % (nm[e], what[:-1], lst))
    return its, pages, hints


def files(its, pages, hints):
    head = '<?xml version="1.0"?>\n'
    ci = [head, '<!-- Horizons module, batch FG: player guide to round 17 "Mosaic" (Civilopedia, Concepts). Generated by '
                'content/r17/tools/gen_fg.py -->\n',
          '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n\t<NewConceptInfos>\n']
    for key, title, body in pages:
        ci.append('\t\t<NewConceptInfo>\n\t\t\t<Type>CONCEPT_HZ_MOSAIC_%s</Type>\n\t\t\t<Description>TXT_KEY_CONCEPT_HZ_MOSAIC_%s'
                  '</Description>\n\t\t\t<Civilopedia>TXT_KEY_CONCEPT_HZ_MOSAIC_%s_PEDIA</Civilopedia>\n\t\t</NewConceptInfo>\n'
                  % (key, key, key))
    ci.append('\t</NewConceptInfos>\n</Civ4NewConceptInfos>\n')
    hi = [head, '<!-- Horizons module, batch FG: loading-screen hints of round 17 "Mosaic". Generated by '
                'content/r17/tools/gen_fg.py -->\n',
          '<Civ4Hints xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">\n\t<HintInfos>\n']
    for n in range(len(hints)):
        hi.append('\t\t<HintInfo>\n\t\t\t<Description>TXT_KEY_HZ_MOSAIC_HINT_%d</Description>\n\t\t</HintInfo>\n' % (n + 1))
    hi.append('\t</HintInfos>\n</Civ4Hints>\n')
    gt = ["<?xml version='1.0' encoding='UTF-8'?>\n",
          '<!-- Horizons module, batch FG: texts of the round-17 guide pages and hints. Generated by '
          'content/r17/tools/gen_fg.py -->\n',
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">\n']

    def text(tag, eng):
        gt.append('\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % (tag, escape(eng)))
    for key, title, body in pages:
        text('TXT_KEY_CONCEPT_HZ_MOSAIC_%s' % key, title)
        text('TXT_KEY_CONCEPT_HZ_MOSAIC_%s_PEDIA' % key, body)
    for n, h in enumerate(hints):
        text('TXT_KEY_HZ_MOSAIC_HINT_%d' % (n + 1), h)
    gt.append('</Civ4GameText>\n')
    notes = ['# Batch FG - the guide to round 17 "Mosaic" (generated by content/r17/tools/gen_fg.py; do not edit by hand)\n\n',
             'Pages under Concepts, "Mosaic 1" to "Mosaic %d"; %d loading-screen hints. %d items of %d batches are listed, '
             'read from the staged batches at run time.\n\n| page | key | characters |\n|---|---|---|\n'
             % (len(pages), len(hints), len(its), len(set(i['b'] for i in its)))]
    for key, title, body in pages:
        notes.append('| %s | %s | %s |\n' % (title, key, format(len(body), ',')))
    notes.append('\n## Hints\n\n' + ''.join('%d. %s\n' % (n + 1, h) for n, h in enumerate(hints)))
    out = {os.path.join(OUT_M, 'Horizons_FG_CIV4NewConceptInfos.xml'): ''.join(ci),
           os.path.join(OUT_M, 'Horizons_FG_CIV4Hints.xml'): ''.join(hi),
           os.path.join(OUT_T, 'Horizons_FG_CIV4GameText.xml'): ''.join(gt),
           os.path.join(FG, '_work', 'notes_FG.md'): ''.join(notes),
           os.path.join(FG, '_work', 'art_FG.tsv'): 'id\tkind\tsubject\tbrief\n'}
    for p, s in out.items():
        bad = sorted(set(ch for ch in s if ord(ch) > 126 or (ord(ch) < 32 and ch not in '\n\t')))
        if bad:
            die('%s: non-ASCII %r' % (os.path.basename(p), bad[:5]))
        if '%' in s:
            die('%s: a percent sign' % os.path.basename(p))
    for key, title, body in pages:
        if ':' in title:
            die('title %r holds a colon' % title)
    return out


def main(argv):
    its, pages, hints = build()
    out = files(its, pages, hints)
    if '--check' in argv:
        diff = [p for p, s in out.items() if not os.path.isfile(p) or io.open(p, encoding='ascii', newline='').read() != s]
        extra = []
        for base, ds, fs in os.walk(FG):
            for f in fs:
                if os.path.join(base, f) not in out:
                    extra.append(os.path.relpath(os.path.join(base, f), FG))
        for p in diff:
            print('STALE ' + os.path.relpath(p, FG))
        for p in extra:
            print('EXTRA ' + p)
        print('gen_fg --check: %s (%d pages, %d hints, %d items)' % ('current' if not diff and not extra else 'STALE',
                                                                     len(pages), len(hints), len(its)))
        return 1 if diff or extra else 0
    for p, s in out.items():
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with io.open(p, 'w', encoding='ascii', newline='\n') as f:
            f.write(s)
    for key, title, body in pages:
        print('%-40s %-16s %5d' % (title, key, len(body)))
    print('gen_fg: wrote %d files to %s (%d pages, %d hints, %d items)' % (len(out), FG, len(pages), len(hints), len(its)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
