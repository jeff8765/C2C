# -*- coding: ascii -*-
"""Writer and checker for the round-14 Part III World Wonder batches ZP ZQ ZR (r14-wonder-a, 2026-12-05).

An identical copy sits in each batch's _work folder; the batch's gen_<b>.py holds THE table (every name, number
and text) and calls run(BATCH, ITEMS, here). Shape from the round-11 model batch HZ\\staging\\PA\\_work\\gen_pa.py
(PRIMER_R11 4.3); numbers from content\\r14\\tools\\cost_r14.py (house price at the technology's cost_col, World
Wonder x6) and HZ\\tools\\wonder_rebalance.py value() against the era median (content\\balance\\era_targets.tsv),
both imported READ-ONLY (no bytecode written).

Writes (batch folder B = content\\r14\\staging\\<B>):
  B\\Modules\\Horizons\\Horizons_<B>_CIV4BuildingInfos.xml
  B\\XML\\GameText\\Modules\\Horizons\\Horizons_<B>_CIV4GameText.xml
  B\\_work\\art_<B>.tsv        icon + splash request per wonder (form of art_PA.tsv)
  B\\_work\\table_<b>.md       what was made (copied into notes_<B>.md by hand)
and runs the batch's own checks (verify): every plan row of the batch present or explained, every tech LIVE,
enabled, not bGlobal, column 40 or later; one wonder per tech; price = house price; strength between the era
median and 1.6 x it; texts ASCII, no percent sign / markup / colon in names; pedia 90-160 words, strategy 1-2
sentences without digits. Exit 1 on any failure.
"""
import csv
import glob
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
WORK = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(WORK)
R14 = os.path.dirname(os.path.dirname(OUT))
HZ = os.path.dirname(os.path.dirname(R14))
MOD = os.path.dirname(HZ)
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14 as C  # noqa: E402  (read-only: house price, tech info, era targets)
import hz_r14  # noqa: E402
import wonder_rebalance as WR  # noqa: E402  (read-only: value model, schema order; on the path via cost_r14)

EARTH = ['MAPCATEGORY_EARTH']
CAP = 1.6          # AUTHOR_BRIEF_R14: a World Wonder at its era's median and not above about 1.6 times it
CODE_OF = {'ZP': 'W1', 'ZQ': 'W2', 'ZR': 'W3'}


# ------------------------------------------------------------------ helpers
def tagline(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def vec(tag, child, vals):
    out = ['\t\t\t<%s>' % tag]
    for v in trim(vals):
        out.append(tagline(4, child, v))
    out.append('\t\t\t</%s>' % tag)
    return out


def global_techs():
    """Types of every bGlobal technology of the installed game (core + modules)"""
    out = set()
    for p in glob.glob(os.path.join(MOD, 'Assets', '**', '*TechInfos*.xml'), recursive=True):
        try:
            root = ET.parse(p).getroot()
        except ET.ParseError:
            continue
        for t in root.iter():
            if t.tag.split('}')[-1] != 'TechInfo':
                continue
            k = WR.kids(t)
            if WR.text(k.get('bGlobal')) == '1':
                out.add(WR.text(k.get('Type')))
    return out


# ------------------------------------------------------------------ one entry
def building_xml(b):
    t = 'BUILDING_' + b['key']
    col, cc, era, src = C.tech_info(b['tech'])
    b['_col'], b['_cc'], b['_era'], b['_src'] = col, cc, era, src
    b['cost'] = C.price('WW', b['tech'])
    S = []

    def one(tag, val):
        S.append((tag, [tagline(3, tag, val)]))

    one('iMaxGlobalInstances', 1)
    S.append(('MapCategoryTypes', ['\t\t\t<MapCategoryTypes>'] + [tagline(4, 'MapCategoryType', c) for c in EARTH]
              + ['\t\t\t</MapCategoryTypes>']))
    one('Description', 'TXT_KEY_' + t)
    one('Civilopedia', 'TXT_KEY_' + t + '_PEDIA')
    one('Strategy', 'TXT_KEY_' + t + '_STRATEGY')
    one('Advisor', b['adv'])
    one('ArtDefineTag', 'ART_DEF_' + t)
    one('MovieDefineTag', 'ART_DEF_MOVIE_' + b['key'])
    one('fVisibilityPriority', 1)
    one('PrereqTech', b['tech'])
    if b.get('religion'):
        rel, bld = b['religion']
        one('ReligionType', rel)
        one('PrereqReligion', rel)
        S.append(('PrereqInCityBuildings', ['\t\t\t<PrereqInCityBuildings>', tagline(4, 'BuildingType', bld),
                                            '\t\t\t</PrereqInCityBuildings>']))
    if b.get('relonly'):
        one('PrereqReligion', b['relonly'])
    if b.get('free'):
        one('FreeBuilding', b['free'])
    if b.get('river'):
        one('bRiver', 1)
    if b.get('water'):
        one('bWater', 1)
        one('iMinAreaSize', 10)
    if b.get('terrain'):
        L = ['\t\t\t<PrereqOrTerrain>']
        for tr in b['terrain']:
            L += ['\t\t\t\t<PrereqTerrain>', tagline(5, 'TerrainType', tr), tagline(5, 'bPrereqTerrain', 1),
                  '\t\t\t\t</PrereqTerrain>']
        S.append(('PrereqOrTerrain', L + ['\t\t\t</PrereqOrTerrain>']))
    one('iCost', b['cost'])
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
                      'iCostComplexityModifier'), (2, 0, 1, 2)):
        one(nm, v)
    one('iHurryCostModifier', 100)
    for nm, v in b.get('ints', []):
        one(nm, v)
    if b.get('gp'):
        one('GreatPeopleUnitType', b['gp'][0])
        one('iGreatPeopleRateChange', b['gp'][1])
    if b.get('riverplot'):
        S.append(('RiverPlotYieldChanges', vec('RiverPlotYieldChanges', 'iYield', b['riverplot'])))
    if b.get('yields'):
        S.append(('YieldChanges', vec('YieldChanges', 'iYield', b['yields'])))
    if b.get('ymod'):
        S.append(('YieldModifiers', vec('YieldModifiers', 'iYield', b['ymod'])))
    if b.get('commerce'):
        S.append(('CommerceChanges', vec('CommerceChanges', 'iCommerce', b['commerce'])))
        if b['commerce'][2] > 0:
            S.append(('CommerceChangeDoubleTimes', vec('CommerceChangeDoubleTimes', 'iCommerce', (0, 0, 1000))))
    if b.get('cmod'):
        S.append(('CommerceModifiers', vec('CommerceModifiers', 'iCommerce', b['cmod'])))
    if b.get('bonuscom'):
        L = ['\t\t\t<BonusCommercePercentChanges>']
        for bo, vals in b['bonuscom']:
            L += ['\t\t\t\t<BonusCommercePercentChange>', tagline(5, 'BonusType', bo), '\t\t\t\t\t<CommercePercents>']
            L += [tagline(6, 'iCommercePercent', v) for v in trim(vals)]
            L += ['\t\t\t\t\t</CommercePercents>', '\t\t\t\t</BonusCommercePercentChange>']
        S.append(('BonusCommercePercentChanges', L + ['\t\t\t</BonusCommercePercentChanges>']))
    if b.get('specs'):
        L = ['\t\t\t<SpecialistCounts>']
        for s, n in b['specs']:
            L += ['\t\t\t\t<SpecialistCount>', tagline(5, 'SpecialistType', s), tagline(5, 'iSpecialistCount', n),
                  '\t\t\t\t</SpecialistCount>']
        S.append(('SpecialistCounts', L + ['\t\t\t</SpecialistCounts>']))
    if b.get('bonusprod'):
        L = ['\t\t\t<BonusProductionModifiers>']
        for bo, n in b['bonusprod']:
            L += ['\t\t\t\t<BonusProductionModifier>', tagline(5, 'BonusType', bo),
                  tagline(5, 'iProductonModifier', n), '\t\t\t\t</BonusProductionModifier>']
        S.append(('BonusProductionModifiers', L + ['\t\t\t</BonusProductionModifiers>']))
    if b.get('domxp'):
        L = ['\t\t\t<DomainFreeExperiences>']
        for d, n in b['domxp']:
            L += ['\t\t\t\t<DomainFreeExperience>', tagline(5, 'DomainType', d), tagline(5, 'iExperience', n),
                  '\t\t\t\t</DomainFreeExperience>']
        S.append(('DomainFreeExperiences', L + ['\t\t\t</DomainFreeExperiences>']))
    one('iAsset', 10)
    L = ['\t\t\t<Flavors>']
    for f, n in b['flav']:
        L += ['\t\t\t\t<Flavor>', tagline(5, 'FlavorType', f), tagline(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    S.append(('Flavors', L + ['\t\t\t</Flavors>']))
    one('iConquestProb', 100)
    one('bNukeImmune', 1)
    if b.get('props'):
        L = ['\t\t\t<PropertyManipulators>']
        for p, n in b['props']:
            L += ['\t\t\t\t<PropertySource>', tagline(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                  tagline(5, 'PropertyType', p), tagline(5, 'iAmountPerTurn', n), '\t\t\t\t</PropertySource>']
        S.append(('PropertyManipulators', L + ['\t\t\t</PropertyManipulators>']))
    ORDER = WR.schema_order()
    tags = [s[0] for s in S]
    # PrereqOrTerrain is engine-read but missing from the schema's list (104 live uses; gen_pa.py does the same)
    missing = [g for g in tags if g not in ORDER and g != 'PrereqOrTerrain']
    assert not missing, (b['key'], missing)
    assert len(tags) == len(set(tags)), (b['key'], tags)
    keys, last = {}, 0.0
    for g in tags:
        last = float(ORDER.index(g)) if g in ORDER else last + 0.1
        keys[g] = last
    S.sort(key=lambda s: keys[s[0]])
    L = ['\t\t<BuildingInfo>', tagline(3, 'Type', t)]
    for _, lines in S:
        L += lines
    return L + ['\t\t</BuildingInfo>']


def value_of(b, lines):
    el = ET.fromstring('\n'.join(lines))
    v = WR.value(WR.kids(el), WR.era_index(b['_era']))[0]
    tgt = C.targets().get(b['_era'], 0.0)
    return v, tgt, 1000.0 * v / b['cost']


# ------------------------------------------------------------------ text checks
def text_faults(key, s, kind):
    bad = []
    if any(ord(ch) > 127 for ch in s):
        bad.append('non-ASCII')
    for ch in ('%', '<', '>', '--'):
        if ch in s:
            bad.append('contains %r' % ch)
    if '&' in s and not re.search(r'&#\d+;', s):
        bad.append('raw &')
    if kind == 'name' and ':' in s:
        bad.append("':' in a Description")
    if kind == 'pedia':
        n = len(s.split())
        if not 90 <= n <= 160:
            bad.append('pedia %d words (90-160)' % n)
    if kind == 'strategy':
        n = len(re.findall(r'[.!?](\s|$)', s))
        if n < 1 or n > 2:
            bad.append('strategy %d sentences (1-2)' % n)
        if re.search(r'\d', s):
            bad.append('digit in strategy')
    return ['%s %s: %s' % (key, kind, x) for x in bad]


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines))


def plan_rows(batch):
    p = os.path.join(R14, 'plan', 'wonders_r14.tsv')
    with io.open(p, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    return [r for r in rows if r['batch'].strip() == CODE_OF[batch]]


def taken_by_threads():
    p = os.path.join(R14, 'plan', 'wonders_taken_by_threads.tsv')
    if not os.path.isfile(p):
        return None
    with io.open(p, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    return set(hz_r14._norm(r.get('name') or r.get('wonder') or '') for r in rows)


# ------------------------------------------------------------------ main
def run(batch, items, explained, header):
    """items: the batch table; explained: plan name -> why it is not (or not as planned) in the batch"""
    b_ = batch.lower()
    faults = []
    keys = [b['key'] for b in items]
    assert len(keys) == len(set(keys)), 'duplicate key'
    head = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch %s (round 14 "Cavalcade", Part III): %d World Wonders - %s. Generated by '
            '_work/gen_%s.py - do not edit by hand. -->' % (batch, len(items), header, b_),
            '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    body = []
    glob_t = global_techs()
    seen_tech = {}
    for b in items:
        info = C.tech_info(b['tech'])
        if info is None or info[2] is None:
            faults.append('%s: technology %s unknown' % (b['key'], b['tech']))
            continue
        if not info[3].startswith('live') or 'DISABLED' in info[3]:
            faults.append('%s: technology %s not live / disabled (%s)' % (b['key'], b['tech'], info[3]))
        if info[0] is None or info[0] < hz_r14.FIRST_COLUMN:
            faults.append('%s: technology %s at column %s (< %d)' % (b['key'], b['tech'], info[0], hz_r14.FIRST_COLUMN))
        if b['tech'] in glob_t:
            faults.append('%s: technology %s is bGlobal' % (b['key'], b['tech']))
        if b['tech'] in seen_tech:
            faults.append('%s: technology %s already used by %s' % (b['key'], b['tech'], seen_tech[b['tech']]))
        seen_tech[b['tech']] = b['key']
        lines = building_xml(b)
        body += lines
        v, tgt, per = value_of(b, lines)
        b['_value'], b['_target'], b['_per'] = v, tgt, per
        if per < tgt * 0.995:
            faults.append('%s: WEAK %.2f per 1000 < era median %.2f' % (b['key'], per, tgt))
        if per > tgt * CAP:
            faults.append('%s: STRONG %.2f per 1000 > %.1f x era median %.2f' % (b['key'], per, CAP, tgt))
        faults += text_faults(b['key'], b['name'], 'name')
        faults += text_faults(b['key'], b['pedia'], 'pedia')
        faults += text_faults(b['key'], b['strategy'], 'strategy')
        for k in ('icon', 'splash', 'palette', 'place'):
            faults += text_faults(b['key'], b[k], 'art')
        if not b.get('sources'):
            faults.append('%s: no source noted' % b['key'])
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % batch),
          head + body + ['\t</BuildingInfos>', '</Civ4BuildingInfos>', ''])

    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for b in items:
        t = 'TXT_KEY_BUILDING_' + b['key']
        for k, v in ((t, b['name']), (t + '_PEDIA', b['pedia']), (t + '_STRATEGY', b['strategy'])):
            tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % batch), tx)

    art = ['id\tkind\tsubject\tbrief']
    for b in items:
        i = b['key'].lower()
        pre = '%s; %s; ' % ((b.get('_era') or '').replace('C2C_ERA_', '').title(), b['place'])
        art.append('\t'.join((i, 'icon', b['name'], pre + b['icon'] + ' ' + b['palette'] +
                              ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        art.append('\t'.join((i, 'splash', b['name'], pre + b['splash'] + ' ' + b['palette'] +
                              ' World Wonder splash; no readable text.')))
    write(os.path.join(WORK, 'art_%s.tsv' % batch), art + [''])

    md = ['| name | Type | technology (live col / cost col) | era | iCost | value / 1000 (median, ratio) | effect |',
          '|---|---|---|---|---|---|---|']
    for b in items:
        if '_per' not in b:
            continue
        md.append('| %s | BUILDING_%s | %s (%s / %s) | %s | %d | %.2f (%.2f, %.2f) | %s |' % (
            b['name'], b['key'], b['tech'], b['_col'], b['_cc'], b['_era'].replace('C2C_ERA_', '').title(),
            b['cost'], b['_per'], b['_target'], b['_per'] / b['_target'], b['effect']))
    write(os.path.join(WORK, 'table_%s.md' % b_), md + [''])

    # plan coverage (decision 10: a row taken by a thread is dropped, the reserve steps in)
    names = set(hz_r14._norm(b['name']) for b in items) | set(hz_r14._norm(b.get('plan_name', '')) for b in items)
    taken = taken_by_threads()
    for r in plan_rows(batch):
        n = hz_r14._norm(r['name'])
        if taken is not None and n in taken:
            if n in names:
                faults.append('plan row %r is taken by a thread (wonders_taken_by_threads.tsv) but still written'
                              % r['name'])
            continue
        if r['slot'] == 'main' and n not in names and r['name'] not in explained:
            faults.append('plan main row %r missing and not explained' % r['name'])
        if r['slot'] == 'reserve' and n in names:
            pass
    print('%s: %d World Wonders written; taken_by_threads file %s' % (
        batch, len(items), 'ABSENT' if taken is None else 'present (%d rows)' % len(taken)))
    for b in items:
        if '_per' in b:
            print('  %-34s %-32s col %-3s cc %-3s cost %5d  v/1000 %5.2f (median %5.2f, x%.2f)  pedia %3d  strat %d'
                  % (b['key'], b['tech'], b['_col'], b['_cc'], b['cost'], b['_per'], b['_target'],
                     b['_per'] / b['_target'], len(b['pedia'].split()), len(b['strategy'].split())))
    for k, why in sorted(explained.items()):
        print('  EXPLAINED %s: %s' % (k, why))
    for f in faults:
        print('FAULT ' + f)
    print('%s: %d fault(s)' % (batch, len(faults)))
    return 1 if faults else 0
