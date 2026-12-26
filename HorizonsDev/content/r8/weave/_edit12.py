p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
# ---- fourth pass ------------------------------------------------------------------------------------------------
_UPD4 = {
    'TECH_HZ_CASTLE_BUILDING': {'tos': [('Feudalism', 'draft'), ('Chivalry', 'the mounted knight fought out of the castle'),
                                        ('Gunpowder', 'siege cannon were built to break the castle')]},
    'TECH_HZ_TRANSLATION_MOVEMENT': {'ors': [('Paper', 'draft'),
                                             ('Alchemy', 'the Arabic alchemy of Jabir was among the books Toledo '
                                                         'translated'),
                                             ('Infirmaries', 'Ibn Sina\\'s Canon was translated by Gerard of Cremona'),
                                             ('Education', 'the universities taught the translated books')]},
    'TECH_HZ_NEUROLOGY': {'prio': 2, 'ors': [('Voltaic Pile', 'draft'),
                                             ('Radio', 'valve amplifiers made nerve signals measurable: Berger\\'s '
                                                       'EEG (1924), Adrian\\'s nerve recordings (1925-28)'),
                                             ('X-Rays', 'the new instruments of clinical medicine')]},
    'TECH_HZ_PERIODIC_LAW': {'prio': 3, 'ors': [('Research Universities', 'draft'),
                                                ('X-Rays', 'Moseley\\'s X-ray spectra (1913) gave the table its atomic '
                                                           'numbers'),
                                                ('Spectroscopy', 'Bunsen and Kirchhoff\\'s new elements fed the table')]},
    'TECH_HZ_SPECTROSCOPY': {'prio': 4},
    'TECH_HZ_COMICS': {'ors': [('Journalism', 'draft'),
                               ('Animation', 'Winsor McCay drew both; the comic book (1938) and manga came after the '
                                             'animated cartoon'),
                               ('Science Fiction', 'the comic book grew out of the pulp magazines; Siegel and Shuster '
                                                   'came from science-fiction fandom')]},
    'TECH_HZ_WORLD_HERITAGE': {'ors': [('Tourism', 'draft'), ('Urban Culture', 'the heritage of cities'),
                                       ('Airlines', 'mass air travel to the monuments')]},
    'TECH_HZ_HOME_AUTOMATION': {'ors': [('Communication Networks', 'draft'), ('Cloud Computing', 'the connected home'),
                                        ('Wearable Computers', 'everyday computing'),
                                        ('Streaming Media', 'the networked home media centre')]},
    'TECH_HZ_LANGUAGE_MODELS': {'prio': 3, 'ors': [('Machine Learning', 'draft'),
                                                   ('Affective Algorithms', 'learning systems that read people'),
                                                   ('Media Psychology', 'language and media'),
                                                   ('Streaming Media', 'the text and media of the web they learn '
                                                                       'from')]},
}
for _k, _v in _UPD4.items():
    OVR.setdefault(_k, {}).update(_v)
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
