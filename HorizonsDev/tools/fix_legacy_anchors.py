# -*- coding: utf-8 -*-
"""Coordinator fix after review F8/F10 (2026-11-10).

The DLL waives a PrereqAmountBuildings member once the builder's team knows that member's ObsoleteTech
(CvPlayer::canConstructInternal: `!currentTeam.isObsoleteBuilding(x) && count < needed`). Three legacy sets consisted only of
wonders that go obsolete, so their National Wonder would eventually need nothing at all. Each of those sets gets one
"anchor" member that never goes obsolete:

    Cradle of Humankind        -> Laetoli Footprints   (was obsolete at Sedentary Lifestyle)
    Megalithic Heritage Trail  -> Nabta Playa          (was obsolete at Calendar)
    Ironmasters' Institute     -> Brooklyn Bridge      (was obsolete at Teleportation)

Idempotent. Edits the staged XML in place (the batch generators in _work are not re-run after this).
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)


def drop_obsolete(path, btype, tech):
    raw = open(path, 'rb').read()
    text = raw.decode('utf-8')
    m = re.search(r'<Type>%s</Type>' % btype, text)
    assert m, btype
    end = text.index('</BuildingInfo>', m.end())
    entry = text[m.start():end]
    pat = re.compile(r'[ \t]*<ObsoleteTech>%s</ObsoleteTech>\r?\n' % tech)
    hits = pat.findall(entry)
    if not hits:
        assert '<ObsoleteTech>' not in entry, (btype, 'has a different ObsoleteTech')
        print('%s: already permanent' % btype)
        return
    assert len(hits) == 1
    new_entry = pat.sub('', entry, count=1)
    text = text[:m.start()] + new_entry + text[end:]
    open(path, 'wb').write(text.encode('utf-8'))
    print('%s: ObsoleteTech %s removed' % (btype, tech))


def retext(path, key, old, new):
    raw = open(path, 'rb').read()
    text = raw.decode('utf-8')
    m = re.search(r'<Tag>%s</Tag>\s*<English>(.*?)</English>' % key, text, re.S)
    assert m, key
    body = m.group(1)
    if old not in body:
        assert new in body, (key, 'neither old nor new wording found')
        print('%s: text already updated' % key)
        return
    text = text[:m.start(1)] + body.replace(old, new) + text[m.end(1):]
    open(path, 'wb').write(text.encode('utf-8'))
    print('%s: text updated' % key)


def p(*parts):
    return os.path.join(S, 'staging', *parts)


HP_B = p('HP', 'Modules', 'Horizons', 'Horizons_HP_CIV4BuildingInfos.xml')
HP_T = p('HP', 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_HP_CIV4GameText.xml')
HI_B = p('HI', 'Modules', 'Horizons', 'Horizons_HI_CIV4BuildingInfos.xml')

drop_obsolete(HP_B, 'BUILDING_HZ_LAETOLI_FOOTPRINTS', 'TECH_SEDENTARY_LIFESTYLE')
retext(HP_T, 'TXT_KEY_BUILDING_HZ_LAETOLI_FOOTPRINTS_STRATEGY',
       'it needs grassland, plains or scrub nearby and is lost at Sedentary Lifestyle.',
       'it needs grassland, plains or scrub nearby, and it never goes obsolete.')
drop_obsolete(HP_B, 'BUILDING_HZ_NABTA_PLAYA', 'TECH_CALENDAR')
retext(HP_T, 'TXT_KEY_BUILDING_HZ_NABTA_PLAYA_STRATEGY',
       "lie within the city's reach, and the Calendar makes it obsolete.",
       "lie within the city's reach, and it never goes obsolete.")
drop_obsolete(HI_B, 'BUILDING_HZ_BROOKLYN_BRIDGE', 'TECH_TELEPORTATION')
