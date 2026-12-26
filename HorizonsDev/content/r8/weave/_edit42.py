p='place_r8.py'
s=open(p,encoding='utf-8').read()
old="""        self.mand = set(t for t in self.after if (cap >> self.idx[t]) & 1)"""
new="""        self.mand = set(t for t in self.after if (cap >> self.idx[t]) & 1) | set([tw.CAPSTONE])"""
assert old in s; s=s.replace(old,new)
open(p,'w',encoding='utf-8',newline='\n').write(s)
p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
# ---- part 2b (the destinies) ----------------------------------------------------------------------------------
_UPD2B = {
    'TECH_HZ_VERIFICATION_REGIMES': {'drop_to': ['Perpetual Peace (R8)'], 'dep_later': True,
                                     'dev': 'Perpetual Peace (round 8) takes it as an AND (declared on its side)'},
    'TECH_HZ_PERPETUAL_PEACE': {'and_extra': ['Verification Regimes']},
    'TECH_HZ_WEIGHTED_REPRESENTATION': {'tos': [('Precision Social Engineering', 'voting rules for a population of '
                                                                                 'many worlds'),
                                                ('Cultural Evolution', 'cohesion across worlds')],
                                        'dev': 'Colony Governance is optional for Kardashev Ascension (a dependent there '
                                               'would not weave it in, a prerequisite there would make it mandatory)'},
    'TECH_HZ_STELLAR_COMMONS': {'ors': [('Statites', 'draft'), ('Cosmic Perspective', 'the Sun as a shared inheritance')],
                                'tos': [('Astroengineering', 'draft')],
                                'dev': 'Colony Governance dropped: it is optional for Kardashev Ascension'},
    'TECH_HZ_SWARM_ORCHESTRATION': {'ors': [('Statites', 'draft'), ('Star Lifting', 'the swarm and the star it works'),
                                            ('Launch Loops', 'the lift capacity that builds the swarm')],
                                    'tos': [('Astroengineering', 'draft')]},
    'TECH_HZ_ANCESTRAL_RECONSTRUCTION': {'tos': [('Posthumanism', 'the reconstructed past joins the post-human present'),
                                                 ('Adaptive Radiation', 'the long view of descent')]},
    'TECH_HZ_ECOPOIESIS': {'prio': 1},
    'TECH_HZ_HABITAT_BIOSECURITY': {'prio': 2},
}
for _k, _v in _UPD2B.items():
    OVR.setdefault(_k, {}).update(_v)
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
