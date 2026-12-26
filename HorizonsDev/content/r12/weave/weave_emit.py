# -*- coding: utf-8 -*-
"""weave_emit.py - step 5 of the round 7 tech weave: `techweave.py emit` and `techweave.py verify`.
ROUND 12 COPY (content\\r12\\weave): unchanged but for round 12's thread defaults (KT).

emit   writes into <r7>\\weave\\out\\ (nothing under Assets is touched; the live core file is only read):
         Horizons_TX_CIV4TechInfos.xml              the module file with the 141 new techs
         apply_core_patch_techs.py                  stand-alone installer of the changes to EXISTING techs
         core_patch_techs.json                      its data (old and new iGridX / OR / AND of every changed tech)
         Horizons_TX_placeholder_CIV4GameText.xml   name + neutral placeholder texts for every text key of a new
                                                    tech that no staged batch defines yet
         emit_summary.json                          what was written, which techs ran on default author data
       Author data: <mod>\\HorizonsDev\\staging\\<thread>\\techs_<thread>.tsv, header
         type  advisor  flavors  effects  quote_source
       (flavors `FLAVOR_X:n;FLAVOR_Y:m`; effects from the white list EFFECTS below).  A thread without a table,
       or a tech without a row, runs on the thread's neutral defaults (THREAD_DEFAULTS).  A value outside the
       white list is REJECTED (printed, not written, exit code 1); what only ROUND7_GUIDE.md forbids (two effects
       on one tech, a value outside the guide's range ...) is written and printed as a WARNING.
       emit is deterministic (same inputs = byte-identical files; an unchanged file is not rewritten).
       Options:  --cost-factor=F   multiply the iCost of the NEW techs by F for this run (default COST_FACTOR)
                 --staging=DIR     read the authors' tables and staged texts from DIR instead of HorizonsDev\\staging
                 --out=DIR         write to DIR instead of weave\\out   (both for tests; give verify the same options)
       Exit code 1 when the plan has violations, the core file is not the snapshot the plan was made on, or an
       author value was rejected (the files are then complete and loadable all the same).

verify applies the emitted patch to a COPY of the core tech file in a scratch tree (weave\\_verify\\run_<pid>\\root,
       the patch script is run with --root), reads the patched core file and the module file with an independent
       parser (xml.etree) and runs every rule of `check` plus the static test T0 of ENGINE_FACTS_R7_TECH on THAT
       graph; proves that apply refuses without the module file, is idempotent, that only <iGridX> / <PrereqTech> /
       <AndPreReqs> lines of enabled entries differ, that stale and damaged files are told apart, and that revert
       gives back the original bytes (with and without the backup); compares every emitted entry with the plan and
       the authors' tables as they are NOW.  Exit code 1 on any failed check; when the only failures are of the
       kind "an input changed after emit" the last line says STALE (run emit, then verify again).
       The log of the last run is weave\\verify_last.txt.  --keep keeps the scratch tree.
"""
from __future__ import print_function
import collections
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

import techweave as tw
import weave_conf as conf

OUT = conf.OUT
DEFAULT_OUT = conf.OUT
MODULE_XML = conf.MODULE_XML
PATCH_SCRIPT = 'apply_core_patch_techs.py'
PATCH_DATA = 'core_patch_techs.json'
PLACEHOLDER = conf.PLACEHOLDER
SUMMARY = 'emit_summary.json'
VERIFY_LOG = conf.VERIFY_LOG

LIVE_DIR = os.path.join(tw.MOD, 'Assets', 'XML', 'Technologies')
LIVE_CORE = os.path.join(LIVE_DIR, 'CIV4TechInfos.xml')
BAK = '.pre-horizons.bak'
STAGING = os.path.join(tw.MOD, 'HorizonsDev', 'staging')

# ----------------------------------------------------------------------------------------------
# THE COST LEVER.  Multiplies the iCost of the NEW techs only (existing techs are never re-costed).
# 1.0 = the plan's cost: the cost of the tech's column, or for an inserted column the rounded geometric
# mean of its two neighbours.  Set it below 1 (for example 0.8) to make the woven techs cheaper, run
# `techweave.py emit` and `techweave.py verify`; the factor used is recorded in the module file's
# header comment and in out\emit_summary.json.  `emit --cost-factor=0.8` does the same for one run.
# cost_col of the plan (the building cost table) is not affected.
# ----------------------------------------------------------------------------------------------
COST_FACTOR = 1.0

ADVISORS = ('ADVISOR_ECONOMY', 'ADVISOR_MILITARY', 'ADVISOR_SCIENCE', 'ADVISOR_CULTURE', 'ADVISOR_GROWTH', 'ADVISOR_RELIGION')
FLAVORS = ('FLAVOR_MILITARY', 'FLAVOR_SCIENCE', 'FLAVOR_GROWTH', 'FLAVOR_PRODUCTION', 'FLAVOR_CULTURE', 'FLAVOR_GOLD',
           'FLAVOR_RELIGION', 'FLAVOR_ESPIONAGE')
# effect tag -> how its value is checked ('one' = exactly 1, 'pos' = an integer >= 1, 'sea' = DOMAIN_SEA=1)
EFFECTS = collections.OrderedDict([
    ('iFeatureProductionModifier', 'pos'), ('iWorkerSpeedModifier', 'pos'), ('iTradeRoutes', 'one'), ('iHealth', 'one'),
    ('iHappiness', 'one'), ('iPower', 'pos'), ('bGoodyTech', 'one'), ('iGlobalTradeModifier', 'pos'),
    ('iGlobalForeignTradeModifier', 'pos'), ('iTradeMissionModifier', 'pos'), ('DomainExtraMoves', 'sea'),
])
# the values ROUND7_GUIDE.md ("Your technologies") asks of an author; outside them emit WARNS and writes the value
GUIDE_RANGE = {'iWorkerSpeedModifier': (5, 10), 'iFeatureProductionModifier': (10, 25), 'iGlobalTradeModifier': (5, 5),
               'iGlobalForeignTradeModifier': (5, 10), 'iTradeMissionModifier': (10, 25), 'iPower': (1, 24)}
# neutral defaults per thread: (advisor, two flavours)
THREAD_DEFAULTS = {
    'TL': ('ADVISOR_ECONOMY', (('FLAVOR_PRODUCTION', 3), ('FLAVOR_GOLD', 3))),      # the Loom
    'TH': ('ADVISOR_GROWTH', (('FLAVOR_GROWTH', 4), ('FLAVOR_GOLD', 2))),           # the Hearth
    'TN': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 5), ('FLAVOR_GOLD', 2))),         # the Tally
    'TC': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 3), ('FLAVOR_GOLD', 3))),         # the Chart
    'TK': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 4), ('FLAVOR_PRODUCTION', 2))),   # the Hour
    'TQ': ('ADVISOR_ECONOMY', (('FLAVOR_GOLD', 4), ('FLAVOR_PRODUCTION', 2))),      # the Keel
    'TM': ('ADVISOR_GROWTH', (('FLAVOR_GROWTH', 5), ('FLAVOR_SCIENCE', 3))),        # the Remedy
    'TS': ('ADVISOR_CULTURE', (('FLAVOR_CULTURE', 6), ('FLAVOR_GOLD', 2))),         # the Song
    'TJ': ('ADVISOR_CULTURE', (('FLAVOR_CULTURE', 3), ('FLAVOR_GOLD', 3))),         # the Scales
    'TP': ('ADVISOR_ECONOMY', (('FLAVOR_GOLD', 6), ('FLAVOR_GROWTH', 2))),          # the Purse
    'TA': ('ADVISOR_ECONOMY', (('FLAVOR_PRODUCTION', 5), ('FLAVOR_GROWTH', 2))),    # the Arch
    'TF': ('ADVISOR_GROWTH', (('FLAVOR_GROWTH', 6), ('FLAVOR_PRODUCTION', 2))),     # the Furrow
    'TG': ('ADVISOR_ECONOMY', (('FLAVOR_PRODUCTION', 6), ('FLAVOR_SCIENCE', 2))),   # the Forge
    'TW': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 4), ('FLAVOR_CULTURE', 3))),      # the Word
    'TU': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 6), ('FLAVOR_CULTURE', 2))),      # the Lamp
    'TB': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 5), ('FLAVOR_GROWTH', 2))),       # the Naturalist
    'TE': ('ADVISOR_ECONOMY', (('FLAVOR_PRODUCTION', 5), ('FLAVOR_SCIENCE', 3))),   # the Engine
    'TO': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 4), ('FLAVOR_PRODUCTION', 4))),   # the Orbit
    'TD': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 5), ('FLAVOR_PRODUCTION', 3))),   # the Deep
}
THREAD_DEFAULTS.update(conf.R8_THREAD_DEFAULTS)                       # round 8's threads (weave_conf.py)
THREAD_DEFAULTS.update(conf.R11_THREAD_DEFAULTS)                      # round 11's threads (weave_conf.py)
THREAD_DEFAULTS.update(conf.R12_THREAD_DEFAULTS)                      # round 12's thread KT (weave_conf.py)
FALLBACK_DEFAULT = ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 4), ('FLAVOR_PRODUCTION', 2)))
# iAsset: the live convention by era (ENGINE_FACTS_R7_TECH (c)); where an era has two values the one the live
# techs of the tech's cost column use most is taken
ERA_ASSET = {'PREHISTORIC': (2, 4, 8), 'ANCIENT': (8, 16), 'CLASSICAL': (16, 24), 'MEDIEVAL': (24,),
             'RENAISSANCE': (32,), 'INDUSTRIAL': (40,)}
LATE_ASSET = (48,)
SOUND = 'AS2D_TECH_GENERIC'
MODULE_ROOT = '<Civ4TechInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TechnologiesSchema.xml">'
TEXT_ROOT = ('<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
             'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">')
TEXT_SUFFIXES = ('', '_PEDIA', '_QUOTE', '_STRATEGY')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def xesc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


# ----------------------------------------------------------------------------------------------
# independent reader of tech XML (xml.etree; comments are dropped by the parser)
# ----------------------------------------------------------------------------------------------
def _local(tag):
    return tag.rsplit('}', 1)[-1] if isinstance(tag, str) else ''


def parse_tech_file(path):
    """(root tag, namespace, [info dict in file order]).  An info dict: tag -> text for plain tags,
    OrPreReqs / AndPreReqs -> list of types, Flavors -> list of (type, value), DomainExtraMoves -> list of
    (domain, moves), '_tags' -> the tags of the entry in order."""
    root = ET.parse(path).getroot()
    ns = root.tag[1:].split('}')[0] if root.tag.startswith('{') else ''
    infos = []
    for holder in root:
        if _local(holder.tag) != 'TechInfos':
            continue
        for el in holder:
            if _local(el.tag) != 'TechInfo':
                continue
            d = {'_tags': []}
            for ch in el:
                tag = _local(ch.tag)
                d['_tags'].append(tag)
                if tag in ('OrPreReqs', 'AndPreReqs'):
                    d[tag] = [(c.text or '').strip() for c in ch if _local(c.tag) == 'PrereqTech']
                    d[tag + '_other'] = [_local(c.tag) for c in ch if _local(c.tag) != 'PrereqTech']
                elif tag == 'Flavors':
                    fl = []
                    for f in ch:
                        kv = dict((_local(c.tag), (c.text or '').strip()) for c in f)
                        fl.append((kv.get('FlavorType'), kv.get('iFlavor')))
                    d[tag] = fl
                elif tag == 'DomainExtraMoves':
                    dm = []
                    for f in ch:
                        kv = dict((_local(c.tag), (c.text or '').strip()) for c in f)
                        dm.append((kv.get('DomainType'), kv.get('iExtraMoves')))
                    d[tag] = dm
                elif len(ch):
                    d[tag] = '<complex>'
                else:
                    d[tag] = (ch.text or '').strip()
            infos.append(d)
    return _local(root.tag), ns, infos


def info_int(d, tag, default=0):
    v = d.get(tag)
    if v is None or v == '':
        return default
    return int(v)


def graph_from_infos(core, module, before, plan):
    """The graph as the two XML files encode it (type -> techweave.Tech); (graph, problems)."""
    problems = []
    names = dict((t, b.name) for t, b in before.items())
    for n in plan:
        names[n.type] = n.name
    new_types = set(n.type for n in plan)
    g = collections.OrderedDict()
    for src, infos in (('core', core), ('module', module)):
        for d in infos:
            t = d.get('Type')
            if not t:
                problems.append('%s file: an entry without Type' % src)
                continue
            if t in g:
                problems.append('%s occurs twice (second time in the %s file)' % (t, src))
                continue
            era = d.get('Era', '')
            era = era[len('C2C_ERA_'):] if era.startswith('C2C_ERA_') else era
            cost = info_int(d, 'iCost', None) if 'iCost' in d else None
            g[t] = tw.Tech(t, names.get(t, t), era, info_int(d, 'iGridX'), info_int(d, 'iGridY'), cost,
                           d.get('bDisable', '0') == '1', d.get('OrPreReqs', []), d.get('AndPreReqs', []),
                           new=(t in new_types), x_old=before[t].x if t in before else None)
            if src == 'module' and t not in new_types:
                problems.append('module file holds %s, which is not a planned tech' % t)
            if src == 'core' and t in new_types:
                problems.append('core file holds the planned tech %s' % t)
    return g, problems


# ----------------------------------------------------------------------------------------------
# the original core file
# ----------------------------------------------------------------------------------------------
def original_core_path():
    """The pristine core tech file: the pre-horizons backup when the live file is already patched."""
    bak = LIVE_CORE + BAK
    return bak if os.path.exists(bak) else LIVE_CORE


def compare_snapshot(core_infos, before):
    """Differences between the core XML and tech_graph.tsv (the snapshot the plan was made on)."""
    out = []
    seen = set()
    for d in core_infos:
        t = d.get('Type')
        seen.add(t)
        b = before.get(t)
        if b is None:
            out.append('%s is in the core file but not in tech_graph.tsv' % t)
            continue
        era = d.get('Era', '')
        era = era[len('C2C_ERA_'):] if era.startswith('C2C_ERA_') else era
        cur = (info_int(d, 'iGridX'), info_int(d, 'iGridY'), info_int(d, 'iCost', None) if 'iCost' in d else None, era,
               d.get('bDisable', '0') == '1', d.get('OrPreReqs', []), d.get('AndPreReqs', []))
        snap = (b.x, b.y, b.cost, b.era, b.disabled, b.ors, b.ands)
        if cur != snap:
            out.append('%s: core file %s, tech_graph.tsv %s' % (t, cur, snap))
    for t in before:
        if t not in seen:
            out.append('%s is in tech_graph.tsv but not in the core file' % t)
    return out


# ----------------------------------------------------------------------------------------------
# author data
# ----------------------------------------------------------------------------------------------
def parse_flavors(s):
    """'FLAVOR_X:n;FLAVOR_Y:m' -> ([(type, n)], problems)."""
    out, problems, seen = [], [], set()
    for part in [p.strip() for p in (s or '').split(';') if p.strip()]:
        if ':' not in part:
            problems.append('flavor %r has no value' % part)
            continue
        k, v = [x.strip() for x in part.split(':', 1)]
        if k not in FLAVORS:
            problems.append('unknown flavor %r' % k)
            continue
        if k in seen:
            problems.append('flavor %s given twice' % k)
            continue
        if not re.match(r'^\d+$', v) or not 1 <= int(v) <= 10:
            problems.append('flavor %s: value %r is not an integer 1..10' % (k, v))
            continue
        seen.add(k)
        out.append((k, int(v)))
    return out, problems


def parse_effects(s):
    """'tag:value' (or several, `;`-separated) -> ([(tag, value)], problems); only the tags of EFFECTS, each once.
    An empty cell, `-` or `none` means no effect."""
    out, problems, seen = [], [], set()
    if (s or '').strip().lower() in ('', '-', 'none', 'empty'):
        return out, problems
    for part in [p.strip() for p in (s or '').split(';') if p.strip()]:
        if ':' not in part:
            problems.append('effect %r has no value' % part)
            continue
        k, v = [x.strip() for x in part.split(':', 1)]
        kind = EFFECTS.get(k)
        if kind is None:
            problems.append('effect tag %r is not on the white list (%s)' % (k, ', '.join(EFFECTS)))
            continue
        if k in seen:
            problems.append('effect %s given twice' % k)
            continue
        if kind == 'one' and v != '1':
            problems.append('effect %s: only the value 1 is allowed, not %r' % (k, v))
            continue
        if kind == 'pos' and (not re.match(r'^\d+$', v) or int(v) < 1):
            problems.append('effect %s: value %r is not an integer >= 1' % (k, v))
            continue
        if kind == 'sea' and v.replace(' ', '') != 'DOMAIN_SEA=1':
            problems.append('effect DomainExtraMoves: only DOMAIN_SEA=1 is allowed, not %r' % v)
            continue
        seen.add(k)
        out.append((k, 'DOMAIN_SEA=1' if kind == 'sea' else int(v)))
    return out, problems


def read_author_tables(plan):
    """type -> {'advisor', 'flavors', 'effects', 'source', 'quote_source'};
    returns (data, rejected lines, table paths, warnings).  REJECTED = not written (the white list, unknown
    names); WARNING = written, but outside what ROUND7_GUIDE.md asks of an author (for the review)."""
    by_thread = collections.OrderedDict()
    for n in plan:
        by_thread.setdefault(n.thread, []).append(n)
    data, rejected, tables, warnings = {}, [], {}, []
    for thread, techs in by_thread.items():
        adv, fl = THREAD_DEFAULTS.get(thread, FALLBACK_DEFAULT)
        for n in techs:
            data[n.type] = {'advisor': adv, 'flavors': list(fl), 'effects': [], 'source': 'default', 'quote_source': ''}
        path = os.path.join(STAGING, thread, 'techs_%s.tsv' % thread)
        if not os.path.isfile(path):
            continue
        tables[thread] = path
        with open(path, encoding='utf-8-sig', errors='replace', newline='') as f:
            lines = [l for l in f.read().splitlines() if l.strip() and not l.lstrip().startswith('#')]
        if not lines:
            rejected.append('%s: empty table' % path)
            continue
        head = [h.strip().lower() for h in lines[0].split('\t')]
        for col in ('type', 'advisor', 'flavors', 'effects'):
            if col not in head:
                rejected.append('%s: column %r missing in the header (%s)' % (os.path.basename(path), col, ' '.join(head)))
        if 'type' not in head:
            continue
        own = dict((n.type, n) for n in techs)
        seen = set()
        for ln, line in enumerate(lines[1:], 2):
            parts = [p.strip() for p in line.split('\t')]
            row = dict((h, parts[i] if i < len(parts) else '') for i, h in enumerate(head))
            t = row.get('type', '')
            where = '%s line %d (%s)' % (os.path.basename(path), ln, t)
            if t not in own:
                rejected.append('%s: not a technology of thread %s in %s' % (where, thread, conf.PLAN_NAME))
                continue
            if t in seen:
                rejected.append('%s: listed twice, the second row is ignored' % where)
                continue
            seen.add(t)
            rec = data[t]
            rec['source'] = 'table'
            rec['quote_source'] = row.get('quote_source', '')
            a = row.get('advisor', '')
            if a in ADVISORS:
                rec['advisor'] = a
            else:
                rejected.append('%s: advisor %r is not one of %s - thread default %s used' % (where, a, ', '.join(ADVISORS), adv))
                rec['source'] = 'table, partly default'
            fls, probs = parse_flavors(row.get('flavors', ''))
            for p in probs:
                rejected.append('%s: %s' % (where, p))
            if fls:
                rec['flavors'] = fls
            else:
                rejected.append('%s: no valid flavor - thread default used' % where)
                rec['source'] = 'table, partly default'
            efs, probs = parse_effects(row.get('effects', ''))
            for p in probs:
                rejected.append('%s: %s - not written' % (where, p))
            rec['effects'] = efs
            # what the guide asks beyond the white list: warnings only
            if not 2 <= len(rec['flavors']) <= 4:
                warnings.append('%s: %d flavours (the guide asks for two to four)' % (where, len(rec['flavors'])))
            if dict(rec['flavors']).get('FLAVOR_MILITARY', 0) > 3:
                warnings.append('%s: FLAVOR_MILITARY above 3 (an AI planning a war will not trade the tech away)' % where)
            if len(efs) > 1:
                warnings.append('%s: %d effects (the guide allows ONE per technology)' % (where, len(efs)))
            for k, val in efs:
                lo_hi = GUIDE_RANGE.get(k)
                if lo_hi and not lo_hi[0] <= val <= lo_hi[1]:
                    warnings.append('%s: %s %d is outside the range of the guide, %d..%d' % (where, k, val, lo_hi[0], lo_hi[1]))
                if k == 'bGoodyTech' and own[t].gera not in ('PREHISTORIC', 'ANCIENT', 'CLASSICAL'):
                    warnings.append('%s: bGoodyTech on a %s technology (the guide: Prehistoric, Ancient, Classical only)'
                                    % (where, own[t].era))
        n_eff = sum(1 for n in techs if data[n.type]['effects'])
        if 3 * n_eff > len(techs):
            warnings.append('%s: %d of %d technologies carry an effect (the guide: at most a third)'
                            % (os.path.basename(path), n_eff, len(techs)))
        missing = [n.type for n in techs if n.type not in seen]
        if missing:
            warnings.append('%s: no row for %s - thread defaults used' % (os.path.basename(path), ', '.join(missing)))
    # religion leaves (round 8): the advisor of the 29 live founding techs, whatever the table says
    for n in plan:
        if getattr(n, 'leaf', False) and data[n.type]['advisor'] != conf.LEAF_ADVISOR:
            warnings.append('%s: a religion leaf - advisor %s replaced by %s' % (n.type, data[n.type]['advisor'],
                                                                                 conf.LEAF_ADVISOR))
            data[n.type]['advisor'] = conf.LEAF_ADVISOR
    return data, rejected, tables, warnings


# ----------------------------------------------------------------------------------------------
# writers
# ----------------------------------------------------------------------------------------------
scaled_cost = tw.scaled_cost        # plan cost x COST_FACTOR, rounded half up, never below 1


def asset_table(core_infos, before):
    """old column -> Counter of the iAsset values of the enabled live techs in it."""
    col = collections.defaultdict(collections.Counter)
    for d in core_infos:
        t = d.get('Type')
        if t in before and not before[t].disabled and before[t].x > 0 and d.get('iAsset'):
            col[before[t].x][int(d['iAsset'])] += 1
    return col


def asset_for(n, assets):
    allowed = ERA_ASSET.get(n.gera, LATE_ASSET)
    if len(allowed) == 1:
        return allowed[0]
    c = assets.get(n.cost_col, {})
    best = sorted(allowed, key=lambda v: (c.get(v, 0), v))[-1]
    if not c.get(best):
        return allowed[0] if n.gera != 'PREHISTORIC' else allowed[-1]
    return best


def button_for(t):
    return 'Art/Interface/Buttons/Horizons/hz_tech_%s.dds' % t[len('TECH_HZ_'):].lower()


def module_xml(plan, author, assets, factor):
    L = ["<?xml version='1.0' encoding='UTF-8'?>"]
    L.append(conf.MODULE_HEADER % (len(plan), ('%g' % factor)))
    L.append(MODULE_ROOT)
    L.append('\t<TechInfos>')
    for n in sorted(plan, key=lambda n: (n.x, n.y)):
        a = author[n.type]
        eff = dict(a['effects'])
        key = 'TXT_KEY_' + n.type
        L.append('\t\t<TechInfo>')
        L.append('\t\t\t<Type>%s</Type>' % n.type)
        L.append('\t\t\t<Description>%s</Description>' % key)
        L.append('\t\t\t<Civilopedia>%s_PEDIA</Civilopedia>' % key)
        L.append('\t\t\t<Strategy>%s_STRATEGY</Strategy>' % key)
        L.append('\t\t\t<Advisor>%s</Advisor>' % a['advisor'])
        L.append('\t\t\t<iCost>%d</iCost>' % scaled_cost(n.cost, factor))
        L.append('\t\t\t<Era>C2C_ERA_%s</Era>' % n.gera)
        leaf = getattr(n, 'leaf', False)
        if leaf:        # religion leaf: as the 29 live founding techs (schema order: FirstFreeProphet after Era)
            L.append('\t\t\t<FirstFreeProphet>%s</FirstFreeProphet>' % conf.LEAF_PROPHET)
        for tag in ('iFeatureProductionModifier', 'iWorkerSpeedModifier', 'iTradeRoutes', 'iHealth', 'iHappiness'):
            if tag in eff:
                L.append('\t\t\t<%s>%d</%s>' % (tag, eff[tag], tag))
        L.append('\t\t\t<iAsset>%d</iAsset>' % asset_for(n, assets))
        if 'iPower' in eff:
            L.append('\t\t\t<iPower>%d</iPower>' % eff['iPower'])
        if leaf:        # bGlobal 1 and no bTrade, like every live founding tech
            L.append('\t\t\t<bGlobal>1</bGlobal>')
        else:
            L.append('\t\t\t<bTrade>1</bTrade>')
        if 'bGoodyTech' in eff:
            L.append('\t\t\t<bGoodyTech>1</bGoodyTech>')
        L.append('\t\t\t<iGridX>%d</iGridX>' % n.x)
        L.append('\t\t\t<iGridY>%d</iGridY>' % n.y)
        for tag in ('iGlobalTradeModifier', 'iGlobalForeignTradeModifier', 'iTradeMissionModifier'):
            if tag in eff:
                L.append('\t\t\t<%s>%d</%s>' % (tag, eff[tag], tag))
        if 'DomainExtraMoves' in eff:
            L.append('\t\t\t<DomainExtraMoves>')
            L.append('\t\t\t\t<DomainExtraMove>')
            L.append('\t\t\t\t\t<DomainType>DOMAIN_SEA</DomainType>')
            L.append('\t\t\t\t\t<iExtraMoves>1</iExtraMoves>')
            L.append('\t\t\t\t</DomainExtraMove>')
            L.append('\t\t\t</DomainExtraMoves>')
        L.append('\t\t\t<Flavors>')
        for k, v in a['flavors']:
            L.append('\t\t\t\t<Flavor>')
            L.append('\t\t\t\t\t<FlavorType>%s</FlavorType>' % k)
            L.append('\t\t\t\t\t<iFlavor>%d</iFlavor>' % v)
            L.append('\t\t\t\t</Flavor>')
        L.append('\t\t\t</Flavors>')
        L.append('\t\t\t<OrPreReqs>')
        for p in n.ors:
            L.append('\t\t\t\t<PrereqTech>%s</PrereqTech>' % p)
        L.append('\t\t\t</OrPreReqs>')
        if n.ands:
            L.append('\t\t\t<AndPreReqs>')
            for p in n.ands:
                L.append('\t\t\t\t<PrereqTech>%s</PrereqTech>' % p)
            L.append('\t\t\t</AndPreReqs>')
        L.append('\t\t\t<Quote>%s_QUOTE</Quote>' % key)
        L.append('\t\t\t<Sound>%s</Sound>' % SOUND)
        L.append('\t\t\t<SoundMP>%s</SoundMP>' % SOUND)
        L.append('\t\t\t<Button>%s</Button>' % button_for(n.type))
        L.append('\t\t</TechInfo>')
    L.append('\t</TechInfos>')
    L.append('</Civ4TechInfos>')
    return '\n'.join(L) + '\n'


def patch_data(before, after, source_raw, plan_raw):
    techs = collections.OrderedDict()
    problems = []
    for t, b in before.items():
        a = after[t]
        if b.disabled:
            if (a.x, a.ors, a.ands) != (b.x, b.ors, b.ands):
                problems.append('%s is disabled but the plan changes it' % t)
            continue
        d = collections.OrderedDict()
        if a.x != b.x:
            d['x'] = [b.x, a.x]
        for key, old, new in (('or', b.ors, a.ors), ('and', b.ands, a.ands)):
            if old != new:
                if len(new) < len(old):
                    problems.append('%s: the %s list gets shorter (%s -> %s)' % (t, key, old, new))
                d[key] = [list(old), list(new)]
        if d:
            techs[t] = d
    data = collections.OrderedDict([
        ('about', conf.PATCH_ABOUT),
        ('target', 'Assets/XML/Technologies/CIV4TechInfos.xml'),
        ('backup_suffix', BAK),
        ('source_sha256', sha(source_raw)),
        ('source_bytes', len(source_raw)),
        ('plan_sha256', sha(plan_raw)),
        ('n_moved', sum(1 for d in techs.values() if 'x' in d)),
        ('n_lists', sum(1 for d in techs.values() for k in ('or', 'and') if k in d)),
        ('techs', techs),
    ])
    return data, problems


def write_if_changed(path, raw):
    """Writes `raw` to `path` through a temporary file; leaves an identical file alone.  True if written."""
    if os.path.isfile(path) and open(path, 'rb').read() == raw:
        return False
    tmp = path + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(raw)
    os.replace(tmp, path)
    return True


def patch_json(data):
    """The patch data as JSON with one line per tech (easy to read and to diff)."""
    L = ['{']
    for k, v in data.items():
        if k != 'techs':
            L.append(' %s: %s,' % (json.dumps(k), json.dumps(v)))
    L.append(' "techs": {')
    items = list(data['techs'].items())
    for i, (t, d) in enumerate(items):
        L.append('  %s: %s%s' % (json.dumps(t), json.dumps(d), ',' if i + 1 < len(items) else ''))
    L.append(' }')
    L.append('}')
    js = '\n'.join(L) + '\n'
    assert json.loads(js) == json.loads(json.dumps(data))
    return js


def staged_text_keys():
    """Text keys of new techs that some staged round-7 batch already defines: key -> file."""
    found = {}
    if not os.path.isdir(STAGING):
        return found
    for name in sorted(os.listdir(STAGING)):
        if not conf.is_text_batch(name):
            continue
        base = os.path.join(STAGING, name, 'XML', 'GameText')
        for dp, dn, fn in os.walk(base):
            for f in sorted(fn):
                if not f.lower().endswith('.xml') or f.lower().endswith('_placeholder_civ4gametext.xml'):
                    continue
                path = os.path.join(dp, f)
                try:
                    txt = open(path, encoding='utf-8', errors='replace').read()
                except Exception:
                    continue
                txt = re.sub(r'<!--.*?-->', '', txt, flags=re.S)
                for k in re.findall(r'<Tag>\s*(TXT_KEY_TECH_HZ_\w+)\s*</Tag>', txt):
                    found.setdefault(k, os.path.relpath(path, STAGING))
    return found


def placeholder_xml(plan, staged):
    L = ["<?xml version='1.0' encoding='UTF-8'?>", TEXT_ROOT]
    keys = []
    for n in sorted(plan, key=lambda n: (n.x, n.y)):
        base = 'TXT_KEY_' + n.type
        texts = {
            '': n.name,
            '_PEDIA': 'Placeholder: the Civilopedia entry of %s is still being written.' % n.name,
            '_QUOTE': 'Placeholder quotation for %s.' % n.name,
            '_STRATEGY': 'Placeholder: the strategy note of %s is still being written.' % n.name,
        }
        for suf in TEXT_SUFFIXES:
            k = base + suf
            if k in staged:
                continue
            keys.append(k)
            L.append('\t<TEXT>')
            L.append('\t\t<Tag>%s</Tag>' % k)
            L.append('\t\t<English>%s</English>' % xesc(texts[suf]))
            L.append('\t</TEXT>')
    L.append('</Civ4GameText>')
    return '\n'.join(L) + '\n', keys


# ----------------------------------------------------------------------------------------------
# emit
# ----------------------------------------------------------------------------------------------
def cmd_emit(args):
    factor = COST_FACTOR
    for a in args:
        if a.startswith('--cost-factor='):
            factor = float(a.split('=', 1)[1])
    if not factor > 0:
        print('EMIT STOPPED: the cost factor must be positive')
        return 1
    before, plan, cols, notes = tw.load_all()
    after, errors = tw.expected_after(before, plan, cols)
    rep = tw.Report()
    for e in errors:
        rep.bad('apply', e)
    tw.check_all(before, after, plan, cols, rep, quiet_geometry=True)
    if rep.violations:
        print('EMIT STOPPED: the plan has %d violations (python techweave.py check)' % len(rep.violations))
        for v in rep.violations[:10]:
            print('    ' + v)
        return 1
    src_path = original_core_path()
    source_raw = open(src_path, 'rb').read()
    rtag, ns, core = parse_tech_file(src_path)
    diff = compare_snapshot(core, before)
    if diff:
        print('EMIT STOPPED: %s differs from tech_graph.tsv, the snapshot the plan was made on (%d differences)'
              % (src_path, len(diff)))
        for dline in diff[:10]:
            print('    ' + dline)
        return 1
    stamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    author, rejected, tables, warnings = read_author_tables(plan)
    assets = asset_table(core, before)
    plan_raw = open(tw.PLAN, 'rb').read()
    # 1. the module file
    mx = module_xml(plan, author, assets, factor)
    # 2. the core patch: data + the stand-alone script
    data, pproblems = patch_data(before, after, source_raw, plan_raw)
    if pproblems:
        print('EMIT STOPPED: the core patch cannot be expressed (%d problems)' % len(pproblems))
        for p in pproblems[:10]:
            print('    ' + p)
        return 1
    js = patch_json(data)
    script_raw = open(os.path.join(tw.HERE, PATCH_SCRIPT), 'rb').read()
    # 3. placeholder texts
    staged = staged_text_keys()
    px, keys = placeholder_xml(plan, staged)
    # nothing is written before everything is known to be writable; a file whose content did not change is left alone
    contents = collections.OrderedDict([(MODULE_XML, mx.encode('ascii')), (PATCH_DATA, js.encode('ascii')),
                                        (PATCH_SCRIPT, script_raw), (PLACEHOLDER, px.encode('ascii'))])
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    files = collections.OrderedDict()
    changed = []
    for name, raw in contents.items():
        files[name] = sha(raw)
        if write_if_changed(os.path.join(OUT, name), raw):
            changed.append(name)
    # 4. summary
    defaults = collections.OrderedDict()
    for n in plan:
        if author[n.type]['source'] != 'table':
            defaults.setdefault(n.thread, []).append(n.type + ('' if author[n.type]['source'] == 'default' else ' (partly)'))
    summary = collections.OrderedDict([
        ('generated', stamp), ('cost_factor', factor), ('n_techs', len(plan)),
        ('plan_sha256', sha(plan_raw)), ('core_source', os.path.relpath(src_path, tw.MOD)),
        ('core_source_sha256', sha(source_raw)),
        ('n_existing_moved', data['n_moved']), ('n_existing_lists_changed', data['n_lists']),
        ('staging', STAGING),
        ('author_tables', collections.OrderedDict((k, os.path.relpath(v, STAGING)) for k, v in tables.items())),
        ('techs_on_default_author_data', defaults),
        ('n_on_defaults', sum(len(v) for v in defaults.values())),
        ('rejected', rejected),
        ('warnings', warnings),
        ('effects_written', collections.OrderedDict((n.type, ['%s:%s' % kv for kv in author[n.type]['effects']])
                                                    for n in plan if author[n.type]['effects'])),
        ('placeholder_keys', len(keys)), ('staged_tech_text_keys', len(staged)),
        ('files', files),
    ])
    write_if_changed(os.path.join(OUT, SUMMARY), (json.dumps(summary, indent=1) + '\n').encode('ascii'))
    print('emit: %d new techs -> %s (COST_FACTOR %g)' % (len(plan), MODULE_XML, factor))
    print('      core patch: %d existing techs move, %d prerequisite lists change -> %s + %s'
          % (data['n_moved'], data['n_lists'], PATCH_SCRIPT, PATCH_DATA))
    print('      placeholder texts: %d keys (%d keys of new techs are already defined by staged batches) -> %s'
          % (len(keys), len(staged), PLACEHOLDER))
    if tables:
        print('      author tables read: %s' % ', '.join('%s (%s)' % (k, os.path.basename(v)) for k, v in tables.items()))
    n_def = sum(len(v) for v in defaults.values())
    if n_def:
        print('      %d techs ran on the neutral defaults of their thread (advisor + two flavours, no effect): %s'
              % (n_def, '; '.join('%s %d' % (k, len(v)) for k, v in defaults.items())))
    else:
        print('      every tech has author data')
    for w in warnings:
        print('WARNING  ' + w)
    for r in rejected:
        print('REJECTED ' + r)
    print('      written to %s (%s)' % (OUT, ('changed: ' + ', '.join(changed)) if changed
                                         else 'all four files are byte-identical to the last run'))
    if rejected:
        print('emit: %d author values REJECTED (the files are complete and loadable all the same: a rejected effect is left '
              'out, a rejected advisor / flavour list is replaced by the thread default) - exit code 1' % len(rejected))
    return 1 if rejected else 0


# ----------------------------------------------------------------------------------------------
# verify
# ----------------------------------------------------------------------------------------------
class V(object):
    def __init__(self):
        self.lines = []
        self.bad = []
        self.stale = []         # failed checks that mean "an input changed after emit" (run emit again)
        self.n = 0

    def say(self, s):
        self.lines.append(s)
        print(s)

    def ok(self, cond, what, detail='', stale=False):
        self.n += 1
        if cond:
            self.say('ok    %s' % what)
        else:
            self.bad.append(what)
            if stale:
                self.stale.append(what)
            self.say('FAIL  %s%s' % (what, (' - ' + detail) if detail else ''))
        return cond


def run_patch(script, mode, root, extra=()):
    p = subprocess.run([sys.executable, script, mode, '--root', root] + list(extra), capture_output=True, text=True, timeout=300)
    return p.returncode, (p.stdout or '').strip(), (p.stderr or '').strip()


def allowed_diff(orig_text, new_text):
    """Lines that differ between the original and the patched file, classified.  The two texts are cut at every
    <TechInfo> and compared piece by piece (a line diff of the whole 37,000-line file takes minutes).
    Returns (counts, bad lines)."""
    import difflib
    counts = collections.Counter()
    badl = []
    pat_x = re.compile(r'^\t\t\t<iGridX>-?\d+</iGridX>$')
    pat_p = re.compile(r'^\t\t\t\t<PrereqTech>\w+</PrereqTech>[ \t]*(<!--.*-->)?[ \t]*$')
    pat_b = re.compile(r'^\t\t\t</?AndPreReqs>$')
    pa, pb = orig_text.split('<TechInfo>'), new_text.split('<TechInfo>')
    if len(pa) != len(pb):
        return counts, ['the number of <TechInfo> entries differs: %d / %d' % (len(pa) - 1, len(pb) - 1)]
    for ea, eb in zip(pa, pb):
        if ea == eb:
            continue
        counts['entries'] += 1
        a, b = ea.split('\n'), eb.split('\n')
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == 'equal':
                continue
            counts['lines removed or replaced'] += i2 - i1
            counts['lines added or replacing'] += j2 - j1
            for l in a[i1:i2] + b[j1:j2]:
                if pat_x.match(l):
                    counts['iGridX'] += 1
                elif pat_p.match(l):
                    counts['PrereqTech'] += 1
                elif pat_b.match(l):
                    counts['AndPreReqs tag'] += 1
                else:
                    badl.append(l)
    return counts, badl


def t0_checks(v, g, core, module, plan, factor):
    """The static test T0 of ENGINE_FACTS_R7_TECH (d) on the staged tree."""
    enabled = [t for t, a in g.items() if not a.disabled]
    # names resolve, enabled prerequisites
    unknown = [(t, p) for t in enabled for p in g[t].prereqs() if p not in g]
    v.ok(not unknown, 'T0 every prerequisite name exists', str(unknown[:5]))
    dis = [(t, p) for t in enabled for p in g[t].prereqs() if p in g and g[p].disabled]
    v.ok(not dis, 'T0 no enabled tech has a disabled prerequisite', str(dis[:5]))
    order, cyc = tw.topo_order(g)
    v.ok(not cyc, 'T0 no cycle', str(cyc[:5]))
    types = [d.get('Type') for d in core] + [d.get('Type') for d in module]
    dup = [t for t, c in collections.Counter(types).items() if c > 1]
    v.ok(not dup, 'T0 no Type twice (core + module: %d entries)' % len(types), str(dup[:5]))
    cells = collections.Counter((g[t].x, g[t].y) for t in enabled if g[t].x > 0)
    v.ok(not [c for c, k in cells.items() if k > 1], 'T0 (x, y) unique among the %d enabled techs' % len(enabled))
    v.ok(all(g[t].y in tw.ROWS and g[t].x >= 1 for t in enabled), 'T0 iGridY odd 1..19 and iGridX >= 1 for every enabled tech')
    left = [(t, p) for t in enabled for p in g[t].ors if p in g and g[p].x >= g[t].x]
    v.ok(not left, 'T0 every OR prerequisite lies strictly left of its tech', str(left[:5]))
    v.ok(all(g[t].cost is not None and g[t].cost >= 1 for t in enabled), 'T0 iCost >= 1 for every enabled tech')
    # eras contiguous by column
    percol = collections.defaultdict(set)
    for t in enabled:
        percol[g[t].x].add(g[t].era)
    mixed = [x for x, e in percol.items() if len(e) > 1]
    seq = [sorted(percol[x])[0] for x in sorted(percol) if len(percol[x]) == 1]
    runs = [e for i, e in enumerate(seq) if i == 0 or seq[i - 1] != e]
    v.ok(not mixed and len(runs) == len(set(runs)) and runs == sorted(runs, key=tw.ERAS.index),
         'T0 eras are contiguous, increasing column blocks (%s)' % ' '.join(e[:4] for e in runs), 'mixed columns %s' % mixed[:5])
    # every tech of an era is forced through its gateway
    if not cyc:
        idx = dict((t, i) for i, t in enumerate(g))
        nec = tw.necessary_sets(g, idx)
        miss = []
        for t in enabled:
            gw = tw.GATEWAY.get(g[t].era)
            if gw and t != gw and gw in idx and not (nec[t] >> idx[gw]) & 1:
                miss.append(t)
        v.ok(not miss, 'T0 every enabled tech of an era has that era\'s gateway as a forced ancestor', str(miss[:5]))
        chain = [tw.GATEWAY[e] for e in tw.ERAS if e in tw.GATEWAY]
        okc = all((nec[b] >> idx[a]) & 1 for a, b in zip(chain, chain[1:]))
        v.ok(okc, 'T0 each gateway forces the previous one')
    # required tags
    by_type = dict((d.get('Type'), d) for d in core + module)
    need = ('Advisor', 'Era', 'iCost', 'Button', 'Sound', 'SoundMP', 'Quote', 'Description', 'Civilopedia')
    lack = [(t, tag) for t in enabled for tag in need if not by_type[t].get(tag)]
    v.ok(not lack, 'T0 Advisor, Era, iCost, Button, Sound, SoundMP, Quote, Description, Civilopedia present on every enabled tech',
         str(lack[:5]))
    eras_ok = set('C2C_ERA_' + e for e in tw.ERAS)
    badn = []
    for t in enabled:
        d = by_type[t]
        if d.get('Era') not in eras_ok:
            badn.append((t, d.get('Era')))
        if d.get('Advisor') not in ADVISORS:
            badn.append((t, d.get('Advisor')))
        for k, val in d.get('Flavors', []) if isinstance(d.get('Flavors'), list) else []:
            if k not in FLAVORS:
                badn.append((t, k))
    v.ok(not badn, 'T0 Era, Advisor and flavor names of every enabled tech are known ones', str(badn[:5]))
    # the names the new techs use must be names the core file itself uses (it loads today)
    live = collections.defaultdict(set)
    for d in core:
        if d.get('Era'):
            live['Era'].add(d.get('Era'))
        if d.get('Advisor'):
            live['Advisor'].add(d.get('Advisor'))
        for k, val in d.get('Flavors', []) if isinstance(d.get('Flavors'), list) else []:
            live['Flavor'].add(k)
        for k, val in d.get('DomainExtraMoves', []) if isinstance(d.get('DomainExtraMoves'), list) else []:
            live['Domain'].add(k)
        if d.get('Sound'):
            live['Sound'].add(d.get('Sound'))
        if d.get('SoundMP'):
            live['Sound'].add(d.get('SoundMP'))
    alien = []
    for d in module:
        t = d.get('Type')
        for kind, vals in (('Era', [d.get('Era')]), ('Advisor', [d.get('Advisor')]),
                           ('Flavor', [k for k, val in d.get('Flavors', [])]),
                           ('Domain', [k for k, val in d.get('DomainExtraMoves', [])]),
                           ('Sound', [d.get('Sound'), d.get('SoundMP')])):
            alien += [(t, kind, x) for x in vals if x not in live[kind]]
    v.ok(not alien, 'T0 every Era, Advisor, flavor, domain and sound name of a new tech is one the core tech file uses '
         '(%d eras, %d advisors, %d flavors)' % (len(live['Era']), len(live['Advisor']), len(live['Flavor'])), str(alien[:5]))


def cmd_verify(args):
    keep = '--keep' in args
    v = V()
    v.say('techweave verify  %s' % datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    before, plan, cols, notes = tw.load_all()
    expected, errors = tw.expected_after(before, plan, cols)
    v.ok(not errors, 'the plan applies to the snapshot', str(errors[:3]))
    paths = dict((n, os.path.join(OUT, n)) for n in (MODULE_XML, PATCH_SCRIPT, PATCH_DATA, PLACEHOLDER, SUMMARY))
    if not v.ok(all(os.path.isfile(p) for p in paths.values()), 'the five emitted files exist in weave\\out',
                'run python techweave.py emit'):
        return finish(v, None, keep)
    summary = json.load(open(paths[SUMMARY], encoding='utf-8'))
    factor = float(summary.get('cost_factor', 1.0))
    if os.path.normcase(summary.get('staging', STAGING)) != os.path.normcase(STAGING):
        v.say('      note: emit read the authors\' data from %s, verify reads %s' % (summary.get('staging'), STAGING))
    plan_raw = open(tw.PLAN, 'rb').read()
    v.ok(summary.get('plan_sha256') == sha(plan_raw), 'the emitted files were made from the current %s' % conf.PLAN_NAME,
         'the plan changed since emit: run python techweave.py emit', stale=True)
    for name, h in summary.get('files', {}).items():
        v.ok(os.path.isfile(os.path.join(OUT, name)) and sha(open(os.path.join(OUT, name), 'rb').read()) == h,
             'out\\%s is the file emit wrote' % name, 'changed after emit')
    v.ok(open(paths[PATCH_SCRIPT], 'rb').read() == open(os.path.join(tw.HERE, PATCH_SCRIPT), 'rb').read(),
         'out\\%s is identical to its source in weave\\' % PATCH_SCRIPT, 'the source changed since emit: run python techweave.py emit',
         stale=True)

    # ---- the scratch tree ---------------------------------------------------------------------
    src = original_core_path()
    orig = open(src, 'rb').read()
    v.say('      original core file: %s (%d bytes, sha256 %s)%s' % (os.path.relpath(src, tw.MOD), len(orig), sha(orig)[:16],
          '  [the live file is patched: its pre-horizons backup is the original]' if src != LIVE_CORE else ''))
    base = conf.VERIFY_SCRATCH
    scratch = os.path.join(base, 'run_%d' % os.getpid())      # one tree per run: verify runs of several agents may overlap
    sweep_scratch(base)
    if os.path.isdir(scratch):
        shutil.rmtree(scratch)
    root = os.path.join(scratch, 'root')
    tdir = os.path.join(root, 'Assets', 'XML', 'Technologies')
    mdir = os.path.join(root, 'Assets', 'Modules', 'Horizons')
    os.makedirs(tdir)
    os.makedirs(mdir)
    core_copy = os.path.join(tdir, 'CIV4TechInfos.xml')
    with open(core_copy, 'wb') as f:
        f.write(orig)
    script = paths[PATCH_SCRIPT]
    bak = core_copy + BAK
    mod_copy = os.path.join(mdir, MODULE_XML)

    # ---- the patch script on the copy ------------------------------------------------------------
    # the patch and the module file are one unit: without the module file apply must refuse
    rc, out, err = run_patch(script, 'apply', root)
    v.ok(rc == 1 and 'NOT APPLIED' in out and open(core_copy, 'rb').read() == orig and not os.path.exists(bak),
         'apply WITHOUT the module tech file in the tree: refused, nothing written (a patched core file without the new '
         'techs is the crash state)', '%d %s' % (rc, out))
    shutil.copyfile(paths[MODULE_XML], mod_copy)
    rc, out, err = run_patch(script, 'check', root)
    v.ok(rc == 0 and out.startswith('CIV4TechInfos.xml: unpatched') and len(out.splitlines()) == 1,
         'check on the fresh copy: one line, "unpatched", exit 0', '%d %s %s' % (rc, out, err))
    rc, out, err = run_patch(script, 'apply', root)
    v.ok(rc == 0, 'apply: exit 0 (%s)' % out.splitlines()[-1] if out else 'apply: exit 0', '%d %s %s' % (rc, out, err))
    patched = open(core_copy, 'rb').read()
    v.ok(os.path.isfile(bak) and open(bak, 'rb').read() == orig, 'apply made the backup, byte-identical to the original')
    v.ok(patched != orig, 'the copy was changed by apply')
    rc, out, err = run_patch(script, 'check', root)
    v.ok(rc == 0 and out.startswith('CIV4TechInfos.xml: patched and current') and len(out.splitlines()) == 1,
         'check after apply: one line, "patched and current", exit 0', '%d %s %s' % (rc, out, err))
    rc, out, err = run_patch(script, 'apply', root)
    v.ok(rc == 0 and open(core_copy, 'rb').read() == patched and open(bak, 'rb').read() == orig,
         'apply again: idempotent (file and backup unchanged)', '%d %s' % (rc, out))
    os.rename(mod_copy, mod_copy + '.away')
    rc, out, err = run_patch(script, 'check', root)
    v.ok(rc == 4 and 'NO module tech file' in out and len(out.splitlines()) == 1,
         'module tech file taken away from the patched tree: check names the crash state, exit 4', '%d %s' % (rc, out))
    os.rename(mod_copy + '.away', mod_copy)
    strays = [n for n in os.listdir(tdir) if n != 'CIV4TechInfos.xml' and
              (n.lower() == 'civ4techinfos.xml' or n.lower().endswith('_civ4techinfos.xml'))]
    v.ok(not strays and sorted(os.listdir(tdir)) == ['CIV4TechInfos.xml', 'CIV4TechInfos.xml' + BAK],
         'the Technologies folder holds the core file and its backup, nothing the game would load as a second core file',
         str(os.listdir(tdir)))

    # ---- what changed ----------------------------------------------------------------------------
    counts, badl = allowed_diff(orig.decode('latin-1'), patched.decode('latin-1'))
    v.ok(not badl, 'only <iGridX> lines, <PrereqTech> lines and <AndPreReqs> tags differ (%s)'
         % ', '.join('%s %d' % kv for kv in sorted(counts.items())), str(badl[:3]))
    v.ok(patched.count(b'<!--') == orig.count(b'<!--') and patched.count(b'\r') == orig.count(b'\r')
         and patched.endswith(b'\n') == orig.endswith(b'\n'), 'comments (%d), line ends and the file end are as before'
         % orig.count(b'<!--'))
    # disabled entries byte-identical
    def entry_texts(raw):
        txt = raw.decode('latin-1')
        return dict((re.search(r'<Type>(\w+)</Type>', m.group(0)).group(1), m.group(0))
                    for m in re.finditer(r'<TechInfo>.*?</TechInfo>', txt, flags=re.S))
    eo, ep = entry_texts(orig), entry_texts(patched)
    dis_changed = [t for t, b in before.items() if b.disabled and eo.get(t) != ep.get(t)]
    v.ok(len(eo) == len(ep) == len(before) and not dis_changed, 'all %d disabled entries are byte-identical'
         % sum(1 for b in before.values() if b.disabled), str(dis_changed[:5]))

    # ---- the graph the two files encode ------------------------------------------------------------
    rtag, ns, core = parse_tech_file(core_copy)
    mtag, mns, module = parse_tech_file(os.path.join(mdir, MODULE_XML))
    v.ok(mtag == 'Civ4TechInfos' and mns == 'x-schema:../../XML/Schema/C2C_CIV4TechnologiesSchema.xml' and len(module) == len(plan),
         'module file: root Civ4TechInfos / TechInfos / TechInfo, the schema header, %d entries' % len(module), '%s %s' % (mtag, mns))
    mraw = open(paths[MODULE_XML], 'rb').read()
    v.ok(all(c < 128 for c in mraw) and b'\r' not in mraw and b'\t' in mraw and mraw.endswith(b'</Civ4TechInfos>\n')
         and not [c for c in re.findall(rb'<!--(.*?)-->', mraw, flags=re.S) if b'--' in c],
         'module file: pure ASCII, LF line ends, tabs, no "--" inside its comment')
    g, gproblems = graph_from_infos(core, module, before, plan)
    v.ok(not gproblems, 'core + module read by the independent parser: %d techs' % len(g), str(gproblems[:5]))
    diffs = []
    for t, e in expected.items():
        a = g.get(t)
        if a is None:
            diffs.append('%s missing' % t)
            continue
        want_cost = scaled_cost(e.cost, factor) if e.new else e.cost
        cur = (a.x, a.y, a.cost, a.era, a.disabled, a.ors, a.ands)
        want = (e.x, e.y, want_cost, e.era, e.disabled, e.ors, e.ands)
        if cur != want:
            diffs.append('%s: files %s, plan %s' % (t, cur, want))
    diffs += ['%s is in the files but not in the plan' % t for t in g if t not in expected]
    v.ok(not diffs, 'the graph in the files IS the planned graph: cell, cost, era, disabled flag, OR and AND lists of all '
         '%d techs%s' % (len(expected), '' if factor == 1.0 else ' (new techs: plan cost x %g)' % factor), '; '.join(diffs[:4]))
    rep = tw.Report()
    tw.check_all(before, g, plan, cols, rep, cost_factor=factor)
    v.ok(not rep.violations, 'techweave check on the graph read from the files: %d violations' % len(rep.violations),
         '; '.join(rep.violations[:4]))
    t0_checks(v, g, core, module, plan, factor)

    # ---- the new entries, tag by tag -----------------------------------------------------------------
    by_type = dict((d.get('Type'), d) for d in module)
    probs = []
    author, rejected, tables, warnings = read_author_tables(plan)
    assets = asset_table(parse_tech_file(src)[2], before)
    for n in plan:
        d = by_type.get(n.type)
        if d is None:
            probs.append('%s missing' % n.type)
            continue
        key = 'TXT_KEY_' + n.type
        want = {'Description': key, 'Civilopedia': key + '_PEDIA', 'Strategy': key + '_STRATEGY', 'Quote': key + '_QUOTE',
                'Sound': SOUND, 'SoundMP': SOUND, 'bTrade': '1', 'Era': 'C2C_ERA_' + n.gera,
                'Button': button_for(n.type), 'iGridX': str(n.x), 'iGridY': str(n.y),
                'iCost': str(scaled_cost(n.cost, factor)), 'iAsset': str(asset_for(n, assets)),
                'Advisor': author[n.type]['advisor']}
        if getattr(n, 'leaf', False):       # religion leaf: as the live founding techs
            del want['bTrade']
            want.update({'bGlobal': '1', 'FirstFreeProphet': conf.LEAF_PROPHET, 'Advisor': conf.LEAF_ADVISOR})
        for tag, val in want.items():
            if d.get(tag) != val:
                probs.append('%s: <%s> is %r, expected %r' % (n.type, tag, d.get(tag), val))
        if len(d.get('OrPreReqs', [])) != 1 or d.get('OrPreReqs_other') or d.get('AndPreReqs_other'):
            probs.append('%s: not exactly one OR prerequisite' % n.type)
        fl = d.get('Flavors') or []
        if [(k, int(x)) for k, x in fl] != list(author[n.type]['flavors']) or not fl:
            probs.append('%s: flavors %s, expected %s' % (n.type, fl, author[n.type]['flavors']))
        eff = dict(author[n.type]['effects'])
        for tag in EFFECTS:
            if tag == 'DomainExtraMoves':
                if (d.get(tag) == [('DOMAIN_SEA', '1')]) != (tag in eff):
                    probs.append('%s: DomainExtraMoves does not match the author table' % n.type)
            elif (d.get(tag) is not None) != (tag in eff) or (tag in eff and d.get(tag) != str(eff[tag])):
                probs.append('%s: <%s> is %r, the author table says %r' % (n.type, tag, d.get(tag), eff.get(tag)))
        extra = [t_ for t_ in d['_tags'] if t_ not in set(want) | set(EFFECTS) | {'Type', 'Flavors', 'OrPreReqs', 'AndPreReqs'}]
        if extra:
            probs.append('%s: unexpected tags %s' % (n.type, extra))
    v.ok(not probs, 'every new entry: text keys, advisor, cost, era, iAsset, bTrade, cell, flavours, one OR, quote, sounds, '
         'button, effects exactly as plan + author data say',
         '%d differences, e.g. %s  [did an author table change after emit? run: python techweave.py emit]' % (len(probs), '; '.join(probs[:3])),
         stale=True)
    v.ok(not rejected, 'author tables: nothing rejected (%d tables, %d techs on thread defaults)'
         % (len(tables), sum(1 for n in plan if author[n.type]['source'] != 'table')), '; '.join(rejected[:3]))
    if warnings:
        v.say('      author tables: %d warnings (written all the same; see emit or out\\%s)' % (len(warnings), SUMMARY))
    if factor != 1.0:
        v.say('      COST LEVER: the new techs were written with COST_FACTOR %g (iCost = plan cost x %g)' % (factor, factor))

    # ---- placeholder texts ------------------------------------------------------------------------------
    staged = staged_text_keys()
    try:
        troot = ET.parse(paths[PLACEHOLDER]).getroot()
        shape_ok = _local(troot.tag) == 'Civ4GameText' and troot.tag.startswith('{http://www.firaxis.com}')
        keys = []
        for tx in troot:
            kids = [_local(c.tag) for c in tx]
            if _local(tx.tag) != 'TEXT' or kids != ['Tag', 'English'] or not (tx[1].text or '').strip():
                shape_ok = False
            keys.append((tx[0].text or '').strip())
    except Exception as e:
        shape_ok, keys = False, []
    praw = open(paths[PLACEHOLDER], 'rb').read()
    v.ok(shape_ok and all(c < 128 for c in praw) and praw.decode('ascii').split('\n')[1] == TEXT_ROOT,
         'placeholder text file: the validated shape (TEXT / Tag / English only), ASCII, %d keys' % len(keys))
    v.ok(len(keys) == len(set(keys)) and not [k for k in keys if k in staged],
         'placeholder text file defines no key twice and none that a staged batch defines (%d staged keys of new techs)' % len(staged),
         '%d keys, e.g. %s  [a batch staged these texts after emit: run python techweave.py emit]'
         % (len([k for k in keys if k in staged]), [k for k in keys if k in staged][:3]), stale=True)
    try:
        from lxml import etree as LET
        xsd = LET.XMLSchema(LET.parse(os.path.join(tw.MOD, 'Assets', 'XML', 'Schema', 'Civ4GameText.xsd')))
        v.ok(xsd.validate(LET.parse(paths[PLACEHOLDER])),
             'placeholder text file validates against the game\'s Assets\\XML\\Schema\\Civ4GameText.xsd', str(xsd.error_log)[:300])
    except ImportError:
        v.say('      (lxml is not installed: the placeholder file was not validated against Civ4GameText.xsd)')
    allk = [('TXT_KEY_' + n.type + suf) for n in plan for suf in TEXT_SUFFIXES]
    missing = [k for k in allk if k not in staged and k not in set(keys)]
    surplus = [k for k in keys if k not in set(allk)]
    v.ok(not missing and not surplus, 'T0 texts exist: all %d keys of the new techs are defined, by a staged batch or by the '
         'placeholder file' % len(allk), 'missing %s surplus %s  [did staged texts change after emit? run: python techweave.py emit]'
         % (missing[:3], surplus[:3]), stale=True)

    # ---- stale / damaged / revert ----------------------------------------------------------------------------
    ptxt = patched.decode('latin-1')
    m = re.search(r'<Type>TECH_AGRICULTURE</Type>.*?<iGridX>(\d+)</iGridX>', ptxt, flags=re.S)
    stale = ptxt[:m.start(1)] + str(int(m.group(1)) + 1) + ptxt[m.end(1):]
    open(core_copy, 'wb').write(stale.encode('latin-1'))
    rc, out, err = run_patch(script, 'check', root)
    v.ok(rc == 1 and out.startswith('CIV4TechInfos.xml: patched but stale'), 'a grid number changed by hand: check says '
         '"patched but stale", exit 1', '%d %s' % (rc, out))
    rc, out, err = run_patch(script, 'apply', root)
    v.ok(rc == 0 and open(core_copy, 'rb').read() == patched, 'apply repairs the stale file from the backup', '%d %s' % (rc, out))
    m = re.search(r'<iCost>(\d+)</iCost>', ptxt)
    dmg = ptxt[:m.start(1)] + str(int(m.group(1)) + 1) + ptxt[m.end(1):]
    open(core_copy, 'wb').write(dmg.encode('latin-1'))
    rc, out, err = run_patch(script, 'check', root)
    v.ok(rc == 3 and out.startswith('CIV4TechInfos.xml: damaged'), 'a cost changed by hand: check says "damaged", exit 3',
         '%d %s' % (rc, out))
    rc2, out2, err2 = run_patch(script, 'apply', root)
    v.ok(rc2 == 1 and open(core_copy, 'rb').read() == dmg.encode('latin-1'), 'apply refuses a damaged file and leaves it alone',
         '%d %s' % (rc2, out2))
    open(core_copy, 'wb').write(patched)
    stray = os.path.join(tdir, 'Copy_CIV4TechInfos.xml')
    open(stray, 'wb').write(orig)
    rc, out, err = run_patch(script, 'check', root)
    v.ok(rc == 3 and 'stray core file' in out, 'a stray *_CIV4TechInfos.xml in the folder: check says "damaged"', '%d %s' % (rc, out))
    os.remove(stray)
    rc, out, err = run_patch(script, 'revert', root)
    reverted = open(core_copy, 'rb').read()
    v.ok(rc == 0 and reverted == orig, 'revert: the copy is byte-identical to the original again (sha256 %s)' % sha(reverted)[:16],
         '%d %s' % (rc, out))
    v.ok(not os.path.exists(bak) and os.listdir(tdir) == ['CIV4TechInfos.xml'], 'revert removed the backup; the folder holds '
         'the core file only', str(os.listdir(tdir)))
    rc, out, err = run_patch(script, 'check', root)
    v.ok(rc == 0 and out.startswith('CIV4TechInfos.xml: unpatched'), 'check after revert: "unpatched", exit 0', '%d %s' % (rc, out))
    # the way back without a backup
    rc, out, err = run_patch(script, 'apply', root)
    os.remove(bak)
    rc1, out1, err1 = run_patch(script, 'check', root)
    rc2, out2, err2 = run_patch(script, 'revert', root)
    v.ok(rc == 0 and rc1 == 3 and 'backup' in out1 and rc2 == 0 and open(core_copy, 'rb').read() == orig,
         'backup deleted by hand: check says "damaged", revert still undoes every edit and gives the original bytes',
         '%d/%d/%d %s | %s' % (rc, rc1, rc2, out1, out2))

    # ---- the live folder (read only) ----------------------------------------------------------------------------
    rc, out, err = run_patch(script, 'check', tw.MOD)
    v.say('      live game file (read only): %s' % out)
    live_strays = [n for n in os.listdir(LIVE_DIR) if n != 'CIV4TechInfos.xml' and
                   (n.lower() == 'civ4techinfos.xml' or n.lower().endswith('_civ4techinfos.xml'))]
    v.ok(not live_strays, 'T0 no stray *_CIV4TechInfos.xml in the live XML\\Technologies folder', str(live_strays))
    return finish(v, scratch, keep)


def sweep_scratch(base, max_age=3600):
    """Removes the scratch trees of earlier runs that are older than an hour (a failed or killed run leaves one)."""
    if not os.path.isdir(base):
        return
    now = time.time()
    for n in os.listdir(base):
        d = os.path.join(base, n)
        try:
            if os.path.isdir(d) and now - os.path.getmtime(d) > max_age:
                shutil.rmtree(d)
        except OSError:
            pass


def finish(v, scratch, keep):
    # the scratch tree is kept only for a failure that needs looking at (not for staleness), or with --keep
    if scratch and os.path.isdir(scratch) and not keep and len(v.stale) == len(v.bad):
        shutil.rmtree(scratch, ignore_errors=True)
        try:
            os.rmdir(os.path.dirname(scratch))          # only when no other run is using it
        except OSError:
            pass
    elif scratch and os.path.isdir(scratch):
        v.say('      scratch tree kept: %s' % scratch)
    if not v.bad:
        tail = ' - the emitted files encode the plan, and revert gives back the original bytes'
    elif len(v.stale) == len(v.bad):
        tail = (' - STALE, not broken: the plan, an author table or staged texts changed after the last emit. '
                'Run: python techweave.py emit   and then verify again')
    else:
        tail = ''
    v.say('verify: %d checks, %d FAILED%s' % (v.n, len(v.bad), tail))
    # the log of the last run on the real output; a run on another --out folder keeps its log there
    log = VERIFY_LOG if os.path.normcase(OUT) == os.path.normcase(DEFAULT_OUT) else os.path.join(OUT, 'verify_last.txt')
    try:
        with open(log, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(v.lines) + '\n')
    except Exception:
        pass
    return 1 if v.bad else 0


def main(cmd, args):
    global STAGING, OUT
    for a in args:
        if a.startswith('--staging='):
            STAGING = os.path.abspath(a.split('=', 1)[1])
        elif a.startswith('--out='):
            OUT = os.path.abspath(a.split('=', 1)[1])
        elif a.startswith('--') and not a.startswith('--cost-factor=') and a != '--keep':
            print('unknown option %s' % a)
            return 2
    if cmd == 'emit':
        return cmd_emit(args)
    return cmd_verify(args)
