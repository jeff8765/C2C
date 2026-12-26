# -*- coding: utf-8 -*-
"""Shared loaders for batch UM (round 11): live units and art defines (installed game incl. the Horizons module),
the round-11 units plan rows of batch UM, and technology cost columns."""
import csv, json, os, re
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
UM = os.path.abspath(os.path.join(HERE, '..'))
HZ = os.path.abspath(os.path.join(UM, '..', '..'))
MOD = os.path.abspath(os.path.join(HZ, '..'))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
PLAN = os.path.join(HZ, 'content', 'r11', 'units', 'UNITS_PLAN_R11.tsv')


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


def load_live(kind):
    """Type -> element, first FULL definition wins (zDepend partial patches are skipped)."""
    out = {}
    for rel in R['kinds'][kind]['files']:
        if os.path.basename(rel).lower().startswith('zdepend'):
            continue
        root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == kind:
                t = [c for c in e if ln(c) == 'Type']
                if t and t[0].text and t[0].text.strip() not in out:
                    out[t[0].text.strip()] = e
    return out


LIVE = load_live('UnitInfo')
ARTS = load_live('UnitArtInfo')


def plan_rows(batch='UM'):
    with open(PLAN, encoding='utf-8') as f:
        return [r for r in csv.DictReader(f, delimiter='\t') if r['batch'] == batch]


def read_tsv(path):
    with open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def cost_cols():
    """Type -> cost_col: live techs from content/r7/cost_columns.tsv, pack techs of rounds 7 / 8 from their frozen
    plans, round-11 techs from TECH_PLAN_R11.tsv once it exists."""
    out = {}
    for r in read_tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')):
        out[r['type']] = int(r['cost_col'])
    for p in (os.path.join(HZ, 'content', 'r7', 'r7_frozen', 'TECH_PLAN_R7.tsv'),
              os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'),
              os.path.join(HZ, 'content', 'r11', 'TECH_PLAN_R11.tsv')):
        if os.path.exists(p):
            for r in read_tsv(p):
                if r.get('cost_col', '').strip().isdigit() and r['type'] not in out:
                    out[r['type']] = int(r['cost_col'])
    return out


def rule_reg():
    """cost_col -> ordinary building cost of the house rule (content/r8/cost_levels_r8.tsv rule_REG)."""
    out = {}
    for r in read_tsv(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')):
        if r['cost_col'].strip().isdigit() and r['rule_REG'].strip().isdigit():
            out.setdefault(int(r['cost_col']), int(r['rule_REG']))
    return out
