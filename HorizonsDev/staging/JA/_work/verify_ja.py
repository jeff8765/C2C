# -*- coding: ascii -*-
"""Checker for Horizons batch JA (round 8): the rules of the batch that the general validator cannot know.

    python verify_ja.py

Reads only the GENERATED files (Modules\\Horizons\\Horizons_JA_CIV4ProjectInfo.xml, the GameText file, art_JA.tsv) and
the round-8 reference tables; never the generator. Rules (ROUND8_GUIDE 1.3, 1.4, 12.5; ENGINE_FACTS_R8_ENDGAME 4b, 8d;
AUTHOR_BRIEF_R8 "World, projects"):
  R1  fourteen projects, Types PROJECT_HZ_<NAME>, keys TXT_KEY_<Type> / _PEDIA (/ _STRATEGY), all defined
  R2  at least five projects on a technology before the Renaissance; none in the Transhuman or Stellar era
  R3  themes: at least three great science collaborations (G68) and three treaties for the planet (G69)
  R4  exactly one of iMaxGlobalInstances 1 / iMaxTeamInstances 1
  R5  iCost = 8 x house cost base at the technology's frozen cost column (content\\r7\\cost_columns.tsv)
  R6  only tags of the allowed list; none of the forbidden ones (bSpaceship, victory tags, PrereqProjects ...)
  R7  MapCategoryTypes = MAPCATEGORY_EARTH only
  R8  at least one effect the AI counts (CommerceModifiers, iGlobalHappiness, iGlobalHealth, iWorldHealth)
  R9  effects inside the envelope of live projects (commerce <= 10 each before the Atomic era, <= 15 after;
      happiness / health <= 1; maintenance modifiers -10 .. 0; bonus build speed <= 100)
  R10 technology enabled (live tree) or a round-8 draft technology; no live or staged project on the same technology;
      no two JA projects on one technology; bonus types exist
  R11 art: Button Art/Interface/Buttons/Horizons/hz_proj_<name>.dds, MovieDefineTag ART_DEF_MOVIE_HZ_<NAME> and no
      building BUILDING_HZ_<NAME> anywhere (its splash define would be the same); art_JA.tsv has an icon and a splash
      row per project with a brief of 12+ words
  R12 display names unique in the batch and free in the game and in the staged round-8 batches (names_r8.py --exact)
  R13 texts ASCII; no percent sign, no raw < > &, no long dash; pedia 100-190 words; strategy at most 45 words
  R14 (review R8 2026-11-15, finding 1) no two projects of the batch, and no project of the batch and a live project
      (core CIV4ProjectInfo.xml, round 2's PJ), carry the same set of effects (build-speed bonuses not counted)
"""
import csv, io, os, re, subprocess, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
JA = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(JA))
MOD = os.path.dirname(HZ)
PROJ_XML = os.path.join(JA, 'Modules', 'Horizons', 'Horizons_JA_CIV4ProjectInfo.xml')
TEXT_XML = os.path.join(JA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_JA_CIV4GameText.xml')
ART = os.path.join(JA, 'art_JA.tsv')
NAMES = os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv')
TREE = os.path.join(HZ, 'content', 'r8', 'tech_tree_r8.tsv')
DRAFT = os.path.join(HZ, 'content', 'r8', 'TECH_DRAFT_R8.tsv')
COSTCOLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
COSTRULE = os.path.join(HZ, 'survey', 'house_cost_rule.txt')
NAMES_TOOL = os.path.join(HZ, 'content', 'r8', 'research', 'coordinator', 'names_r8.py')
LIVE_PROJECT_FILES = [os.path.join(MOD, 'Assets', 'XML', 'GameInfo', 'CIV4ProjectInfo.xml'),
                      os.path.join(MOD, 'Assets', 'Modules', 'Horizons', 'Horizons_PJ_CIV4ProjectInfo.xml')]

N_PROJECTS = 14
EARLY_ERAS = ('Prehistoric', 'Ancient', 'Classical', 'Medieval')
BANNED_ERAS = ('Transhuman', 'Stellar')
LATE_ERAS = ('Atomic', 'Information', 'Nanotech')
G68 = set(['PROJECT_HZ_CENSUS_OF_MARINE_LIFE', 'PROJECT_HZ_GAIA_STAR_SURVEY', 'PROJECT_HZ_EVENT_HORIZON_TELESCOPE',
           'PROJECT_HZ_SQUARE_KILOMETRE_ARRAY'])
G69 = set(['PROJECT_HZ_LAW_OF_THE_SEA', 'PROJECT_HZ_MONTREAL_PROTOCOL', 'PROJECT_HZ_POLIO_ERADICATION',
           'PROJECT_HZ_PARIS_AGREEMENT'])
ALLOWED = set(['Type', 'Description', 'Civilopedia', 'Strategy', 'MapCategoryTypes', 'TechPrereq', 'iMaxGlobalInstances',
               'iMaxTeamInstances', 'iCost', 'iGlobalMaintenanceModifier', 'iNumCitiesMaintenanceModifier',
               'iGlobalHealth', 'iGlobalHappiness', 'iWorldHealth', 'iWorldHappiness', 'iWorldTradeRoutes',
               'BonusProductionModifiers', 'CommerceModifiers', 'MovieDefineTag', 'Button'])
# what a project does when completed (CvTeam::processProjectChange); BonusProductionModifiers only speed the building
EFFECT_TAGS = ('iGlobalHappiness', 'iGlobalHealth', 'iWorldHappiness', 'iWorldHealth', 'iWorldTradeRoutes',
               'iGlobalMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iDistanceMaintenanceModifier',
               'iConnectedCityMaintenanceModifier', 'iNukeInterception', 'iTechShare', 'iInflationModifier',
               'bTechShareWithHalfCivs', 'EveryoneSpecialBuilding', 'EveryoneSpecialUnit')
FORBIDDEN = set(['bSpaceship', 'VictoryPrereq', 'VictoryThresholds', 'VictoryMinThresholds', 'iVictoryDelayPercent',
                 'iSuccessRate', 'PrereqProjects', 'AnyonePrereqProject', 'AnyoneProjectPrereq', 'bAllowsNukes',
                 'EveryoneSpecialBuilding', 'EveryoneSpecialUnit', 'iNukeInterception'])
AI_EFFECTS = ('CommerceModifiers', 'iGlobalHappiness', 'iGlobalHealth', 'iWorldHealth', 'iWorldHappiness',
              'iWorldTradeRoutes')


def effect_set(p):
    """Frozen set of (tag, value) for what the project does on completion; commerce as (commerce index, percent)."""
    out = set()
    for c in kids(p):
        tag = ln(c)
        if tag == 'CommerceModifiers':
            for i, v in enumerate(kids(c)):
                if int(txt(v) or 0):
                    out.add(('commerce%d' % i, int(txt(v))))
        elif tag in EFFECT_TAGS and txt(c) not in (None, '', '0', 'NONE'):
            out.add((tag, txt(c)))
    return frozenset(out)

errors = []
notes = []


def err(rule, what, msg):
    errors.append('%-4s %s: %s' % (rule, what, msg))


def ln(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else None


def kids(e):
    return [c for c in e if isinstance(c.tag, str)]


def txt(e):
    return (e.text or '').strip() if e is not None else None


def tsv(path):
    with io.open(path, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def words(s):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'.,-]*", s or ''))


def norm(s):
    s = re.sub(r'\[[^\]]*\]', '', s or '').strip().lower()
    s = re.sub(r'^(the|le|la) ', '', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def main():
    parser = etree.XMLParser(remove_comments=True)
    root = etree.parse(PROJ_XML, parser).getroot()
    texts = {}
    for t in etree.parse(TEXT_XML, parser).getroot().iter('{*}TEXT'):
        texts[txt(t.find('{*}Tag'))] = t.find('{*}English').text or ''
    tree = dict((r['type'], r) for r in tsv(TREE))
    draft = dict((r['type'], r) for r in tsv(DRAFT))
    costcol = dict((r['type'], int(r['cost_col'])) for r in tsv(COSTCOLS))
    base = {}
    for line in io.open(COSTRULE, encoding='utf-8'):
        p = line.rstrip('\n').split('\t')
        if len(p) >= 3 and p[0].strip().isdigit():
            base[int(p[0])] = int(p[2])
    existing = tsv(NAMES)
    existing_types = set(r['type'] for r in existing)
    bonus_types = set(r['type'] for r in existing if r['kind'] == 'bonus')

    # techs that already carry a project: live files + every other staged batch
    taken = {}
    live_effects = {}           # effect set -> live project Type (R14)
    for f in LIVE_PROJECT_FILES:
        for p in etree.parse(f, parser).getroot().iter('{*}ProjectInfo'):
            taken[txt(p.find('{*}TechPrereq'))] = txt(p.find('{*}Type'))
            es = effect_set(p)
            if es:
                live_effects.setdefault(es, txt(p.find('{*}Type')))
    staged_buildings = set()
    sdir = os.path.join(HZ, 'staging')
    for b in sorted(os.listdir(sdir)):
        mdir = os.path.join(sdir, b, 'Modules', 'Horizons')
        if b == 'JA' or not os.path.isdir(mdir):
            continue
        for fn in os.listdir(mdir):
            path = os.path.join(mdir, fn)
            low = fn.lower()
            if low.endswith('civ4projectinfo.xml'):
                try:
                    for p in etree.parse(path, parser).getroot().iter('{*}ProjectInfo'):
                        taken.setdefault(txt(p.find('{*}TechPrereq')), '%s (staged %s)' % (txt(p.find('{*}Type')), b))
                except etree.XMLSyntaxError as e:
                    notes.append('could not read %s/%s: %s' % (b, fn, e))
            elif low.endswith('civ4buildinginfos.xml'):
                staged_buildings.update(re.findall(r'<Type>(BUILDING_HZ_[A-Z0-9_]+)</Type>',
                                                   io.open(path, encoding='utf-8', errors='replace').read()))

    projects = [p for p in root.iter('{*}ProjectInfo')]
    if len(projects) != N_PROJECTS:
        err('R1', 'batch', '%d projects, %d wanted' % (len(projects), N_PROJECTS))
    early = 0
    seen_tech = {}
    seen_name = {}
    seen_effects = {}
    types = []
    for p in projects:
        tags = {}
        for c in kids(p):
            if ln(c) in tags:
                err('R6', txt(p.find('{*}Type')), 'tag <%s> twice' % ln(c))
            tags[ln(c)] = c
        t = txt(tags.get('Type'))
        types.append(t)
        m = re.match(r'^PROJECT_HZ_([A-Z0-9]+(?:_[A-Z0-9]+)*)$', t or '')
        if not m:
            err('R1', t, 'Type is not PROJECT_HZ_<NAME>')
            continue
        name = m.group(1)
        if t in existing_types:
            err('R1', t, 'Type exists already in the game')
        # R1 keys
        want = {'Description': 'TXT_KEY_' + t, 'Civilopedia': 'TXT_KEY_%s_PEDIA' % t}
        if 'Strategy' in tags:
            want['Strategy'] = 'TXT_KEY_%s_STRATEGY' % t
        for tag, key in want.items():
            if txt(tags.get(tag)) != key:
                err('R1', t, '<%s> is %s, wanted %s' % (tag, txt(tags.get(tag)), key))
            elif key not in texts:
                err('R1', t, 'text key %s is not defined' % key)
        # R2 era
        tech = txt(tags.get('TechPrereq'))
        if tech in tree:
            era = tree[tech]['era']
            if tree[tech]['enabled'] != 'yes':
                err('R10', t, '%s is not enabled' % tech)
        elif tech in draft:
            era = draft[tech]['era'].title()
            notes.append('%s: round-8 draft technology %s (cost column not final)' % (t, tech))
        else:
            err('R10', t, 'technology %s is neither live nor in the round-8 draft' % tech)
            era = '?'
        if era in EARLY_ERAS:
            early += 1
        if era in BANNED_ERAS:
            err('R2', t, 'technology %s is in the %s era (the destiny batches own it)' % (tech, era))
        if t in G68 | G69 and era not in LATE_ERAS:
            err('R3', t, 'theme G68 / G69 project outside Atomic-Nanotech (%s)' % era)
        # R10 technology use
        if tech in taken:
            err('R10', t, '%s already carries project %s' % (tech, taken[tech]))
        if tech in seen_tech:
            err('R10', t, '%s also carries %s of this batch' % (tech, seen_tech[tech]))
        seen_tech[tech] = t
        # R4 scope
        g, tm = txt(tags.get('iMaxGlobalInstances')), txt(tags.get('iMaxTeamInstances'))
        if (g == '1') == (tm == '1') or (g not in (None, '1')) or (tm not in (None, '1')):
            err('R4', t, 'iMaxGlobalInstances %s / iMaxTeamInstances %s: exactly one must be 1' % (g, tm))
        # R5 cost
        cost = int(txt(tags.get('iCost')) or 0)
        if tech in costcol:
            want_cost = 8 * base[costcol[tech]]
            if cost != want_cost:
                err('R5', t, 'iCost %d, wanted 8 x %d = %d (cost column %d of %s)'
                    % (cost, base[costcol[tech]], want_cost, costcol[tech], tech))
        else:
            notes.append('%s: no frozen cost column for %s - cost %d unchecked' % (t, tech, cost))
        # R6 tags
        for tag in tags:
            if tag in FORBIDDEN:
                err('R6', t, 'forbidden tag <%s>' % tag)
            elif tag not in ALLOWED:
                err('R6', t, 'tag <%s> is not in the allowed list' % tag)
        # R7 map category
        cats = [txt(c) for c in kids(tags['MapCategoryTypes'])] if 'MapCategoryTypes' in tags else []
        if cats != ['MAPCATEGORY_EARTH']:
            err('R7', t, 'MapCategoryTypes %s, wanted MAPCATEGORY_EARTH only' % cats)
        # R8 / R9 effects
        com = [int(txt(c)) for c in kids(tags['CommerceModifiers'])] if 'CommerceModifiers' in tags else []
        if not any(com) and not any(int(txt(tags[x]) or 0) for x in AI_EFFECTS[1:] if x in tags):
            err('R8', t, 'no effect the AI counts')
        cap = 10 if era in EARLY_ERAS + ('Renaissance', 'Industrial') else 15
        for i, v in enumerate(com):
            if v < 0 or v > cap:
                err('R9', t, 'commerce %d = %d outside 0..%d' % (i, v, cap))
        if len(com) > 4:
            err('R9', t, 'more than four CommerceModifiers')
        for x in ('iGlobalHappiness', 'iGlobalHealth', 'iWorldHealth', 'iWorldHappiness', 'iWorldTradeRoutes'):
            if x in tags and not 0 < int(txt(tags[x])) <= 1:
                err('R9', t, '<%s> %s outside 1..1' % (x, txt(tags[x])))
        # R14 effect sets
        es = effect_set(p)
        if es in live_effects:
            err('R14', t, 'same effects as the live project %s: %s' % (live_effects[es], sorted(es)))
        if es in seen_effects:
            err('R14', t, 'same effects as %s of this batch: %s' % (seen_effects[es], sorted(es)))
        seen_effects[es] = t
        for x in ('iGlobalMaintenanceModifier', 'iNumCitiesMaintenanceModifier'):
            if x in tags and not -10 <= int(txt(tags[x])) < 0:
                err('R9', t, '<%s> %s outside -10..-1' % (x, txt(tags[x])))
        if 'BonusProductionModifiers' in tags:
            for bp in kids(tags['BonusProductionModifiers']):
                bt, bv = txt(bp.find('{*}BonusType')), int(txt(bp.find('{*}iProductonModifier')) or 0)
                if bt not in bonus_types:
                    err('R10', t, 'bonus %s does not exist' % bt)
                if not 0 < bv <= 100:
                    err('R9', t, 'bonus %s build speed %d outside 1..100' % (bt, bv))
        # R11 art
        aid = 'hz_proj_' + name.lower()
        if txt(tags.get('Button')) != 'Art/Interface/Buttons/Horizons/%s.dds' % aid:
            err('R11', t, 'Button %s' % txt(tags.get('Button')))
        if txt(tags.get('MovieDefineTag')) != 'ART_DEF_MOVIE_HZ_' + name:
            err('R11', t, 'MovieDefineTag %s, wanted ART_DEF_MOVIE_HZ_%s' % (txt(tags.get('MovieDefineTag')), name))
        if 'BUILDING_HZ_' + name in existing_types or 'BUILDING_HZ_' + name in staged_buildings:
            err('R11', t, 'BUILDING_HZ_%s exists: its splash define ART_DEF_MOVIE_HZ_%s would clash' % (name, name))
        # R12 names (inside the batch here; the game and other batches through names_r8.py below)
        title = texts.get('TXT_KEY_' + t, '')
        if norm(title) in seen_name:
            err('R12', t, 'display name "%s" also used by %s' % (title, seen_name[norm(title)]))
        seen_name[norm(title)] = t
        # R13 texts
        for key in want.values():
            s = texts.get(key, '')
            try:
                s.encode('ascii')
            except UnicodeEncodeError:
                err('R13', key, 'non-ASCII character')
            for bad in ('%', '<', '>', '&', '--'):
                if bad in s:
                    err('R13', key, 'contains %r' % bad)
            if key.endswith('_PEDIA') and not 100 <= words(s) <= 190:
                err('R13', key, 'pedia has %d words (100-190)' % words(s))
            if key.endswith('_STRATEGY') and words(s) > 45:
                err('R13', key, 'strategy has %d words (45 at most)' % words(s))
            if key == 'TXT_KEY_' + t and not 3 <= len(s) <= 40:
                err('R13', key, 'name "%s" is %d characters long (3-40)' % (s, len(s)))
    if early < 5:
        err('R2', 'batch', 'only %d projects before the Renaissance (5 wanted)' % early)
    if len(G68 & set(types)) < 3 or len(G69 & set(types)) < 3:
        err('R3', 'batch', 'G68 %d, G69 %d projects (3 each wanted)' % (len(G68 & set(types)), len(G69 & set(types))))

    # R11 art table
    rows = tsv(ART)
    if rows and list(rows[0].keys())[:4] != ['id', 'kind', 'subject', 'brief']:
        err('R11', 'art_JA.tsv', 'header must be id kind subject brief')
    have = {}
    for r in rows:
        have.setdefault(r['id'], set()).add(r['kind'])
        if words(r.get('brief')) < 12:
            err('R11', r['id'], '%s brief has %d words' % (r['kind'], words(r.get('brief'))))
    for t in types:
        aid = 'hz_proj_' + t[len('PROJECT_HZ_'):].lower()
        for k in ('icon', 'splash'):
            if k not in have.get(aid, ()):
                err('R11', aid, 'no %s row in art_JA.tsv' % k)
    for aid in have:
        if 'PROJECT_HZ_' + aid[len('hz_proj_'):].upper() not in types:
            err('R11', aid, 'art row for no project of this batch')

    # R12 names in the game and the staged round-8 batches
    if os.path.exists(NAMES_TOOL):
        pairs = ['%s=%s' % (t, texts.get('TXT_KEY_' + t, '')) for t in types]
        r = subprocess.run([sys.executable, NAMES_TOOL, '--mine', 'JA', '--exact'] + pairs,
                           capture_output=True, text=True)
        clash = [l for l in r.stdout.splitlines() if l.strip().upper().startswith('EXACT')]
        for l in clash:
            err('R12', 'names_r8', l.strip())
        if r.returncode not in (0, 1):
            notes.append('names_r8.py exit %d: %s' % (r.returncode, (r.stderr or r.stdout).strip()[-300:]))
        elif r.returncode == 1 and not clash:
            err('R12', 'names_r8', 'exit 1 without an EXACT line: %s' % r.stdout.strip()[-300:])
    else:
        notes.append('names_r8.py not found - R12 checked inside the batch only')

    for n in notes:
        print('note: ' + n)
    for e in errors:
        print('ERROR ' + e)
    print('verify_ja: %d projects (%d before the Renaissance, G68 %d, G69 %d), %d text keys, %d art rows - %d errors'
          % (len(projects), early, len(G68 & set(types)), len(G69 & set(types)), len(texts), len(rows), len(errors)))
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
