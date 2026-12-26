# -*- coding: utf-8 -*-
"""Read-only survey helper for batch QP: which techs are guaranteed ancestors of a given tech (AND prerequisites
transitively; for OR prerequisites a tech counts as guaranteed only if it is an ancestor of every OR branch).
python survey_techs.py TECH_A TECH_B ...  -> for each pair (unit tech, gate tech) prints whether the gate tech is implied."""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
p = os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')
t = io.open(p, encoding='latin-1').read()
t = re.sub(r'<!--.*?-->', '', t, flags=re.S)
AND, OR = {}, {}
for m in re.finditer(r'<TechInfo>(.*?)</TechInfo>', t, re.S):
    b = m.group(1)
    ty = re.search(r'<Type>\s*(.*?)\s*</Type>', b).group(1)
    a = re.search(r'<AndPreReqs>(.*?)</AndPreReqs>', b, re.S)
    o = re.search(r'<OrPreReqs>(.*?)</OrPreReqs>', b, re.S)
    AND[ty] = re.findall(r'(TECH_[A-Z0-9_]+)', a.group(1)) if a else []
    OR[ty] = re.findall(r'(TECH_[A-Z0-9_]+)', o.group(1)) if o else []
memo = {}


def implied(tech):
    """set of techs that every path to tech must have researched"""
    if tech in memo:
        return memo[tech]
    memo[tech] = set()
    s = set()
    for a in AND.get(tech, []):
        s |= {a} | implied(a)
    if OR.get(tech):
        common = None
        for o in OR[tech]:
            x = {o} | implied(o)
            common = x if common is None else (common & x)
        s |= common or set()
    memo[tech] = s
    return s


PAIRS = [('TECH_CELEBRATION', 'TECH_PREHISTORIC_MUSIC'), ('TECH_CELEBRATION', 'TECH_PREHISTORIC_DANCE'),
         ('TECH_FOLK_MUSIC', 'TECH_PREHISTORIC_MUSIC'), ('TECH_FOLK_MUSIC', 'TECH_CELEBRATION'), ('TECH_FOLK_MUSIC', 'TECH_PREHISTORIC_DANCE'),
         ('TECH_DRAMA', 'TECH_FOLK_MUSIC'), ('TECH_DRAMA', 'TECH_POETRY'), ('TECH_DRAMA', 'TECH_LITERATURE'),
         ('TECH_CHIVALRY', 'TECH_POETRY'), ('TECH_CHIVALRY', 'TECH_MUSICAL_NOTATION'), ('TECH_CHIVALRY', 'TECH_DRAMA'), ('TECH_CHIVALRY', 'TECH_HERALDRY'),
         ('TECH_FREE_ARTISTRY', 'TECH_DRAMA'), ('TECH_FREE_ARTISTRY', 'TECH_TRADE'), ('TECH_FREE_ARTISTRY', 'TECH_CHIVALRY'), ('TECH_FREE_ARTISTRY', 'TECH_POETRY'),
         ('TECH_ROMANTICISM', 'TECH_TRADE'), ('TECH_ROMANTICISM', 'TECH_CHARIOTRY'), ('TECH_ROMANTICISM', 'TECH_FREE_ARTISTRY'), ('TECH_ROMANTICISM', 'TECH_DRAMA'),
         ('TECH_ELECTRONICS', 'TECH_ROMANTICISM'), ('TECH_ELECTRONICS', 'TECH_MASS_MEDIA'),
         ('TECH_HOLOGRAPHICS', 'TECH_ELECTRONICS'), ('TECH_HOLOGRAPHICS', 'TECH_AUGMENTED_REALITY'),
         ('TECH_WEIGHTLESS_FLIGHT', 'TECH_BATTLEFIELD_SPORTS'), ('TECH_WEIGHTLESS_FLIGHT', 'TECH_HOLOGRAPHICS'), ('TECH_WEIGHTLESS_FLIGHT', 'TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS'),
         ('TECH_WEIGHTLESS_FLIGHT', 'TECH_DEEP_SPACE_COLONIES')]
args = sys.argv[1:]
if args:
    PAIRS = [(args[i], args[i + 1]) for i in range(0, len(args) - 1, 2)]
for u, g in PAIRS:
    print('%-28s implies %-32s %s' % (u, g, g in implied(u)))
for tch in ('TECH_CELEBRATION', 'TECH_FOLK_MUSIC', 'TECH_DRAMA', 'TECH_CHIVALRY', 'TECH_FREE_ARTISTRY', 'TECH_ROMANTICISM', 'TECH_ELECTRONICS', 'TECH_HOLOGRAPHICS', 'TECH_WEIGHTLESS_FLIGHT'):
    print(tch, 'AND', AND.get(tch), 'OR', OR.get(tch))
