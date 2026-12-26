"""r8-rev-destiny: DF endure choices - no Preparedness drain, no pillage (applied once, LF kept)."""
import re, shutil, sys
P = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\staging\DF\_work\gen_df.py"
B = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r8\review\_work\r8-rev-destiny\gen_df.py.before_review"
shutil.copyfile(P, B)
s = open(P, 'rb').read().decode('utf-8')
assert '\r\n' not in s
n_drain = len(re.findall(r'drain=[1-9]\d*, lesson=', s))
s = re.sub(r'drain=[1-9]\d*, lesson=', 'drain=0, lesson=', s)
old_ast = "  anger=1, pillage=4, drain=0, lesson='BUILDING_HZ_LESSON_ASTEROID',"
assert s.count(old_ast) == 1
s = s.replace(old_ast, "  anger=2, pillage=0, drain=0, lesson='BUILDING_HZ_LESSON_ASTEROID',")
old_fn = '''    """Tags in the schema order of C2C_CIV4EventSchema.xml (EventInfo)."""
    L = [('Type', etype), ('Description', 'TXT_KEY_' + etype)]'''
new_fn = '''    """Tags in the schema order of C2C_CIV4EventSchema.xml (EventInfo)."""
    # r8-rev-destiny (review 2026-11-15): an "endure" choice is hurry anger only.
    # - Event <Properties> are added again on EVERY modifier recalculation: CvCity::recalculateModifiers replays each
    #   occurred event with adjustModifiersOnly (CvCity.cpp 22364-22371) and applyEvent adds the properties without
    #   that guard (18791) while m_Properties is not cleared (22200) - the drain would repeat after every install.
    # - iMaxPillage DESTROYS improvements around the city (setImprovementType NO_IMPROVEMENT, 18646-18672): permanent.
    if drain or pillage:
        raise SystemExit('event_xml: no Preparedness drain and no pillage on a Filters choice (review DF 1-2)')
    L = [('Type', etype), ('Description', 'TXT_KEY_' + etype)]'''
assert s.count(old_fn) == 1
s = s.replace(old_fn, new_fn)
old_doc = '''Preparedness (batch YP) is behind USE_PREPAREDNESS (guide 3.4): building sources, the endure choices' one-time
drain, and the `prep>=n` alternatives'''
if s.count(old_doc) == 1:
    s = s.replace(old_doc, '''Preparedness (batch YP) is behind USE_PREPAREDNESS (guide 3.4): building sources (the endure choices carry no
drain since the review), and the `prep>=n` alternatives''')
open(P, 'wb').write(s.encode('utf-8'))
print('drains zeroed: %d; asteroid pillage removed; guard added' % n_drain)
