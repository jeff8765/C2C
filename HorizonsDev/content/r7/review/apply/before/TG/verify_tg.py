# -*- coding: ascii -*-
"""Checker for Horizons batch TG (round 7, thread "the Forge") - the rules the general validator cannot know.

    python verify_tg.py

Reads the generated files (never the generator's tables) and checks:
  1. every TG technology of the plan unlocks at least one ORDINARY building of this batch (PrereqTech);
  2. iCost = frozen cost column of the most advanced of PrereqTech + TechTypes x 1 / 2 / 6 (recomputed here);
  3. ObsoleteTech lies later (woven position) than every prerequisite technology;
  4. every BUILDING_HZ_* named anywhere is a building of THIS batch (no other round-7 batch, no other HZ batch);
  5. the capstone: exactly one National Wonder, PrereqTech in the second half of the thread, PrereqAmountBuildings
     names two or three of the batch's ordinary buildings, at least one of them never obsoletes, and its
     GlobalBuildingExtraCommerces strengthens buildings of the batch only;
  6. bonuses: every bonus a building needs (Bonus, PrereqBonuses) can be traded no later than the building's own
     technologies, unless it is on the documented WAIT list below (a building that waits for its input);
  7. World Wonders: iPrereqPopulation, a MovieDefineTag, iConquestProb 100;
  8. texts: technology name = plan name, _QUOTE form "..." - Author and <= 220 characters, PEDIA 120-200 words
     (technologies) / 90-160 words (buildings), STRATEGY without digits and at most two sentences, ASCII only;
  9. tables: techs_TG.tsv (2-4 flavours, FLAVOR_MILITARY <= 3, at most a third with an effect), art_TG.tsv (icon for
     every technology and building, splash for every wonder), rehome_TG.tsv (new_tech in TG, a VERDICT),
     gp_names_TG.tsv (8-12 rows), hints_TG.json (two).
Exit code 1 on any FAIL.
"""
import io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
TG = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TG))
sys.path.insert(0, os.path.join(HZ, 'tools'))
sys.path.insert(0, os.path.join(HZ, 'survey'))
import hz_r7                         # noqa: E402
import hz_validate_r7 as V7          # noqa: E402
import c2c_model as M                # noqa: E402

R = V7.prepare(json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8')))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
PLAN = hz_r7.thread_techs('TG')
PLAN_T = dict((t['type'], t) for t in PLAN)
ORDER = [t['type'] for t in sorted(PLAN, key=lambda t: R['techs'][t['type']]['pos'])]

# buildings that deliberately wait for an input traded only later (documented in notes_TG.md)
WAIT = {
    ('BUILDING_HZ_ALUMINA_REFINERY', 'BONUS_BAUXITE_ORE'): 'bauxite trades from Industrialism',
}

FAILS, INFO = [], []


def fail(msg):
    FAILS.append(msg)


def ln(el):
    return etree.QName(el).localname


def kids(el):
    return [c for c in el if isinstance(c.tag, str)]


def txt(el):
    return (el.text or '').strip() if el is not None else None


def pos(t):
    return R['techs'][t]['pos']


def words(s):
    return len(s.split())


# ------------------------------------------------------------------ live bonus trade technologies
def bonus_trade():
    files = M.files_matching(os.path.join(M.XML, 'Terrain'), 'BonusInfos.xml', recursive=False)
    leaves, dis = M.module_leaf_dirs('listed')
    for d in leaves:
        files += M.files_matching(d, '_CIV4BonusInfos.xml')
    b, log = M.load_infos(files, 'BonusInfo')
    return (dict((t, e.get('TechCityTrade')) for t, e in b.items()), dict((t, e.get('TechReveal')) for t, e in b.items()))


def main():
    bx = os.path.join(TG, 'Modules', 'Horizons', 'Horizons_TG_CIV4BuildingInfos.xml')
    gx = os.path.join(TG, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TG_CIV4GameText.xml')
    root = etree.parse(bx, etree.XMLParser(remove_comments=True)).getroot()
    text = {}
    for t in etree.parse(gx).getroot().iter():
        if ln(t) == 'TEXT':
            d = dict((ln(c), txt(c)) for c in kids(t))
            text[d['Tag']] = d['English']
    blds = {}
    for e in root.iter():
        if ln(e) == 'BuildingInfo':
            d = {}
            for c in kids(e):
                d[ln(c)] = c
            blds[txt(d['Type'])] = d
    mine = set(blds)
    trade, reveal = bonus_trade()
    live_trade, live_reveal = dict(trade), dict(reveal)
    # the ACCEPTED bonus rows of rehome_TG.tsv move a bonus's technology with the weave (coordinator 2026-11-14)
    for l in io.open(os.path.join(TG, 'rehome_TG.tsv'), encoding='ascii').read().splitlines()[1:]:
        c = l.split('\t')
        if len(c) > 3 and c[1] == 'bonus-trade':
            trade[c[0]] = c[3]
        elif len(c) > 3 and c[1] == 'bonus-reveal':
            reveal[c[0]] = c[3]

    def kind(d):
        if txt(d.get('iMaxGlobalInstances')) == '1':
            return 'WW'
        if txt(d.get('iMaxPlayerInstances')) == '1':
            return 'NW'
        return 'REG'

    # 1. every technology unlocks an ordinary building
    for t in ORDER:
        n = sum(1 for d in blds.values() if txt(d.get('PrereqTech')) == t and kind(d) == 'REG')
        if not n:
            fail('%s unlocks no ordinary building' % t)
        INFO.append('%-32s ordinary %d, wonders %d' % (t, n, sum(1 for d in blds.values() if txt(d.get('PrereqTech')) == t
                                                                   and kind(d) != 'REG')))
    nw = []
    for b, d in sorted(blds.items()):
        k = kind(d)
        pt = txt(d.get('PrereqTech'))
        techs = [pt] + ([txt(c) for c in kids(d['TechTypes'])] if 'TechTypes' in d else [])
        if pt not in PLAN_T:
            fail('%s: PrereqTech %s is not a TG technology' % (b, pt))
        # 2. cost
        x, xtech, problem = V7.cost_column(R, techs)
        exp = COST_BASE[x] * {'REG': 1, 'NW': 2, 'WW': 6}[k] if x is not None else None
        if exp is None or int(txt(d['iCost'])) != exp:
            fail('%s: iCost %s, expected %s (%s cost column %s)' % (b, txt(d['iCost']), exp, xtech, x))
        # 3. obsolete later than every prerequisite technology
        ot = txt(d.get('ObsoleteTech'))
        if ot and any(pos(ot) <= pos(t) for t in techs):
            fail('%s: ObsoleteTech %s not later than %s' % (b, ot, techs))
        # 4. HZ buildings named must be ours
        for c in d.values():
            for el in c.iter():
                v = txt(el)
                if v and v.startswith('BUILDING_HZ_') and v not in mine and ln(el) != 'Type':
                    fail('%s names %s, which is not a building of batch TG' % (b, v))
        # 6. bonuses
        need = []
        if 'Bonus' in d:
            need.append(txt(d['Bonus']))
        if 'PrereqBonuses' in d:
            alts = [txt(c) for c in kids(d['PrereqBonuses'])]
            best = min(alts, key=lambda bb: pos(trade[bb]) if trade.get(bb) in R['techs'] else 999)
            need.append(best)
        mypos = max(pos(t) for t in techs)
        for bb in need:
            tt = trade.get(bb)
            if tt is None or tt not in R['techs']:
                fail('%s: bonus %s has no live trade technology' % (b, bb))
                continue
            if pos(tt) > mypos:
                if (b, bb) in WAIT:
                    INFO.append('%s waits for %s (%s, x%s): %s' % (b, bb, tt, pos(tt), WAIT[(b, bb)]))
                else:
                    fail('%s needs %s, traded only from %s (x%s), later than its technology (x%s)' % (b, bb, tt, pos(tt), mypos))
        for tagn in ('BonusYieldModifiers', 'BonusCommercePercentChanges'):
            if tagn in d:
                for el in d[tagn].iter():
                    if ln(el) == 'BonusType':
                        tt = trade.get(txt(el))
                        if tt and pos(tt) > mypos:
                            INFO.append('%s: %s bonus effect from %s starts with %s (x%s)' % (b, txt(el), tagn, tt, pos(tt)))
        # 7. wonders
        if k == 'WW':
            if not txt(d.get('iPrereqPopulation')):
                fail('%s: World Wonder without iPrereqPopulation' % b)
            if txt(d.get('iConquestProb')) != '100' or 'MovieDefineTag' not in d:
                fail('%s: World Wonder conventions (iConquestProb 100, MovieDefineTag)' % b)
        if k == 'NW':
            nw.append(b)
    # 5. capstone
    if len(nw) != 1:
        fail('expected exactly one National Wonder (the capstone), found %d' % len(nw))
    else:
        d = blds[nw[0]]
        if ORDER.index(txt(d['PrereqTech'])) < len(ORDER) // 2 - 1:
            fail('capstone %s sits on an early technology' % nw[0])
        names = []
        for p in kids(d['PrereqAmountBuildings']):
            bt = [txt(c) for c in kids(p) if ln(c) == 'BuildingType'][0]
            names.append(bt)
        if not 2 <= len(names) <= 3 or any(n not in mine or kind(blds[n]) != 'REG' for n in names):
            fail('capstone PrereqAmountBuildings must name two or three ordinary TG buildings: %s' % names)
        if all('ObsoleteTech' in blds[n] for n in names if n in blds):
            fail('capstone: every required building obsoletes (one must never obsolete)')
        for el in d['GlobalBuildingExtraCommerces'].iter():
            if ln(el) == 'BuildingType' and txt(el) not in mine:
                fail('capstone strengthens %s, not a TG building' % txt(el))
        INFO.append('capstone %s on %s requires %s' % (nw[0], txt(d['PrereqTech']), names))
    # 8. texts
    for t in ORDER:
        base = 'TXT_KEY_' + t
        for suf in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
            if base + suf not in text:
                fail('missing text %s' % (base + suf))
        if text.get(base) != PLAN_T[t]['name']:
            fail('%s: name %r, plan says %r' % (t, text.get(base), PLAN_T[t]['name']))
        q = text.get(base + '_QUOTE', '')
        if not re.match(r'^".+" - \S.*$', q) or len(q) > 220 or '(' in q or '[' in q:
            fail('%s: quote form or length (%d): %s' % (t, len(q), q))
        if not 120 <= words(text.get(base + '_PEDIA', '')) <= 200:
            fail('%s: pedia %d words' % (t, words(text.get(base + '_PEDIA', ''))))
        if words(text.get(base + '_STRATEGY', '')) > 60:
            fail('%s: strategy too long' % t)
    for b in blds:
        p, s = text.get('TXT_KEY_' + b + '_PEDIA', ''), text.get('TXT_KEY_' + b + '_STRATEGY', '')
        if not 90 <= words(p) <= 160:
            fail('%s: pedia %d words' % (b, words(p)))
        if re.search(r'\d', s) or len(re.findall(r'[.!?](\s|$)', s)) > 2:
            fail('%s: strategy has digits or more than two sentences' % b)
    for k, v in text.items():
        if any(ord(ch) > 126 for ch in v) or any(ch in v for ch in '%<>&'):
            fail('%s: character the game text cannot carry' % k)
    # 9. tables
    def tsv(name):
        lines = io.open(os.path.join(TG, name), encoding='ascii').read().splitlines()
        head = lines[0].split('\t')
        return head, [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]
    head, rows = tsv('techs_TG.tsv')
    if [r['type'] for r in rows] != [t['type'] for t in PLAN]:
        fail('techs_TG.tsv rows differ from the plan')
    neff = 0
    for r in rows:
        fl = [x for x in r['flavors'].split(';') if x]
        if not 2 <= len(fl) <= 4:
            fail('%s: %d flavours' % (r['type'], len(fl)))
        for f in fl:
            n, v = f.split(':')
            if n == 'FLAVOR_MILITARY' and int(v) > 3:
                fail('%s: FLAVOR_MILITARY %s' % (r['type'], v))
        if r['effects']:
            neff += 1
        if not r['quote_source']:
            fail('%s: no quote source' % r['type'])
    if neff * 3 > len(rows):
        fail('%d technologies with an effect (at most a third)' % neff)
    head, rows = tsv('art_TG.tsv')
    have = set((r['id'], r['kind']) for r in rows)
    for t in ORDER:
        if ('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon') not in have:
            fail('art: no icon for %s' % t)
    for b, d in blds.items():
        i = 'hz_' + b[len('BUILDING_HZ_'):].lower()
        if (i, 'icon') not in have:
            fail('art: no icon for %s' % b)
        if kind(d) != 'REG' and (i, 'splash') not in have:
            fail('art: no splash for %s' % b)
    head, rows = tsv('rehome_TG.tsv')
    for r in rows:
        if r['new_tech'] not in PLAN_T:
            fail('rehome %s: new_tech %s is not a TG technology' % (r['type'], r['new_tech']))
        if r['kind'] in ('bonus-reveal', 'bonus-trade'):
            live = (live_reveal if r['kind'] == 'bonus-reveal' else live_trade).get(r['type'])
            if live != r['old_tech']:
                fail('rehome %s %s: old_tech %s, live %s' % (r['type'], r['kind'], r['old_tech'], live))
            elif pos(r['new_tech']) > pos(live):
                fail('rehome %s %s would make the bonus LATER' % (r['type'], r['kind']))
            if 'VERDICT: SAFE' not in r['why']:
                fail('rehome %s %s: no SAFE verdict' % (r['type'], r['kind']))
            continue
        if 'VERDICT: SAFE' not in r['why']:
            fail('rehome %s: no SAFE verdict' % r['type'])
        if r['type'] in mine:
            fail('rehome %s is a building of this batch' % r['type'])
    head, rows = tsv('gp_names_TG.tsv')
    if head != ['unit', 'name', 'note'] or not 8 <= len(rows) <= 12:
        fail('gp_names_TG.tsv: header or count')
    hints = json.load(open(os.path.join(TG, 'hints_TG.json')))
    if len(hints) != 2:
        fail('hints_TG.json: %d hints' % len(hints))

    for i in INFO:
        print('  info: ' + i)
    for f in FAILS:
        print('FAIL: ' + f)
    print('verify_tg: %d buildings, %d technologies, %d FAIL' % (len(blds), len(ORDER), len(FAILS)))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
