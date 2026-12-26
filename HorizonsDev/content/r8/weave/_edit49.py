p='place_r8_ovr.py'
s=open(p,encoding='utf-8-sig').read()
s+='''
# ---- repair pass (2026-11-15): sources must be TRUE predecessors (coordinator) -----------------------------------
_REP = {
    'TECH_HZ_HOME_APPLIANCES': [('Alternating Current', 'draft'), ('Electricity', 'draft')],
    'TECH_HZ_MODERN_POLICING': [('Industrial Lifestyle', 'draft'),
                                ('Telegraph', 'the police telegraph linked the station houses (Boston 1852, London 1867)')],
    'TECH_HZ_OIL_DRILLING': [('Steam Power', 'draft'), ('Geology', 'draft'),
                             ('Machine Tools', 'the drilling rig: cable tools, casing and the steam engine came from the '
                                               'machine shops')],
    'TECH_HZ_ETHOLOGY': [('Atomic Lifestyle', 'draft'), ('Ecology', 'animal ecology and the study of behaviour grew '
                                                                    'together (Elton 1927, Lorenz, Tinbergen)')],
    'TECH_HZ_ATMOSPHERIC_CHEMISTRY': [('Physical Chemistry', 'draft'),
                                      ('Long-Range Forecasting', 'the meteorological network that measured the air')],
    'TECH_HZ_PERIODIC_LAW': [('Research Universities', 'draft'), ('Chemistry', 'draft'),
                             ('Spectroscopy', 'Bunsen and Kirchhoff\\'s spectroscopic elements (1860-61) were among those '
                                              'Mendeleev ordered')],
    'TECH_HZ_VARIETY_THEATRE': [('Gas Lighting', 'draft'), ('Incandescent Lighting', 'the lit stage of the music hall')],
    'TECH_HZ_SPIRITISM': [('Pedagogy', 'draft'), ('Journalism', 'draft: the Revue Spirite (1858)')],
}
for _k, _v in _REP.items():
    OVR.setdefault(_k, {})['ors'] = _v
    OVR[_k]['prio'] = -1
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
