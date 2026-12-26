p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
# ---- sixth pass -------------------------------------------------------------------------------------------------
_UPD6 = {
    'TECH_HZ_SPECTROSCOPY': {'prio': 0, 'ors': [('Chemistry', 'draft'),
                                                ('Gas Lighting', 'draft: Bunsen\\'s gas burner gave the clean flame of '
                                                                 'flame spectroscopy'),
                                                ('Incandescent Lighting', 'light sources and their spectra'),
                                                ('X-Rays', 'the physics of radiation')]},
    'TECH_HZ_HEAVY_CHEMICALS': {'prio': 1, 'ors': [('Chemistry', 'draft'),
                                                   ('Gas Lighting', 'coal gas works and their by-products'),
                                                   ('Synthetic Dyes', 'the dye works were the first big chemical firms'),
                                                   ('Organic Chemistry', 'industrial chemistry')]},
    'TECH_HZ_COMICS': {'prio': 23},
    'TECH_HZ_E_GOVERNMENT': {'ors': [('Communication Networks', 'draft'), ('Online Community', 'citizens online'),
                                     ('Cloud Computing', 'state registers in data centres'),
                                     ('Open Knowledge', 'open government data')]},
}
for _k, _v in _UPD6.items():
    OVR.setdefault(_k, {}).update(_v)
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
