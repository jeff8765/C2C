# -*- coding: utf-8 -*-
"""stories_scan_r11.py - reviewer's scan of the sixty round-11 stories (batches EA EB EC) against the engine traps.

Reads the STAGED trigger, event and GameText XML of the three batches with a real XML parser (comments kept, so the
generator's "<!-- RX the Helix: ... rank 4 -->" line can be compared) and proves for every story:

  S1  exactly one event choice; the event exists and is used by no other trigger
  S2  the choice has NO cost of any kind: whitelist of tags (gold, random gold with gold, speed scaling, +happy,
      +health, festival turns, one free live specialist); no negative number anywhere; no culture, tech, tech
      percent, food, Properties, BuildingExtra*, pillage, population, building / bonus / plot change,
      AdditionalEvents, PythonCanDo on the event (PRIMER_R11 4.12, memory c2c-event-authoring-gotchas)
  S3  once per civilization: no bRecurring, no bGlobal / bTeam / bSinglePlayer tricks on the trigger
  S4  bPickCity 1 on trigger and event
  S5  ObsoleteTechs = the era gateway two eras later; none in eras 9 and 10
  S6  pacer: PythonCanDo hzGrandeurStoryTurn, iWeight -1
  S7  era number in the Type = era of the one AND technology on the NEW grid (round-11 plan row, else the draft
      row = PROVISIONAL, else the live tech's era); no OR technologies
  S8  the technology is alive: not bDisable, not bGlobal (religion founding, decision 15), not a plan leaf, at
      column 25 or later (live column for live techs, decision 3)
  S9  thread / technology rule of decision 11: a round-11 technology belongs to the story's thread; a live
      technology only where the thread has no technology of that era (plan, else draft)
  S10 ranks and counts: six stories per era over the three batches, ranks 0-5 once each, the batch's own two ranks
      per era (EA 0/1, EB 2/3, EC 4/5), two stories per thread, threads per decision 11
  S11 every text key named in the XML exists in the batch's GameText (non-empty, ASCII, no percent, no raw markup)
  S12 every stories_<B>.tsv row matches its XML (trigger, era, tech, thread and rank as the generator's comment says)
  S13 gold within round 8's per-era envelope (iGold + iRandomGold), happy / health at most +1, festival <= 8 turns

Run: python content\r11\review\stories_scan_r11.py   -> one table + last line "STORIES SCAN: n problems".
PROVISIONAL marks a technology whose era comes from the draft (the plan has no row for it yet): its era may still
change when TECH_PLAN_R11.final appears - re-run the three generators and this scan then.
"""
import collections
import csv
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
R11 = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(R11))
MOD = os.path.dirname(HZ)
STAGING = os.path.join(HZ, 'staging')
NS = '{x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml}'
TNS = '{x-schema:CIV4TechnologiesSchema.xml}'
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'STELLAR']
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
            'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE',
            'TECH_GALACTIC_LIFESTYLE']
BATCHES = {
    'EA': (['RW', 'RP', 'RH', 'RC', 'RF', 'RM', 'RG', 'RB', 'RU', 'RJ'], (0, 1)),
    'EB': (['RK', 'RO', 'RD', 'RA', 'RT', 'RE', 'RL', 'RY', 'RN', 'RZ'], (2, 3)),
    'EC': (['RX', 'RR', 'RV', 'RQ', 'LB', 'LF', 'LQ', 'LE', 'LM', 'LA'], (4, 5)),
}
HOOK = 'hzGrandeurStoryTurn'
FINAL = os.path.isfile(os.path.join(R11, 'TECH_PLAN_R11.final'))
GOLD_MAX = {1: 120, 2: 250, 3: 350, 4: 1000, 5: 1800, 6: 2500, 7: 5000, 8: 8000, 9: 12000, 10: 12000}
ALLOWED_EVENT_TAGS = {'Type', 'Description', 'bPickCity', 'iGold', 'iRandomGold', 'bGameSpeedScale', 'iHappy',
                      'iHealth', 'iHappyTurns', 'FreeSpecialistCounts', 'Button', 'iAIValue'}
FORBIDDEN = {'iTechPercent', 'iTechCostPercent', 'Tech', 'TechFlavors', 'iFood', 'iFoodPercent', 'Properties',
             'BuildingExtraHappies', 'BuildingExtraHealths', 'BuildingExtraYields', 'BuildingExtraCommerces',
             'iMaxPillage', 'iMinPillage', 'AdditionalEvents', 'ClearEvents', 'iCulture', 'iPopulationChange',
             'BuildingType', 'Building', 'iBuildingChange', 'BonusType', 'iBonusChange', 'ImprovementType',
             'iImprovementChange', 'RouteType', 'iRouteChange', 'FeatureType', 'iFeatureChange', 'iRevoltTurns',
             'iHurryAnger', 'iHealthPercent', 'iUnhappy', 'PythonCanDo', 'PythonCanDoCity', 'PythonCanDoUnit',
             'PrereqTech', 'iMaxNumReligions', 'iConvertOwnCities', 'iConvertOtherCities', 'iAttitudeModifier',
             'iTheirEnemyAttitudeModifier', 'iMinPillage', 'UnitType', 'iUnitChange', 'FreeUnit', 'iNumFreeUnits',
             'iUnitExperience', 'iUnitImmobileTurns', 'iRevolutionIndexChange', 'iEspionagePoints'}
TRIGGER_BAD = {'bRecurring', 'bGlobal', 'bTeam', 'bSinglePlayer', 'OrPreReqs', 'bPickPlayer', 'bPickOtherPlayer'}
SPECS = {'SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST', 'SPECIALIST_MERCHANT',
         'SPECIALIST_ENGINEER'}

problems = []
infos = []


def bad(story, rule, msg):
    problems.append('%s %s: %s' % (rule, story, msg))


def tsv(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def local(tag):
    return tag.split('}', 1)[1] if '}' in tag else tag


def parse(path):
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    return ET.parse(path, parser=parser).getroot()


# ---------------------------------------------------------------- technologies
def load_techs():
    """era index, source, x_new, x_old, disabled, global, leaf, round-11 batch per technology."""
    t = collections.defaultdict(dict)
    for r in tsv(os.path.join(R11, 'names_existing_r11.tsv')):
        if r.get('kind') == 'tech':
            e = (r.get('tech_era') or '').strip().upper().replace('GALACTIC', 'STELLAR')
            if e in ERAS:
                t[r['type']].update(era=ERAS.index(e), src='live')
    draft = {}
    for r in tsv(os.path.join(R11, 'TECH_DRAFT_R11.tsv')):
        ty = (r.get('type') or '').strip()
        if ty:
            draft[ty] = r
            t[ty].update(era=ERAS.index(r['era'].strip().upper()), src='DRAFT', batch=r['batch'].strip(),
                         priority=(r.get('priority') or '').strip())
    plan = os.path.join(R11, 'TECH_PLAN_R11.tsv')
    for r in tsv(plan):
        ty = (r.get('type') or '').strip()
        if not ty or not r.get('era'):
            continue
        d = t[ty]
        d['era'] = ERAS.index(r['era'].strip().upper().replace('GALACTIC', 'STELLAR'))
        d['leaf'] = (r.get('leaf') or '').strip() == '1'
        if (r.get('round') or '').strip() == '11':
            d['src'] = 'plan'
            d['plan_thread'] = (r.get('thread') or '').strip()
        elif d.get('src') != 'live':
            d['src'] = 'plan r%s' % (r.get('round') or '').strip()
    for r in tsv(os.path.join(R11, 'weave', 'grid_after.tsv')):
        d = t[r['type']]
        d['x_new'] = int(r['x_new']) if (r.get('x_new') or '').strip().isdigit() else None
        d['x_old'] = int(r['x_old']) if (r.get('x_old') or '').strip().isdigit() else None
    for f in (os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml'),
              os.path.join(MOD, 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml')):
        root = ET.parse(f).getroot()
        for ti in root.iter():
            if local(ti.tag) != 'TechInfo':
                continue
            kv = {local(c.tag): (c.text or '').strip() for c in ti}
            d = t[kv.get('Type', '')]
            d['live'] = True
            d['disabled'] = kv.get('bDisable') == '1'
            d['global'] = kv.get('bGlobal') == '1'
            if 'era' not in d and kv.get('Era'):
                e = kv['Era'].replace('C2C_ERA_', '').replace('GALACTIC', 'STELLAR')
                if e in ERAS:
                    d['era'] = ERAS.index(e)
                    d['src'] = 'live'
    return t, draft


def gateway_cols(techs):
    return [techs.get(g, {}).get('x_new') if g else None for g in GATEWAYS]


def era_by_column(x, gcols):
    if x is None:
        return None
    era = None
    for i in range(1, len(gcols)):
        if gcols[i] is not None and x >= gcols[i]:
            era = i
    return era


# ---------------------------------------------------------------- stories
def scan_batch(b, techs, draft, rows):
    threads, ranks = BATCHES[b]
    root = os.path.join(STAGING, b)
    trig = parse(os.path.join(root, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventTriggerInfos.xml' % b))
    evs = parse(os.path.join(root, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventInfos.xml' % b))
    txt = ET.parse(os.path.join(root, 'XML', 'GameText', 'Modules', 'Horizons',
                                'Horizons_%s_CIV4GameText.xml' % b)).getroot()
    texts = {}
    for t in txt:
        kv = {local(c.tag): (c.text or '') for c in t}
        if 'Tag' in kv:
            texts[kv['Tag']] = kv.get('English', '')
    pace = {}
    for r in tsv(os.path.join(root, 'stories_%s.tsv' % b)):
        if r['trigger'] in pace:
            bad(r['trigger'], 'S12', 'listed twice in stories_%s.tsv' % b)
        pace[r['trigger']] = r
    events = {}
    for e in evs.iter(NS + 'EventInfo'):
        events[e.find(NS + 'Type').text] = e
    used_events = collections.Counter()
    seen = set()
    container = trig.find(NS + 'EventTriggerInfos')
    comment = None
    for el in container:
        if el.tag is ET.Comment:
            comment = el.text or ''
            continue
        if local(el.tag) != 'EventTriggerInfo':
            continue
        kv = {}
        for c in el:
            if c.tag is not ET.Comment:
                kv[local(c.tag)] = c
        ty = kv['Type'].text
        seen.add(ty)
        row = {'batch': b, 'trigger': ty, 'problems': 0}
        rows.append(row)
        n0 = len(problems)
        m = re.match(r'^EVENTTRIGGER_HZ_%s_E(\d\d)_[A-Z0-9_]+$' % b, ty)
        nn = int(m.group(1)) if m else -1
        if not m:
            bad(ty, 'S7', 'Type shape')
        row['nn'] = nn
        # S6 pacer
        if kv.get('iWeight') is None or kv['iWeight'].text != '-1':
            bad(ty, 'S6', 'iWeight is not -1')
        if kv.get('PythonCanDo') is None or kv['PythonCanDo'].text != HOOK:
            bad(ty, 'S6', 'PythonCanDo is not %s' % HOOK)
        # S3 once per civ, S4 pick city
        for k in TRIGGER_BAD:
            if k in kv and (kv[k].text or '').strip() not in ('0', ''):
                bad(ty, 'S3', 'trigger carries %s' % k)
            elif k == 'OrPreReqs' and k in kv and len(list(kv[k])):
                bad(ty, 'S7', 'OR technologies')
        if kv.get('bPickCity') is None or kv['bPickCity'].text != '1':
            bad(ty, 'S4', 'trigger bPickCity is not 1')
        # S7 / S8 technology
        ands = [c.text for c in kv['AndPreReqs'] if c.tag is not ET.Comment] if 'AndPreReqs' in kv else []
        tech = ands[0] if len(ands) == 1 else None
        if len(ands) != 1:
            bad(ty, 'S7', '%d AND technologies (want 1)' % len(ands))
        row['tech'] = tech or '?'
        td = techs.get(tech, {}) if tech else {}
        era = td.get('era')
        row['src'] = td.get('src', '?')
        row['x_new'] = td.get('x_new')
        if era is None:
            bad(ty, 'S7', '%s has no known era' % tech)
        elif era != nn:
            bad(ty, 'S7', 'Type says E%02d but %s is %s (%s)' % (nn, tech, ERAS[era], td.get('src')))
        if td.get('disabled'):
            bad(ty, 'S8', '%s is disabled' % tech)
        if td.get('global'):
            bad(ty, 'S8', '%s is a religion-founding (bGlobal) technology' % tech)
        if td.get('leaf'):
            bad(ty, 'S8', '%s is a religion leaf of the plan' % tech)
        xo = td.get('x_old')
        if xo is not None and xo <= 24:
            bad(ty, 'S8', '%s at live column %d (cut-off 24)' % (tech, xo))
        if td.get('live') is None and tech not in draft and td.get('src') != 'plan':
            bad(ty, 'S8', '%s is neither live nor a round-11 technology' % tech)
        # S5 obsolete
        obs = [c.text for c in kv['ObsoleteTechs'] if c.tag is not ET.Comment] if 'ObsoleteTechs' in kv else []
        want = [GATEWAYS[nn + 2]] if 0 < nn and nn + 2 < len(GATEWAYS) else []
        if obs != want:
            bad(ty, 'S5', 'ObsoleteTechs %s (want %s)' % (obs, want))
        # S1 one choice
        evl = [c.text for c in kv['Events'] if c.tag is not ET.Comment] if 'Events' in kv else []
        if len(evl) != 1:
            bad(ty, 'S1', '%d event choices (want exactly 1)' % len(evl))
        used_events.update(evl)
        # S11 trigger texts
        keys = []
        if 'WorldNewsTexts' in kv:
            keys += [c.text for c in kv['WorldNewsTexts'] if c.tag is not ET.Comment]
        if 'TriggerTexts' in kv:
            keys += [c.find(NS + 'Text').text for c in kv['TriggerTexts'] if c.tag is not ET.Comment]
        if len(keys) != 2:
            bad(ty, 'S11', '%d trigger text keys (want news + popup)' % len(keys))
        # S2 / S13 the choice
        reward = []
        for en in evl:
            e = events.get(en)
            if e is None:
                bad(ty, 'S1', 'event %s not defined' % en)
                continue
            ekv = {local(c.tag): c for c in e if c.tag is not ET.Comment}
            tags = set(ekv)
            if tags & FORBIDDEN:
                bad(ty, 'S2', '%s carries forbidden %s' % (en, sorted(tags & FORBIDDEN)))
            if tags - ALLOWED_EVENT_TAGS - FORBIDDEN:
                bad(ty, 'S2', '%s carries tags outside the whitelist %s' % (en, sorted(tags - ALLOWED_EVENT_TAGS)))
            for c in e.iter():
                if c.tag is not ET.Comment and c.text and re.match(r'^\s*-\d+\s*$', c.text):
                    bad(ty, 'S2', '%s: negative %s (a cost)' % (en, local(c.tag)))
            if ekv.get('bPickCity') is None or ekv['bPickCity'].text != '1':
                bad(ty, 'S4', '%s: event bPickCity is not 1' % en)
            gold = int(ekv['iGold'].text) if 'iGold' in ekv else 0
            rgold = int(ekv['iRandomGold'].text) if 'iRandomGold' in ekv else 0
            if rgold and not gold:
                bad(ty, 'S13', 'iRandomGold without iGold (ignored by the engine)')
            if (gold or rgold) and 'bGameSpeedScale' not in ekv:
                bad(ty, 'S13', 'gold without bGameSpeedScale')
            if nn in GOLD_MAX and gold + rgold > GOLD_MAX[nn]:
                bad(ty, 'S13', 'gold %d above the era envelope %d' % (gold + rgold, GOLD_MAX[nn]))
            if gold:
                reward.append('gold %d-%d' % (gold, gold + rgold))
            for k, lab in (('iHappy', 'happy'), ('iHealth', 'health')):
                if k in ekv:
                    v = int(ekv[k].text)
                    reward.append('+%d %s' % (v, lab))
                    if v > 1:
                        bad(ty, 'S13', '%s %d above +1' % (k, v))
            if 'iHappyTurns' in ekv:
                v = int(ekv['iHappyTurns'].text)
                reward.append('%d festival' % v)
                if v > 8:
                    bad(ty, 'S13', 'iHappyTurns %d above 8' % v)
            if 'FreeSpecialistCounts' in ekv:
                for fs in ekv['FreeSpecialistCounts']:
                    if fs.tag is ET.Comment:
                        continue
                    fkv = {local(c.tag): (c.text or '').strip() for c in fs}
                    if fkv.get('SpecialistType') not in SPECS or fkv.get('iFreeSpecialistCount') != '1':
                        bad(ty, 'S13', 'free specialist must be ONE live specialist (%s)' % fkv)
                    reward.append(fkv.get('SpecialistType', '?').replace('SPECIALIST_', '').title())
            if not reward:
                bad(ty, 'S2', '%s has no effect' % en)
            keys.append(ekv['Description'].text if 'Description' in ekv else None)
        row['reward'] = ', '.join(reward)
        for k in keys:
            v = texts.get(k)
            if v is None:
                bad(ty, 'S11', 'text key %s missing' % k)
                continue
            if not v.strip():
                bad(ty, 'S11', 'text %s empty' % k)
            try:
                v.encode('ascii')
            except UnicodeEncodeError:
                bad(ty, 'S11', '%s not ASCII' % k)
            if re.search(r'[<>&]', v):
                bad(ty, 'S11', '%s holds a raw markup character' % k)
            if '%' in re.sub(r'%[sdD]\d+(?:_[a-z_]+)?', '', v):
                bad(ty, 'S11', '%s holds a bare percent sign' % k)
        # S12 / S10 pacing row
        cm = re.match(r'\s*([A-Z]{2}) .*rank (\d+)\s*\)\s*$', comment or '')
        c_thread, c_rank = (cm.group(1), int(cm.group(2))) if cm else (None, None)
        p = pace.get(ty)
        if p is None:
            bad(ty, 'S12', 'not in stories_%s.tsv' % b)
            row.update(thread=c_thread or '?', rank=c_rank if c_rank is not None else -1)
        else:
            row.update(thread=p['thread'], rank=int(p['rank']))
            if int(p['era']) != nn:
                bad(ty, 'S12', 'stories_%s.tsv era %s, Type E%02d' % (b, p['era'], nn))
            if p['tech'] != tech:
                bad(ty, 'S12', 'stories_%s.tsv tech %s, XML %s' % (b, p['tech'], tech))
            if c_thread is not None and (c_thread != p['thread'] or c_rank != int(p['rank'])):
                bad(ty, 'S12', 'stories_%s.tsv thread/rank %s/%s, generator comment %s/%s' % (
                    b, p['thread'], p['rank'], c_thread, c_rank))
        if row['thread'] not in threads:
            bad(ty, 'S10', 'thread %s is not one of %s' % (row['thread'], b))
        if row['rank'] not in ranks:
            bad(ty, 'S10', 'rank %s is not one of %s' % (row['rank'], list(ranks)))
        # S9 thread / technology (after TECH_PLAN_R11.final only plan rows exist; before it, plan rows and the
        # draft's `must` rows - an unplaced spare does not exist, DECISIONS_R11 9)
        if tech in draft:
            owner = draft[tech]['batch'].strip()
            if owner != row['thread']:
                bad(ty, 'S9', '%s belongs to thread %s, story is %s' % (tech, owner, row['thread']))
            if FINAL and techs[tech].get('src') != 'plan':
                bad(ty, 'S8', '%s was dropped by the final plan' % tech)
        else:
            own = [x for x, r in draft.items() if r['batch'].strip() == row['thread']
                   and techs[x].get('era') == nn and (techs[x].get('src') == 'plan' or
                                                      (not FINAL and r.get('priority') == 'must'))]
            if own:
                bad(ty, 'S9', 'live %s used although thread %s has %s in era %02d' % (
                    tech, row['thread'], ', '.join(sorted(own)), nn))
        row['problems'] = len(problems) - n0
        comment = None
    for t in pace:
        if t not in seen:
            bad(t, 'S12', 'row in stories_%s.tsv has no trigger' % b)
    for en, n in used_events.items():
        if n > 1:
            bad(en, 'S1', 'event used by %d triggers' % n)
    for en in events:
        if en not in used_events:
            bad(en, 'S1', 'event used by no trigger')


def main():
    techs, draft = load_techs()
    gcols = gateway_cols(techs)
    rows = []
    for b in BATCHES:
        scan_batch(b, techs, draft, rows)
    # S10 counts
    per_era = collections.defaultdict(list)
    per_thread = collections.Counter()
    per_batch_era = collections.Counter()
    for r in rows:
        per_era[r['nn']].append(r['rank'])
        per_thread[r['thread']] += 1
        per_batch_era[(r['batch'], r['nn'])] += 1
    for nn in range(1, 11):
        if sorted(per_era.get(nn, [])) != [0, 1, 2, 3, 4, 5]:
            bad('era %02d' % nn, 'S10', 'ranks %s (want 0-5 once each)' % sorted(per_era.get(nn, [])))
        for b in BATCHES:
            if per_batch_era[(b, nn)] != 2:
                bad('era %02d' % nn, 'S10', '%s has %d stories (want 2)' % (b, per_batch_era[(b, nn)]))
    for b, (threads, _) in BATCHES.items():
        for th in threads:
            if per_thread[th] != 2:
                bad('thread ' + th, 'S10', '%d stories (want 2)' % per_thread[th])
    techuse = collections.Counter(r['tech'] for r in rows)
    for t, n in techuse.items():
        if n > 1:
            infos.append('INFO  %s carries %d stories (%s)' % (t, n, ', '.join(
                r['trigger'] for r in rows if r['tech'] == t)))
    # table
    print('%-3s %-2s %-2s %-3s %-52s %-42s %-8s %4s %3s  %-24s %s' % (
        'era', 'rk', 'B', 'thr', 'trigger', 'technology', 'era src', 'col', 'col', 'reward', 'ok'))
    for r in sorted(rows, key=lambda r: (r['nn'], r['rank'])):
        xe = era_by_column(r.get('x_new'), gcols)
        print('E%02d %2d %-2s %-3s %-52s %-42s %-8s %4s %3s  %-24s %s' % (
            r['nn'], r['rank'], r['batch'], r['thread'], r['trigger'].replace('EVENTTRIGGER_HZ_', ''),
            r['tech'], 'PROVISNL' if r['src'] == 'DRAFT' else r['src'][:8],
            r.get('x_new') if r.get('x_new') is not None else '-', 'E%02d' % xe if xe else '-',
            r['reward'][:24], 'ok' if not r['problems'] else '%d PROBLEM(S)' % r['problems']))
    prov = [r for r in rows if r['src'] == 'DRAFT']
    marker = os.path.isfile(os.path.join(R11, 'TECH_PLAN_R11.final'))
    print('')
    print('plan final marker: %s; stories on draft-only (PROVISIONAL) technologies: %d' % (
        'YES' if marker else 'no', len(prov)))
    for r in prov:
        print('  PROVISIONAL %s %s (draft era %s)' % (r['trigger'], r['tech'], ERAS[r['nn']] if r['nn'] > 0 else '?'))
    for i in infos:
        print(i)
    for p in problems:
        print('PROBLEM ' + p)
    print('STORIES SCAN: %d problems' % len(problems))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
