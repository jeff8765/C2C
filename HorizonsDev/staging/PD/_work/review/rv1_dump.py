# -*- coding: utf-8 -*-
"""Dump 1: links, linked entries, terrains, worlds, victories, eras, civics."""
import io, sys, os, re, collections
from rv_lib import *

OUT = HERE


def W(name):
    return io.open(os.path.join(OUT, name), 'w', encoding='utf-8')


texts = guide_texts()

# ---------------- links
with W('o1_links.txt') as f:
    seen = collections.OrderedDict()
    for tag, en in texts.items():
        for mm in LINK_RE.finditer(en or ''):
            tgt, txt_ = mm.group(1), mm.group(2)
            seen.setdefault(tgt, []).append((tag.replace('TXT_KEY_CONCEPT_HZ_', '').replace('TXT_KEY_HZ_', ''), txt_))
    concepts = set(['CONCEPT_HZ_SOL_OVERVIEW', 'CONCEPT_HZ_SOL_VICTORY', 'CONCEPT_HZ_SOL_CITIES', 'CONCEPT_HZ_SOL_FOOD', 'CONCEPT_HZ_SOL_INDUSTRY', 'CONCEPT_HZ_SOL_CISLUNAR_LUNA', 'CONCEPT_HZ_SOL_MARS_VENUS',
                    'CONCEPT_HZ_SOL_BELT_JUPITER', 'CONCEPT_HZ_SOL_TITAN_OUTER', 'CONCEPT_HZ_SOL_RESEARCH', 'CONCEPT_HZ_SOL_WONDERS_CIVICS', 'CONCEPT_HZ_SOL_MAP'])
    f.write(u'%d distinct link targets\n' % len(seen))
    for tgt, uses in seen.items():
        if tgt.startswith('CONCEPT_'):
            f.write(u'%s  %s  uses=%s\n' % ('OK  ' if tgt in concepts else 'MISSING', tgt, sorted(set(u[1] for u in uses))))
            continue
        e = lookup(tgt)
        if e is None:
            f.write(u'MISSING %s uses=%s\n' % (tgt, uses))
            continue
        nm = name_of(e)
        live = True
        extra = ''
        if tgt.startswith('BUILDING_'):
            live = bld_live(e)
            extra = 'tech=%s cats=%s cls=%s src=%s patched=%s' % (tech_info(e.get('PrereqTech')) if e.get('PrereqTech') else None, ','.join(c.replace('MAPCATEGORY_', '') for c in e.list('MapCategoryTypes')),
                                                         'WW' if e.get('iMaxGlobalInstances') == '1' else ('NW' if e.get('iMaxPlayerInstances') == '1' else 'REG'), os.path.basename(e.defined_in), [os.path.basename(p) for p in e.patched_by])
        elif tgt.startswith('TECH_'):
            live = tech_enabled(tgt)
            extra = tech_info(tgt)
        elif tgt.startswith('UNIT_'):
            pt = e.get('PrereqTech')
            live = (not pt or pt == 'NONE' or tech_enabled(pt))
            for x in e.list('TechTypes'):
                if x and x != 'NONE' and not tech_enabled(x):
                    live = False
            extra = 'tech=%s' % (tech_info(pt) if pt else None)
        elif tgt.startswith('IMPROVEMENT_'):
            pt = e.get('PrereqTech')
            live = (not pt or pt == 'NONE' or tech_enabled(pt))
            extra = 'tech=%s' % (tech_info(pt) if pt else None)
        elif tgt.startswith('CIVIC_'):
            pt = e.get('TechPrereq')
            live = (not pt or pt == 'NONE' or tech_enabled(pt))
            extra = 'tech=%s option=%s' % (tech_info(pt) if pt else None, e.get('CivicOptionType'))
        texts_used = sorted(set(u[1] for u in uses))
        mism = [t_ for t_ in texts_used if t_.lower() != (nm or '').lower()]
        f.write(u'%s %s | name="%s" | linktext=%s%s | pages=%s | %s\n' % ('LIVE' if live else 'DEAD', tgt, nm, texts_used, ('  <<TEXT!=NAME' if mism else ''), sorted(set(u[0] for u in uses)), extra))

# ---------------- linked entries full dump
with W('o1_entries.txt') as f:
    for tgt in seen:
        if tgt.startswith('CONCEPT_'):
            continue
        e = lookup(tgt)
        if e is None:
            continue
        f.write(u'===== %s  "%s"\n%s\n' % (tgt, name_of(e), dump(e)))

# ---------------- terrains
with W('o1_terrains.txt') as f:
    for t, e in terrains.items():
        f.write(u'===== %s "%s" src=%s\n%s\n' % (t, name_of(e), os.path.basename(e.defined_in), dump(e)))

# ---------------- worlds, victories, eras, civic options, mapcategories
with W('o1_misc.txt') as f:
    for nm_, d in (('WORLD', worlds), ('VICTORY', victories), ('CIVICOPTION', civicopts), ('MAPCAT', mapcats)):
        for t, e in d.items():
            f.write(u'===== %s %s "%s"\n%s\n' % (nm_, t, name_of(e), dump(e)))
    f.write(u'\nERAS: %s\n' % ['%s=%s' % (t, eng(m.era_desc_key[t])) for t in m.eras])
    # techs by era for the last eras
    f.write(u'\nENABLED TECHS in the last eras (era, x, y, cost, name):\n')
    rows = []
    for t, e in techs.items():
        if not tech_enabled(t):
            continue
        era = e.get('Era')
        if m.era_index.get(era, -1) >= m.era_index.get('C2C_ERA_INFORMATION', 99) - 0:
            rows.append((m.era_index.get(era, -1), int(e.get('iGridX') or 0), int(e.get('iGridY') or 0), int(e.get('iCost') or 0), t, name_of(e), e.get('bTrade'), e.list('AndPreReqs'), e.list('OrPreReqs')))
    rows.sort()
    for r in rows:
        f.write(u'  %s x%d y%d cost=%d %s "%s" bTrade=%s and=%s or=%s\n' % (m.eras[r[0]].replace('C2C_ERA_', ''), r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8]))
    f.write(u'\nCOUNT enabled techs per era: %s\n' % collections.Counter((e.get('Era') or '') for t, e in techs.items() if tech_enabled(t)))
    f.write(u'COUNT disabled techs per era: %s\n' % collections.Counter((e.get('Era') or '') for t, e in techs.items() if not tech_enabled(t)))

# ---------------- all civics (compact)
with W('o1_civics.txt') as f:
    for t, e in civics.items():
        pt = e.get('TechPrereq')
        f.write(u'===== %s "%s" opt=%s tech=%s upkeep=%s\n%s\n' % (t, name_of(e), e.get('CivicOptionType'), tech_info(pt) if pt and pt != 'NONE' else None, e.get('Upkeep'), dump(e)))

print('done', len(seen), 'links; units', len(units), 'imps', len(improvements), 'terrains', len(terrains), 'civics', len(civics), 'builds', len(builds), 'worlds', len(worlds))
print('parse notes', m.parse_notes[:10])
