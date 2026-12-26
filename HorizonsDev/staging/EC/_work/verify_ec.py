# -*- coding: utf-8 -*-
"""verify_ec.py - independent checker of the STAGED files of batch EC (reads the XML, not the generator's table).

Checks (DECISIONS_R11 11, PRIMER_R11 4.12, memory note c2c-event-authoring-gotchas):
  * 20 triggers, 20 events; stories_EC.tsv lists every trigger once with era, rank, thread, tech;
  * exactly two stories per era 01-10 with ranks 4 and 5, exactly two per thread RX RR RV RQ LB LF LQ LE LM LA;
  * the era number in the Type (E<nn>) = the era of the AND technology (round-11 plan / draft, else the registry);
  * every trigger: iWeight -1, PythonCanDo hzGrandeurStoryTurn, bPickCity 1, not recurring, one AND tech and no OR
    techs, ObsoleteTechs = exactly the era gateway two eras later (none for eras 9 and 10), exactly ONE event;
  * every event: bPickCity 1, no cost of any kind (no negative number, no tech, no tech percent, no culture, no
    population loss, no building / bonus / improvement / route / feature change), no forbidden tag
    (iTechPercent, iFood, iFoodPercent, Properties, BuildingExtraHappies, BuildingExtraHealths, iMaxPillage,
    AdditionalEvents ...), at least one effect, gold within the era envelope;
  * every text key named in the XML exists in the GameText file, and the GameText holds no other key; texts ASCII,
    no raw markup characters, no percent sign outside placeholders;
  * art_EC.tsv has one 'event' row per trigger whose id matches the EventArt path;
  * the main technology of every live-tech story lies at live column 25 or later (DECISIONS_R11 3).
Run: python verify_ec.py   (exit 1 on any error)
"""
import os, re, sys, csv, collections
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(OUT))
R11 = os.path.join(HZ, 'content', 'r11')
NS = '{x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml}'
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'STELLAR']
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
            'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE',
            'TECH_GALACTIC_LIFESTYLE']
THREADS = ['RX', 'RR', 'RV', 'RQ', 'LB', 'LF', 'LQ', 'LE', 'LM', 'LA']
GOLD_MAX = {1: 120, 2: 250, 3: 350, 4: 1000, 5: 1800, 6: 2500, 7: 5000, 8: 8000, 9: 12000, 10: 12000}
ALLOWED_EVENT_TAGS = {'Type', 'Description', 'bPickCity', 'iGold', 'iRandomGold', 'bGameSpeedScale', 'iHappy',
                      'iHealth', 'iHappyTurns', 'FreeSpecialistCounts', 'Button', 'iAIValue'}
FORBIDDEN = {'iTechPercent', 'iTechCostPercent', 'Tech', 'iFood', 'iFoodPercent', 'Properties', 'BuildingExtraHappies',
             'BuildingExtraHealths', 'iMaxPillage', 'AdditionalEvents', 'iCulture', 'iPopulationChange',
             'BuildingType', 'Building', 'iBuildingChange', 'BonusType', 'ImprovementType', 'RouteType', 'FeatureType',
             'iRevoltTurns', 'iHurryAnger', 'iMinPillage', 'iHealthPercent', 'iUnhappy'}
SPECS = {'SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST', 'SPECIALIST_MERCHANT',
         'SPECIALIST_ENGINEER', 'SPECIALIST_CELEBRITY'}

errors, notes = [], []


def err(m):
    errors.append(m)


def tsv(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def era_of():
    out = {}
    for r in tsv(os.path.join(R11, 'names_existing_r11.tsv')):
        if r.get('kind') == 'tech':
            e = (r.get('tech_era') or '').strip().upper().replace('GALACTIC', 'STELLAR')
            if e in ERAS:
                out[r['type']] = ERAS.index(e)
    final = os.path.isfile(os.path.join(R11, 'TECH_PLAN_R11.final'))   # reviewer r11-rev-m2: dropped rows are gone
    for r in tsv(os.path.join(R11, 'TECH_DRAFT_R11.tsv')):
        if r.get('type') and not final and (r.get('priority') or '').strip() != 'spare':
            out[r['type'].strip()] = ERAS.index(r['era'].strip().upper())
    p = os.path.join(R11, 'TECH_PLAN_R11.tsv')
    if os.path.isfile(p):
        for r in tsv(p):
            if (r.get('round') or '').strip() == '11' and r.get('type') and r.get('era'):
                out[r['type'].strip()] = ERAS.index(r['era'].strip().upper())
    return out


def strip(t):
    return t.replace(NS, '')


def kids(e):
    return [(strip(c.tag), c) for c in e]


def main():
    trig = ET.parse(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_EC_CIV4EventTriggerInfos.xml')).getroot()
    evs = ET.parse(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_EC_CIV4EventInfos.xml')).getroot()
    txtp = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_EC_CIV4GameText.xml')
    txt = ET.parse(txtp).getroot()
    texts = {}
    for t in txt:
        tag = t.find('{http://www.firaxis.com}Tag')
        en = t.find('{http://www.firaxis.com}English')
        if tag is None:
            tag, en = t.find('Tag'), t.find('English')
        texts[tag.text] = en.text or ''
    eras = era_of()
    grid = {}
    for r in tsv(os.path.join(R11, 'weave', 'grid_after.tsv')):
        grid[r['type']] = (r.get('x_old') or '').strip()
    pace = {r['trigger']: r for r in tsv(os.path.join(OUT, 'stories_EC.tsv'))}
    art = {r['id']: r for r in tsv(os.path.join(OUT, 'art_EC.tsv'))}
    used_keys = set()
    event_infos = {}
    for e in evs.iter(NS + 'EventInfo'):
        d = dict(kids(e))
        event_infos[d['Type'].text] = e
    triggers = list(trig.iter(NS + 'EventTriggerInfo'))
    if len(triggers) != 20:
        err('%d triggers (want 20)' % len(triggers))
    if len(event_infos) != 20:
        err('%d events (want 20)' % len(event_infos))
    per_era = collections.defaultdict(list)
    per_thread = collections.Counter()
    referenced_events = set()
    for t in triggers:
        d = dict(kids(t))
        ty = d['Type'].text
        m = re.match(r'^EVENTTRIGGER_HZ_EC_E(\d\d)_[A-Z0-9_]+$', ty)
        if not m:
            err('%s: Type shape' % ty)
            continue
        nn = int(m.group(1))
        if d.get('iWeight') is None or d['iWeight'].text != '-1':
            err('%s: iWeight is not -1' % ty)
        if d.get('PythonCanDo') is None or d['PythonCanDo'].text != 'hzGrandeurStoryTurn':
            err('%s: PythonCanDo is not hzGrandeurStoryTurn' % ty)
        if d.get('bPickCity') is None or d['bPickCity'].text != '1':
            err('%s: bPickCity is not 1' % ty)
        if d.get('bRecurring') is not None and d['bRecurring'].text == '1':
            err('%s: recurring' % ty)
        if d.get('OrPreReqs') is not None:
            err('%s: OR technologies' % ty)
        ands = [c.text for c in d['AndPreReqs']] if d.get('AndPreReqs') is not None else []
        if len(ands) != 1:
            err('%s: %d AND technologies (want 1)' % (ty, len(ands)))
            continue
        tech = ands[0]
        if eras.get(tech) != nn:
            err('%s: era E%02d but %s is era %s' % (ty, nn, tech, eras.get(tech)))
        x = grid.get(tech, '')
        if x.isdigit() and int(x) <= 24:
            err('%s: %s at live column %s (cut-off 24)' % (ty, tech, x))
        obs = [c.text for c in d['ObsoleteTechs']] if d.get('ObsoleteTechs') is not None else []
        want = [GATEWAYS[nn + 2]] if nn + 2 < len(GATEWAYS) else []
        if obs != want:
            err('%s: ObsoleteTechs %s (want %s)' % (ty, obs, want))
        evl = [c.text for c in d['Events']]
        if len(evl) != 1:
            err('%s: %d events (want exactly one choice)' % (ty, len(evl)))
        referenced_events.update(evl)
        for k in [c.text for c in d['WorldNewsTexts']] + [c.find(NS + 'Text').text for c in d['TriggerTexts']]:
            used_keys.add(k)
            if k not in texts:
                err('%s: text key %s missing' % (ty, k))
        p = pace.get(ty)
        if p is None:
            err('%s: not in stories_EC.tsv' % ty)
        else:
            if int(p['era']) != nn or p['tech'] != tech:
                err('%s: stories_EC.tsv row disagrees (era %s, tech %s)' % (ty, p['era'], p['tech']))
            per_era[nn].append(int(p['rank']))
            per_thread[p['thread']] += 1
        aid = os.path.splitext(os.path.basename(d['EventArt'].text))[0]
        if aid not in art or art[aid]['kind'] != 'event' or ty not in art[aid]['subject']:
            err('%s: no matching event row %s in art_EC.tsv' % (ty, aid))
        for ename in evl:
            e = event_infos.get(ename)
            if e is None:
                err('%s: event %s not defined' % (ty, ename))
                continue
            ed = dict(kids(e))
            tags = set(ed)
            if tags & FORBIDDEN:
                err('%s: forbidden tag(s) %s' % (ename, sorted(tags & FORBIDDEN)))
            if tags - ALLOWED_EVENT_TAGS:
                err('%s: tag(s) outside the whitelist %s' % (ename, sorted(tags - ALLOWED_EVENT_TAGS)))
            if ed.get('bPickCity') is None or ed['bPickCity'].text != '1':
                err('%s: bPickCity is not 1' % ename)
            for k, c in ed.items():
                if c.text and re.match(r'^-\d+$', c.text.strip()):
                    err('%s: negative %s (a cost)' % (ename, k))
            gold = int(ed['iGold'].text) if 'iGold' in ed else 0
            rgold = int(ed['iRandomGold'].text) if 'iRandomGold' in ed else 0
            if rgold and not gold:
                err('%s: iRandomGold without iGold' % ename)
            if gold + rgold > GOLD_MAX[nn]:
                err('%s: gold %d above the era envelope %d' % (ename, gold + rgold, GOLD_MAX[nn]))
            if (gold or rgold) and 'bGameSpeedScale' not in ed:
                err('%s: gold without bGameSpeedScale' % ename)
            effects = [k for k in ('iGold', 'iHappy', 'iHealth', 'iHappyTurns', 'FreeSpecialistCounts') if k in ed]
            if not effects:
                err('%s: no effect' % ename)
            for k in ('iHappy', 'iHealth'):
                if k in ed and int(ed[k].text) > 1:
                    err('%s: %s above 1' % (ename, k))
            if 'FreeSpecialistCounts' in ed:
                for fs in ed['FreeSpecialistCounts']:
                    fd = dict(kids(fs))
                    if fd['SpecialistType'].text not in SPECS or fd['iFreeSpecialistCount'].text != '1':
                        err('%s: free specialist must be one live specialist' % ename)
            k = ed['Description'].text
            used_keys.add(k)
            if k not in texts:
                err('%s: text key %s missing' % (ename, k))
    if set(event_infos) - referenced_events:
        err('events not used by a trigger: %s' % sorted(set(event_infos) - referenced_events))
    for nn in range(1, 11):
        if sorted(per_era.get(nn, [])) != [4, 5]:
            err('era %02d: ranks %s (want [4, 5])' % (nn, sorted(per_era.get(nn, []))))
    for th in THREADS:
        if per_thread.get(th, 0) != 2:
            err('thread %s: %d stories (want 2)' % (th, per_thread.get(th, 0)))
    if set(per_thread) - set(THREADS):
        err('threads outside EC: %s' % sorted(set(per_thread) - set(THREADS)))
    if set(texts) - used_keys:
        err('unreferenced text keys: %s' % sorted(set(texts) - used_keys))
    for k, v in texts.items():
        try:
            v.encode('ascii')
        except UnicodeEncodeError:
            err('%s: non-ASCII text' % k)
        if re.search(r'[<>&]', v):
            err('%s: raw markup character' % k)
        if '%' in re.sub(r'%s\d+_[a-z_]+', '', v):
            err('%s: bare percent sign' % k)
    raw = open(txtp, encoding='ascii').read()
    if '&' in raw:
        err('GameText file holds an ampersand')
    print('triggers %d, events %d, text keys %d, art rows %d, pacing rows %d' % (
        len(triggers), len(event_infos), len(texts), len(art), len(pace)))
    print('ranks per era: %s' % ', '.join('E%02d %s' % (k, sorted(v)) for k, v in sorted(per_era.items())))
    print('stories per thread: %s' % ', '.join('%s %d' % (t, per_thread[t]) for t in THREADS))
    if errors:
        print('VERIFY_EC: %d ERROR(S)' % len(errors))
        for e in errors:
            print('  - ' + e)
        return 1
    print('VERIFY_EC: OK (0 errors)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
