# -*- coding: utf-8 -*-
"""
Answers to questions A-D: verbatim XML blocks (copied from the raw files, not re-serialised) + counts.
Writes answers_AD.txt and wonder_examples_candidates.txt next to this script.  READ-ONLY on the mod.
"""
import io
import os
import re
from collections import Counter, defaultdict, OrderedDict

import c2c_model as M
import c2c_raw as R

OUT = M.OUT
m = M.build('listed')
B = m.buildings
T = m.techs
ERAS = m.eras


def era_of(e):
    pt = e.get('PrereqTech')
    if pt and pt in T:
        return T[pt].get('Era')
    return None


def tech_live(e):
    pt = e.get('PrereqTech')
    if not pt:
        return True
    return pt in T and T[pt].get('bDisable') != '1' and pt != 'TECH_DUMMY'


def raw_entry(e):
    """verbatim text of the entry in the file that supplies the surviving definition"""
    return R.find_entry(e.defined_in, e.type)


def dedent_block(txt):
    lines = txt.replace('\r\n', '\n').split('\n')
    ind = min((len(l) - len(l.lstrip('\t')) for l in lines if l.strip()), default=0)
    return '\n'.join(l[ind:] if l.strip() else l for l in lines)


A = []
A.append("=" * 100)
A.append("QUESTION A - tags that make a building require OTHER buildings")
A.append("=" * 100)
cnt = OrderedDict()
for tag in ('PrereqInCityBuildings', 'PrereqOrBuildings', 'PrereqNotInCityBuildings', 'PrereqAmountBuildings'):
    cnt[tag] = sum(1 for e in B.values() if e.el(tag) is not None)
gomb = 0
for e in B.values():
    el = e.el('ConstructCondition')
    if el is not None and any(M.txt(x) == 'GOM_BUILDING' for x in M.descend(el, 'GOMType')):
        gomb += 1
A.append("usage among %d loaded building Types: %s ; ConstructCondition with GOM_BUILDING: %d ; bForceNoPrereqScaling=1: %d" % (
    len(B), ", ".join("%s=%d" % kv for kv in cnt.items()), gomb, sum(1 for e in B.values() if e.get('bForceNoPrereqScaling') == '1')))
A.append("")


def example_for(tag, pred=None, max_lines=9, prefer_file='GreatWonders_CIV4BuildingInfos.xml'):
    best = None
    for t, e in B.items():
        if e.el(tag) is None or not tech_live(e):
            continue
        if pred and not pred(e):
            continue
        raw = raw_entry(e)
        if raw is None:
            continue
        blk = R.sub_block(raw['text'], tag)
        if blk is None:
            continue
        n = blk.count('\n') + 1
        if n > max_lines or n < 4:
            continue
        score = (0 if e.defined_in.endswith(prefer_file) else 1, abs(n - 6))
        if best is None or score < best[0]:
            best = (score, t, e, raw, blk)
    return best


for tag in ('PrereqInCityBuildings', 'PrereqOrBuildings', 'PrereqNotInCityBuildings', 'PrereqAmountBuildings'):
    ex = example_for(tag)
    if ex is None:
        ex = example_for(tag, prefer_file='')
    _, t, e, raw, blk = ex
    off = raw['text'][:raw['text'].find(blk)].count('\n')
    A.append("--- <%s>  example: %s (%s)  %s lines %d-%d ---" % (
        tag, t, M.english(m, e.get('Description')), M.rel(e.defined_in), raw['line1'] + off, raw['line1'] + off + blk.count('\n')))
    A.append(dedent_block(blk))
    A.append("")

# an example with bForceNoPrereqScaling
for t, e in B.items():
    if e.get('bForceNoPrereqScaling') == '1' and e.el('PrereqAmountBuildings') is not None and tech_live(e) and e.get('iMaxGlobalInstances') == '1' and 'EARTH' in ''.join(e.list('MapCategoryTypes')):
        raw = raw_entry(e)
        blk = R.sub_block(raw['text'], 'PrereqAmountBuildings')
        if blk and blk.count('\n') < 12:
            A.append("--- <PrereqAmountBuildings> + <bForceNoPrereqScaling>  example: %s (%s) %s (entry lines %d-%d) ---" % (t, M.english(m, e.get('Description')), M.rel(e.defined_in), raw['line1'], raw['line2']))
            fl = re.search(r'[ \t]*<bForceNoPrereqScaling>.*?</bForceNoPrereqScaling>', raw['text'])
            A.append(dedent_block(fl.group(0)))
            A.append(dedent_block(blk))
            A.append("")
            break

# Dyson swarm coordinator
p2k = os.path.join(M.MODULES, 'Pepper2000', 'P2K_CIV4BuildingInfos.xml')
dy = R.find_entry(p2k, 'BUILDING_DYSON_SWARM_COORDINATOR')
A.append("--- BUILDING_DYSON_SWARM_COORDINATOR  %s lines %d-%d : its building requirements, verbatim ---" % (M.rel(p2k), dy['line1'], dy['line2']))
for tag in ('PrereqInCityBuildings', 'PrereqAmountBuildings', 'PrereqOrBuildings', 'PrereqNotInCityBuildings', 'ConstructCondition'):
    blk = R.sub_block(dy['text'], tag)
    if blk:
        off = dy['text'][:dy['text'].find(blk)].count('\n')
        A.append("(lines %d-%d)" % (dy['line1'] + off, dy['line1'] + off + blk.count('\n')))
        A.append(dedent_block(blk))
has_scaling = re.search(r'bForceNoPrereqScaling', dy['text']) is not None
A.append("(entry has <bForceNoPrereqScaling>: %s)" % has_scaling)
A.append("")
A.append("--- BUILDING_DYSON_SWARM_COORDINATOR complete entry, verbatim ---")
A.append(dedent_block(dy['text']))
A.append("")

# ConstructCondition with GOM_BUILDING example
A.append("--- <ConstructCondition> with GOM_BUILDING (expression-system building requirement) ---")
for t in ('BUILDING_FISH_PENS', 'BUILDING_ENCLOSURE_EXOTIC_HERBIVORE'):
    e = B[t]
    raw = raw_entry(e)
    blk = R.sub_block(raw['text'], 'ConstructCondition')
    off = raw['text'][:raw['text'].find(blk)].count('\n')
    A.append("%s (%s)  %s lines %d-%d" % (t, M.english(m, e.get('Description')), M.rel(e.defined_in), raw['line1'] + off, raw['line1'] + off + blk.count('\n')))
    A.append(dedent_block(blk))
    A.append("")

# ---------------------------------------------------------------------------------------------- B
A.append("=" * 100)
A.append("QUESTION B - <ConstructCondition> and the expression system in building files")
A.append("=" * 100)
EXPR_NAMES = ['And', 'Or', 'Not', 'BEqual', 'If', 'Has', 'Is', 'IntegrateOr', 'Greater', 'GreaterEqual', 'Equal', 'Constant', 'Plus', 'Minus',
              'Mult', 'Div', 'Adapt', 'Random', 'IntegrateSum', 'IntegrateAvg', 'IntegrateCount', 'Python', 'GOMType', 'ID', 'AttributeType',
              'PropertyType', 'RelationType', 'GameObjectType', 'iDistance']
HOLDERS = ['ConstructCondition', 'NewCityFree', 'Active', 'FreePromotionCondition', 'ReplacementCondition', 'TargetCondition', 'iAmountPerTurn']
per_holder = OrderedDict((h, Counter()) for h in HOLDERS)
per_holder_gom = OrderedDict((h, Counter()) for h in HOLDERS)
per_holder_is = OrderedDict((h, Counter()) for h in HOLDERS)
per_holder_attr = OrderedDict((h, Counter()) for h in HOLDERS)
holder_buildings = OrderedDict((h, 0) for h in HOLDERS)
holder_file = OrderedDict((h, Counter()) for h in HOLDERS)
for t, e in B.items():
    for h in HOLDERS:
        found = []
        for tag, el in e.tags.items():
            if tag == h:
                found.append(el)
            else:
                for d in M.descend(el, h):
                    found.append(d)
        found = [f for f in found if len(f) > 0]   # only holders that actually contain an expression tree
        if not found:
            continue
        holder_buildings[h] += 1
        holder_file[h][os.path.basename(e.defined_in)] += 1
        for f in found:
            for d in f.iter():
                n = M.ln(d)
                if n is None or d is f:
                    continue
                per_holder[h][n] += 1
                if n == 'GOMType':
                    per_holder_gom[h][M.txt(d)] += 1
                if n == 'Is':
                    per_holder_is[h][M.txt(d)] += 1
                if n == 'AttributeType':
                    per_holder_attr[h][M.txt(d)] += 1
for h in HOLDERS:
    if not holder_buildings[h]:
        A.append("<%s>: not used with an expression in any loaded building" % h)
        continue
    A.append("<%s>: %d loaded buildings   files: %s" % (h, holder_buildings[h], dict(holder_file[h])))
    A.append("    element counts: %s" % ", ".join("%s=%d" % kv for kv in per_holder[h].most_common()))
    if per_holder_gom[h]:
        A.append("    GOMType values: %s" % ", ".join("%s=%d" % kv for kv in per_holder_gom[h].most_common()))
    if per_holder_is[h]:
        A.append("    <Is> values: %s" % ", ".join("%s=%d" % kv for kv in per_holder_is[h].most_common()))
    if per_holder_attr[h]:
        A.append("    AttributeType values: %s" % ", ".join("%s=%d" % kv for kv in per_holder_attr[h].most_common()))
A.append("")
cls_cc = Counter()
for t, e in B.items():
    if e.el('ConstructCondition') is not None:
        k = 'WW' if e.get('iMaxGlobalInstances') == '1' else 'NW' if e.get('iMaxPlayerInstances') == '1' else 'REG'
        cls_cc[k] += 1
A.append("ConstructCondition users by class: %s" % dict(cls_cc))
A.append("WW/NW that use ConstructCondition: %s" % ", ".join(t for t, e in B.items() if e.el('ConstructCondition') is not None and (e.get('iMaxGlobalInstances') == '1' or e.get('iMaxPlayerInstances') == '1')))
A.append("dedicated property prereq tags among loaded buildings: %s" % ", ".join(
    "%s=%d" % (tg, sum(1 for e in B.values() if e.el(tg) is not None)) for tg in ('PrereqMinProperties', 'PrereqMaxProperties', 'PrereqPlayerMinProperties', 'PrereqPlayerMaxProperties')))
A.append("")
for t in ('BUILDING_NEUSCHWANSTEIN', 'BUILDING_NATIONAL_SMELTER_ALUMINUM', 'BUILDING_HOUSE_OF_PARLIAMENT', 'BUILDING_COASTAL_FISH_FARM', 'BUILDING_PRESENCE_OF_FIRE', 'BUILDING_CARRIAGE_BUILDER'):
    e = B[t]
    raw = raw_entry(e)
    blk = R.sub_block(raw['text'], 'ConstructCondition')
    off = raw['text'][:raw['text'].find(blk)].count('\n')
    k = 'WW' if e.get('iMaxGlobalInstances') == '1' else 'NW' if e.get('iMaxPlayerInstances') == '1' else 'REG'
    A.append("--- %s (%s, %s)  %s lines %d-%d ---" % (t, M.english(m, e.get('Description')), k, M.rel(e.defined_in), raw['line1'] + off, raw['line1'] + off + blk.count('\n')))
    A.append(dedent_block(blk))
    A.append("")
# other holders: one example each
for h, t in (('NewCityFree', 'BUILDING_FISHERMANS_HUT'), ('FreePromotionCondition', 'BUILDING_EU_HARVARD_UNIVERSITY')):
    e = B[t]
    raw = raw_entry(e)
    blk = R.sub_block(raw['text'], h)
    if blk:
        off = raw['text'][:raw['text'].find(blk)].count('\n')
        A.append("--- <%s> example: %s  %s lines %d-%d ---" % (h, t, M.rel(e.defined_in), raw['line1'] + off, raw['line1'] + off + blk.count('\n')))
        A.append(dedent_block(blk))
        A.append("")
# Active example (inside PropertyManipulators) - first building that has one
for t, e in B.items():
    pm = e.el('PropertyManipulators')
    if pm is None:
        continue
    if any(len(a) > 0 for a in M.descend(pm, 'Active')):
        raw = raw_entry(e)
        mm = re.search(r'[ \t]*<PropertySource>(?:(?!</PropertySource>).)*<Active>.*?</PropertySource>', raw['text'], re.S)
        if mm and mm.group(0).count('\n') < 16:
            off = raw['text'][:mm.start()].count('\n')
            A.append("--- <Active> (tech-conditional PropertySource) example: %s  %s lines %d-%d ---" % (t, M.rel(e.defined_in), raw['line1'] + off, raw['line1'] + off + mm.group(0).count('\n')))
            A.append(dedent_block(mm.group(0)))
            A.append("")
            break

# ---------------------------------------------------------------------------------------------- C candidates
C = []
great = []
for t, e in B.items():
    if e.get('iMaxGlobalInstances') != '1' or not e.get('iCost') or not tech_live(e):
        continue
    sp = e.get('SpecialBuildingType') or ''
    if sp or t.startswith('BUILDING_CULTURE_'):
        continue
    cats = e.list('MapCategoryTypes')
    if cats and 'MAPCATEGORY_EARTH' not in cats:
        continue
    if not e.defined_in.endswith('GreatWonders_CIV4BuildingInfos.xml'):
        continue
    if e.patched_by:
        continue
    great.append((t, e))
usage = Counter()
for t, e in great:
    for k in e.tags:
        usage[k] += 1
common = set(k for k, n in usage.items() if n >= 0.30 * len(great))
rare = set(k for k, n in usage.items() if n < 0.05 * len(great))
C.append("great Earth wonders considered (GreatWonders file, buildable, live, no special type): %d" % len(great))
C.append("common tags (>=30%%): %s" % sorted(common))
C.append("")
by_era = defaultdict(list)
for t, e in great:
    raw = raw_entry(e)
    n = raw['line2'] - raw['line1'] + 1
    by_era[era_of(e)].append((t, e, raw, n))
CAND = OrderedDict()
for era in ERAS:
    lst = by_era.get(era, [])
    if not lst:
        continue
    ns = sorted(x[3] for x in lst)
    med = ns[len(ns) // 2]
    C.append("== %s: %d wonders; entry length lines min/median/max = %d/%d/%d" % (era, len(lst), ns[0], med, ns[-1]))
    scored = []
    for t, e, raw, n in lst:
        tags = set(e.tags.keys())
        cov = len(tags & common) / float(len(common))
        nrare = len(tags & rare)
        scored.append((abs(n - med) / float(med) + (1 - cov) + 0.15 * nrare, t, n, cov, nrare, e, raw))
    scored.sort(key=lambda z: z[0])
    CAND[era] = scored
    for s, t, n, cov, nrare, e, raw in scored[:8]:
        C.append("   score=%.2f  %-44s lines=%3d (L%d-%d) commonCov=%.0f%% rare=%d  cost=%s tech=%s  \"%s\"" % (
            s, t, n, raw['line1'], raw['line2'], 100 * cov, nrare, e.get('iCost'), e.get('PrereqTech'), M.english(m, e.get('Description'))))
    C.append("")
with io.open(os.path.join(OUT, 'wonder_examples_candidates.txt'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(C) + '\n')

# chosen examples (edit this dict to override the automatic pick = best score per era)
PICK = {}
import json
pick_file = os.path.join(OUT, 'wonder_picks.json')
if os.path.isfile(pick_file):
    with io.open(pick_file, encoding='utf-8') as f:
        PICK = json.load(f)
A.append("=" * 100)
A.append("QUESTION C - one complete, typical World Wonder entry per era (verbatim)")
A.append("=" * 100)
for era in ('C2C_ERA_PREHISTORIC', 'C2C_ERA_ANCIENT', 'C2C_ERA_CLASSICAL', 'C2C_ERA_MEDIEVAL', 'C2C_ERA_RENAISSANCE', 'C2C_ERA_INDUSTRIAL', 'C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION'):
    if era not in CAND:
        continue
    want = PICK.get(era)
    sel = None
    for s in CAND[era]:
        if (want and s[1] == want) or (not want):
            sel = s
            break
    if sel is None:
        sel = CAND[era][0]
    s, t, n, cov, nrare, e, raw = sel
    tx = T[e.get('PrereqTech')]
    A.append("--- %s : %s \"%s\"  (%s lines %d-%d; PrereqTech %s gridX %s; iCost %s) ---" % (
        era.replace('C2C_ERA_', ''), t, M.english(m, e.get('Description')), M.rel(e.defined_in), raw['line1'], raw['line2'],
        e.get('PrereqTech'), tx.get('iGridX'), e.get('iCost')))
    A.append(dedent_block(raw['text']))
    A.append("")

# ---------------------------------------------------------------------------------------------- D
A.append("=" * 100)
A.append("QUESTION D - MovieDefineTag / ArtDefineTag")
A.append("=" * 100)
gw = os.path.join(M.XML, 'Buildings', 'GreatWonders_CIV4BuildingInfos.xml')
pos_art = Counter()
pos_mov = Counter()
order = Counter()
for ent in R.entries(gw):
    body = re.sub(r'<!--.*?-->', '', ent['text'], flags=re.S)
    tags = re.findall(r'^\t\t\t<([A-Za-z]+)>', body.replace('\r\n', '\n'), flags=re.M)
    if 'ArtDefineTag' in tags:
        pos_art[tags.index('ArtDefineTag') + 1] += 1
    if 'MovieDefineTag' in tags:
        pos_mov[tags.index('MovieDefineTag') + 1] += 1
        if 'ArtDefineTag' in tags:
            d = tags.index('MovieDefineTag') - tags.index('ArtDefineTag')
            order['Movie immediately after Art' if d == 1 else 'Movie later than Art (+%s)' % ('2..5' if 2 <= d <= 5 else '>5') if d > 1 else 'Movie before Art'] += 1
    else:
        order['no MovieDefineTag'] += 1
A.append("GreatWonders_CIV4BuildingInfos.xml: %d entries" % len(R.entries(gw)))
A.append("position (n-th child tag) of <ArtDefineTag>: %s" % sorted(pos_art.items())[:12])
A.append("position (n-th child tag) of <MovieDefineTag>: %s ..." % sorted(pos_mov.items())[:12])
A.append("relative placement: %s" % dict(order))
A.append("")
with io.open(os.path.join(OUT, 'answers_AD.txt'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(A) + '\n')
print("written answers_AD.txt (%d lines), wonder_examples_candidates.txt" % sum(x.count('\n') + 1 for x in A))
