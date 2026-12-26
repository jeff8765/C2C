p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
# ---- fifth pass -------------------------------------------------------------------------------------------------
_UPD5 = {
    'TECH_HZ_SPIRITISM': {'ors': [('Pedagogy', 'draft'), ('Compulsory Education', 'Kardec was a schoolteacher'),
                                  ('Psychoanalysis', 'Jung\\'s dissertation (1902) studied a spiritist medium'),
                                  ('Comparative Religion', 'the new religious movements of the century')]},
    'TECH_HZ_COMICS': {'ors': [('Journalism', 'draft'),
                               ('Animation', 'Winsor McCay drew both; the comic book (1938) and manga came after the '
                                             'animated cartoon'),
                               ('Science Fiction', 'the comic book grew out of the pulp magazines; Siegel and Shuster '
                                                   'came from science-fiction fandom'),
                               ('Variety Theatre', 'the comic strip and the music hall were the popular entertainments '
                                                   'of the 1890s')]},
    'TECH_HZ_SPECTROSCOPY': {'ors': [('Chemistry', 'draft'), ('Incandescent Lighting', 'light sources and their spectra'),
                                     ('X-Rays', 'the physics of radiation'),
                                     ('Climatology', 'WEAK, forced by the full Industrial era: Tyndall\\'s infrared '
                                                     'absorption measurements of gases (1859) belong to both')]},
    'TECH_HZ_REWILDING': {'prio': 1, 'ors': [('Conservation Biology', 'draft'),
                                             ('Industrial Ecology', 'restoring industrial land'),
                                             ('Marine Architecture', 'reef and coast restoration')]},
}
for _k, _v in _UPD5.items():
    OVR.setdefault(_k, {}).update(_v)
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
