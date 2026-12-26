# -*- coding: utf-8 -*-
"""Round 7, batch TR: map resources (imported by hz_validate_r7.py).

Rules: content\\r7\\ENGINE_FACTS_R7_BONUS.md, Recommendations (a) and the traps T1-T11 (cited in the messages).
  bonus entries      naming; a live class with spacing range 0 (MISC on land, SEAFOOD at sea - T1); iPlacementOrder
                     0..15, 9 expected (T7); iConstAppearance > 0; no bNormalize (T3); MAPCATEGORY_EARTH; a terrain
                     rule on live Earth terrains; relief flags on land; plain AND variant water terrains at sea (T8);
                     latitude limits on the 0..14 scale (T2); three plot yields; +1 / -1 health or happiness at most (T11)
  bonus art defines  every new resource has one in the run (T4: a missing one crashes the game at start);
                     FontButtonIndex inside the glyph grid; the model may still be missing (WARN until it is staged)
  improvement merge  entries for LIVE improvements: only Type, BonusTypeStructs and - exactly where the live
                     improvement has one - a verbatim PropertyManipulators block (T5); only the batch's own resources;
                     every later stage of an improvement chain must trade the resource too
"""
import collections
import os
import sys

from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r7  # noqa: E402

HZ = os.path.dirname(HERE)
ASSETS = os.path.join(os.path.dirname(HZ), 'Assets')
SPACED = {'BONUSCLASS_CROP': 2, 'BONUSCLASS_LUXURY': 2, 'BONUSCLASS_PRODUCTION': 2, 'BONUSCLASS_STRATEGIC': 1, 'BONUSCLASS_LIVESTOCK': 3}
PLAIN_WATER = ('TERRAIN_COAST', 'TERRAIN_OCEAN')
STRUCT_TAGS = ('BonusType', 'bBonusMakesValid', 'bBonusTrade', 'bObsoleteBonusMakesValid', 'iDiscoverRand', 'iDepletionRand', 'YieldChanges')
_cache = {}


def ln(el):
    t = el.tag
    if not isinstance(t, str):
        return None
    return t.rsplit('}', 1)[-1]


def kids(el):
    return [c for c in el if ln(c) is not None]


def txt(el):
    return (el.text or '').strip() if el is not None else None


def _int(tags, name, default=None):
    v = txt(tags.get(name))
    if v in (None, ''):
        return default
    try:
        return int(v)
    except ValueError:
        return 'bad'


def live_terrains():
    """TERRAIN_* -> {'earth': bool, 'water': bool} of the core terrain file and Pepper2000's."""
    if 'terr' not in _cache:
        d = {}
        for p in (os.path.join(ASSETS, 'XML', 'Terrain', 'CIV4TerrainInfos.xml'),
                  os.path.join(ASSETS, 'Modules', 'Pepper2000', 'P2K_CIV4TerrainInfos.xml')):
            if not os.path.exists(p):
                continue
            root = etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
            for e in root.iter():
                if ln(e) != 'TerrainInfo':
                    continue
                tn = [c for c in kids(e) if ln(c) == 'Type']
                if not tn:
                    continue
                cats = [txt(c) for c in e.iter() if ln(c) == 'MapCategoryType']
                d[txt(tn[0])] = {'earth': 'MAPCATEGORY_EARTH' in cats, 'water': 'MAPCATEGORY_AQUATIC' in cats}
        _cache['terr'] = d
    return _cache['terr']


def live_improvements():
    """IMPROVEMENT_* -> {'pm': canonical PropertyManipulators or None, 'up': ImprovementUpgrade or None} of the game
    without the Horizons module."""
    if 'imp' not in _cache:
        sys.path.insert(0, os.path.join(HZ, 'survey'))
        import c2c_model as M
        files = M.files_matching(os.path.join(M.XML, 'Terrain'), 'CIV4ImprovementInfos.xml', recursive=False)
        leaves, disabled = M.module_leaf_dirs('listed')
        for d in leaves:
            if os.path.basename(d).lower() != 'horizons':
                files += M.files_matching(d, '_CIV4ImprovementInfos.xml')
        merged, log = M.load_infos(files, 'ImprovementInfo')
        out = {}
        for t, e in merged.items():
            pm = e.el('PropertyManipulators')
            up = e.get('ImprovementUpgrade')
            out[t] = {'pm': canon(pm) if pm is not None and len(kids(pm)) else None, 'up': up if up and up != 'NONE' else None}
        _cache['imp'] = out
    return _cache['imp']


def canon(el):
    """A comparable form of an XML block: (tag, text, children), comments and white space ignored."""
    return (ln(el), txt(el) if not len(kids(el)) else '', tuple(canon(c) for c in kids(el)))


def _listed(tags, block, item, type_tag, flag_tag):
    """Types of a <TerrainBooleans>-style list whose flag is 1; (types, problems)."""
    out, bad = [], []
    if block not in tags:
        return out, bad
    for it in kids(tags[block]):
        sub = dict((ln(c), txt(c)) for c in kids(it))
        if ln(it) != item or type_tag not in sub:
            bad.append('<%s> holds <%s> without <%s>' % (block, ln(it), type_tag))
            continue
        if sub.get(flag_tag) != '1':
            bad.append('%s without <%s>1 has no effect' % (sub[type_tag], flag_tag))
            continue
        out.append(sub[type_tag])
    return out, bad


def check(ctx, bon):
    rep = ctx.rep
    terr = live_terrains()
    arts = dict((t, i) for t, i in ctx.misc.get('BonusArtInfo', {}).items())
    art_files = bool(arts)
    for t, info in sorted(bon.items()):
        rn, tags = info['file'], info['tags']
        name = t[len('BONUS_HZ_'):] if t.startswith('BONUS_HZ_') else t.split('BONUS_', 1)[-1]
        for tag, want in (('Description', 'TXT_KEY_BONUS_HZ_' + name), ('Civilopedia', 'TXT_KEY_BONUS_HZ_%s_PEDIA' % name),
                          ('ArtDefineTag', 'ART_DEF_BONUS_HZ_' + name)):
            v = txt(tags.get(tag))
            if v is None:
                rep.err(rn, t, 'missing <%s> (%s)' % (tag, want))
            elif v != want:
                rep.err(rn, t, '<%s> is %s; the naming rule needs %s' % (tag, v, want))
        if 'TechReveal' not in tags:
            rep.warn(rn, t, 'no <TechReveal>: a missing technology counts as known, the resource is visible from the first turn')
        if 'TechCityTrade' not in tags:
            rep.warn(rn, t, 'no <TechCityTrade>: the resource can be connected from the first turn')
        # ---- terrain rule
        ters, bad = _listed(tags, 'TerrainBooleans', 'TerrainBoolean', 'TerrainType', 'bTerrain')
        feats, bad2 = _listed(tags, 'FeatureBooleans', 'FeatureBoolean', 'FeatureType', 'bFeature')
        fters, bad3 = _listed(tags, 'FeatureTerrainBooleans', 'FeatureTerrainBoolean', 'TerrainType', 'bFeatureTerrain')
        for b in bad + bad2 + bad3:
            rep.warn(rn, t, b)
        if not ters and not feats:
            rep.err(rn, t, 'no terrain rule (<TerrainBooleans>, or <FeatureBooleans> with <FeatureTerrainBooleans>): the resource can stand nowhere')
        if feats and not fters:
            rep.err(rn, t, '<FeatureBooleans> without <FeatureTerrainBooleans>: a feature only counts together with a listed feature terrain')
        if fters and not feats:
            rep.warn(rn, t, '<FeatureTerrainBooleans> without <FeatureBooleans> has no effect')
        water = land = 0
        for x in ters + fters:
            ti = terr.get(x)
            if ti is None:
                rep.err(rn, t, 'unknown terrain %s' % x)
            elif x in ('TERRAIN_PEAK', 'TERRAIN_HILL', 'TERRAIN_NONE'):
                rep.err(rn, t, '%s is not a plot terrain (use the relief flags bHills / bPeaks)' % x)
            elif not ti['earth']:
                rep.err(rn, t, '%s is not an Earth terrain: the new map resources are Earth only (section 1.6)' % x)
            elif ti['water']:
                water += 1
            else:
                land += 1
        sea = water > 0 and land == 0
        if water and land:
            rep.warn(rn, t, 'water and land terrains mixed: the resource may land on either')
        if water:
            listed = set(ters)
            if not listed & set(PLAIN_WATER):
                rep.err(rn, t, 'water terrains without TERRAIN_COAST / TERRAIN_OCEAN: when the map is made all water is still plain '
                               'coast or ocean, so the resource would never be placed (T8)')
            elif listed <= set(PLAIN_WATER):
                rep.warn(rn, t, 'only the plain water terrains are listed: in a running game the water is _POLAR / _TROPICAL / SEA / '
                                'LAKE variants and canHaveBonus fails there - list all variants (T8)')
        # ---- class and order
        cls = txt(tags.get('BonusClassType'))
        if not cls:
            rep.err(rn, t, 'missing <BonusClassType>: the AI indexes an array with it, -1 writes outside the array (T6)')
        elif cls in SPACED:
            rep.err(rn, t, '%s keeps %d plots (plus world size) between its resources and the live ones fill that: a new resource '
                           'there gets 0 copies, or wipes out live ones with an early order (T1). Use BONUSCLASS_MISC on land, '
                           'BONUSCLASS_SEAFOOD at sea' % (cls, SPACED[cls]))
        elif cls not in ('BONUSCLASS_MISC', 'BONUSCLASS_SEAFOOD'):
            rep.err(rn, t, '%s is not a class for map resources (BONUSCLASS_MISC on land, BONUSCLASS_SEAFOOD at sea)' % cls)
        elif cls == 'BONUSCLASS_SEAFOOD' and not sea and (ters or fters):
            rep.warn(rn, t, 'BONUSCLASS_SEAFOOD on a resource with land terrains')
        elif cls == 'BONUSCLASS_MISC' and sea:
            rep.warn(rn, t, 'a sea resource in BONUSCLASS_MISC (the guide uses BONUSCLASS_SEAFOOD; both have range 0)')
        order = _int(tags, 'iPlacementOrder')
        if order is None or order == 'bad' or not 0 <= order <= 15:
            rep.err(rn, t, '<iPlacementOrder> must be 0..15 (found %s): -1 or nothing means "not a map resource", the placement '
                           'loop runs 0..15 (T7)' % txt(tags.get('iPlacementOrder')))
        elif order != 9:
            rep.warn(rn, t, '<iPlacementOrder> %d; 9 is the tested value (after every live Earth resource, so that none loses a copy)' % order)
        const = _int(tags, 'iConstAppearance', 0)
        if const == 'bad' or const <= 0:
            rep.err(rn, t, '<iConstAppearance> must be above 0 (found %s): it is what makes a bonus a map resource for the pedia and '
                           'the trade screens' % txt(tags.get('iConstAppearance')))
        if 'Rands' in tags:
            rv = [txt(c) for c in kids(tags['Rands'])]
            if len(rv) != 4 or not all(v.lstrip('-').isdigit() for v in rv):
                rep.err(rn, t, '<Rands> needs iRandApp1 .. iRandApp4 as whole numbers (found %s)' % ', '.join(rv))
        else:
            rep.warn(rn, t, 'no <Rands>: the count has no random part (live resources use 25 each, 50 at sea)')
        tiles = _int(tags, 'iTilesPer', 0)
        if tiles == 'bad' or tiles <= 0:
            rep.warn(rn, t, 'no <iTilesPer>: the count does not grow with the number of eligible plots')
        if txt(tags.get('bNormalize')) == '1':
            rep.err(rn, t, '<bNormalize>1: start normalisation takes the LAST fitting map resource - ours - and puts it beside every capital (T3)')
        if txt(tags.get('bArea')) == '1':
            rep.warn(rn, t, '<bArea>1 ("one land mass first"): the recipe leaves it 0')
        cats = [txt(c) for c in kids(tags['MapCategoryTypes'])] if 'MapCategoryTypes' in tags else []
        if cats != ['MAPCATEGORY_EARTH']:
            rep.err(rn, t, '<MapCategoryTypes> must be exactly MAPCATEGORY_EARTH (found %s): the second lock that keeps the resource '
                           'off the Moon, Mars and space plots' % (', '.join(cats) or 'none'))
        # ---- relief
        relief = [x for x in ('bHills', 'bFlatlands', 'bPeaks') if txt(tags.get(x)) == '1']
        if land and not relief:
            rep.err(rn, t, 'a land resource needs bHills, bFlatlands or bPeaks: with none of them it can stand nowhere')
        if sea and relief:
            rep.warn(rn, t, 'relief flags on a sea resource have no effect')
        # ---- latitude
        for tag in ('iMinLatitude', 'iMaxLatitude'):
            v = _int(tags, tag)
            if v == 'bad':
                rep.err(rn, t, '<%s> must be a whole number' % tag)
            elif v is not None and v > 14 and not (tag == 'iMaxLatitude' and v == 90):
                rep.warn(rn, t, '<%s> %d: the installed scale runs from 0 (equator) to about 14 (pole), 6.4 real degrees a unit (T2)' % (tag, v))
        mx = _int(tags, 'iMaxLatitude')
        if mx not in (None, 'bad', 90) and not sea:
            rep.warn(rn, t, '<iMaxLatitude> on a land resource: on every map script but C2C_Sol the number is plain degrees and removes '
                            'the resource from all but an equatorial strip - prefer terrain and features (T2)')
        # ---- yields, health, happiness
        if 'YieldChanges' in tags:
            ys = [txt(c) for c in kids(tags['YieldChanges'])]
            if len(ys) != 3 or not all(v.lstrip('-').isdigit() for v in ys):
                rep.err(rn, t, '<YieldChanges> needs exactly three whole numbers: food, production, commerce (found %s)' % ', '.join(ys))
            elif sum(int(v) for v in ys) > 4:
                rep.warn(rn, t, 'plot yields sum to %d; 108 of the 118 live map resources sum to 3' % sum(int(v) for v in ys))
        else:
            rep.warn(rn, t, 'no <YieldChanges>: the resource adds nothing to its plot')
        for tag in ('iHealth', 'iHappiness'):
            v = _int(tags, tag, 0)
            if v == 'bad' or abs(v) > 1:
                rep.warn(rn, t, '<%s> %s: it counts once in EVERY city with access (T11); live map resources give 1 at most' % (tag, txt(tags.get(tag))))
        for tag in ('PropertyManipulators', 'Categories', 'iPlayer'):
            if tag in tags:
                rep.warn(rn, t, '<%s>: no live map resource uses it' % tag)
        # ---- art define (T4)
        art = txt(tags.get('ArtDefineTag'))
        if art and art not in arts:
            rep.err(rn, t, 'art define %s is not in a *_CIV4ArtDefines_Bonus.xml of this run: a bonus without its art define '
                           'crashes the game at start (T4)%s' % (art, '' if art_files else ' - the batch stages no bonus art-define file'))
    # ---- art defines
    used = set(txt(i['tags'].get('ArtDefineTag')) for i in bon.values())
    for t, info in sorted(arts.items()):
        rn, tags = info['file'], info['tags']
        if hz_r7.BONUS_BATCHES and not any(rn.replace('\\', '/').split('/')[-1].startswith('Horizons_%s_' % b) for b in hz_r7.BONUS_BATCHES):
            continue
        if t not in used:
            rep.warn(rn, t, 'bonus art define not used by any staged resource')
        idx = _int(tags, 'FontButtonIndex')
        if idx in (None, 'bad'):
            rep.err(rn, t, '<FontButtonIndex> must be a whole number')
        elif idx >= 250:
            rep.err(rn, t, '<FontButtonIndex> %d lies beyond the glyph grid (0..249; 233..249 are the 17 free cells)' % idx)
        elif idx < 0 and idx != -364:
            rep.err(rn, t, '<FontButtonIndex> %d: a negative index other than -364 ("no own icon") points outside the bonus rows' % idx)
        name = t[len('ART_DEF_BONUS_HZ_'):].lower() if t.startswith('ART_DEF_BONUS_HZ_') else ''
        want = 'Art/Interface/Buttons/Horizons/hz_bonus_%s.dds' % name
        if name and (txt(tags.get('Button')) or '').replace('\\', '/').lower() != want.lower():
            rep.warn(rn, t, '<Button> is %s; the painted icon goes to %s' % (txt(tags.get('Button')), want))
        try:
            if abs(float(txt(tags.get('fScale')) or 1.0) - 1.0) > 1e-6:
                rep.warn(rn, t, '<fScale> %s: the pack\'s models are built in world units, fScale 1.0' % txt(tags.get('fScale')))
        except ValueError:
            pass
    check_improvement_merges(ctx, bon)


def check_improvement_merges(ctx, bon):
    rep = ctx.rep
    merges = ctx.misc.get('ImprovementMerge', {})
    live = live_improvements()
    trades = collections.defaultdict(set)       # improvement -> resources it trades after the merge
    hooked = set()
    for t, info in sorted(merges.items()):
        rn, tags = info['file'], info['tags']
        li = live.get(t)
        if li is None:
            rep.err(rn, t, 'merge entry for an improvement that is not live')
            continue
        for tag in tags:
            if tag not in ('Type', 'BonusTypeStructs', 'PropertyManipulators'):
                rep.err(rn, t, '<%s> in a merge entry for a live improvement: a restated tag REPLACES the live value - only Type, '
                               'BonusTypeStructs and the verbatim PropertyManipulators belong here' % tag)
        pm = tags.get('PropertyManipulators')
        mine = canon(pm) if pm is not None and len(kids(pm)) else None
        if li['pm'] is not None and mine is None:
            rep.err(rn, t, 'the live improvement has <PropertyManipulators> and the merge entry does not restate them: the merge would '
                           'silently remove its pollution (T5) - copy the live block verbatim')
        elif li['pm'] is not None and mine != li['pm']:
            rep.err(rn, t, 'the restated <PropertyManipulators> differ from the live block (they replace it): copy the live block verbatim (T5)')
        elif li['pm'] is None and mine is not None:
            rep.err(rn, t, 'the live improvement has no <PropertyManipulators>; the merge entry would add some')
        if 'BonusTypeStructs' not in tags or not kids(tags['BonusTypeStructs']):
            rep.err(rn, t, 'merge entry without <BonusTypeStructs>: it hooks up nothing')
            continue
        seen = set()
        for st in kids(tags['BonusTypeStructs']):
            sub = dict((ln(c), c) for c in kids(st))
            b = txt(sub.get('BonusType'))
            if ln(st) != 'BonusTypeStruct' or not b:
                rep.err(rn, t, '<BonusTypeStructs> holds an entry without <BonusType>')
                continue
            if b in seen:
                rep.err(rn, t, '%s listed twice' % b)
            seen.add(b)
            if b not in bon:
                rep.err(rn, t, '%s is not a new resource of this batch: restating a live resource would change its values on the '
                               'live improvement (the merge works per resource and per field)' % b)
                continue
            hooked.add(b)
            for tag in sub:
                if tag not in STRUCT_TAGS:
                    rep.err(rn, t, '%s: <%s> is not a tag of a BonusTypeStruct' % (b, tag))
            if txt(sub.get('bBonusTrade')) == '1':
                trades[t].add(b)
            else:
                rep.warn(rn, t, '%s without <bBonusTrade>1: the improvement would not connect the resource' % b)
            if 'iDiscoverRand' in sub and txt(sub['iDiscoverRand']) not in ('', '0'):
                rep.warn(rn, t, '%s: <iDiscoverRand> lets every such improvement without a resource roll for it each turn - a lever '
                                'to be chosen on purpose (section 4.2)' % b)
            if 'YieldChanges' in sub:
                ys = [txt(c) for c in kids(sub['YieldChanges'])]
                if len(ys) != 3 or not all(v.lstrip('-').isdigit() for v in ys):
                    rep.err(rn, t, '%s: <YieldChanges> needs exactly three whole numbers' % b)
    # every later stage of a chain must trade the resource too (an upgrade that would lose the resource is refused)
    for t in sorted(trades):
        up = live.get(t, {}).get('up')
        hops = 0
        while up and hops < 12:
            hops += 1
            missing = sorted(b for b in trades[t] if b not in trades.get(up, ()))
            if missing:
                rep.warn(merges[t]['file'], t, 'grows into %s, which does not trade %s: on these resources the improvement would never '
                                               'upgrade (hook a resource to EVERY member of its chain, section 4.3)' % (up, ', '.join(missing)))
                break
            up = live.get(up, {}).get('up')
    if merges or bon:
        for b in sorted(set(bon) - hooked):
            rep.warn(bon[b]['file'], b, 'no improvement trades it (legal: its plot yield and RawVicinityBonus buildings work, but it is '
                                        'connected only by a city on the plot, a fort or a provider building)')
