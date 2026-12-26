p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
rep=[("('Refining', 'draft'), ('Petrochemicals', 'oil as feedstock'),\n                                     ('Plastics', 'oil as feedstock')","('Refining', 'draft'), ('Plastics', 'oil as feedstock')"),
("('Psychology', 'draft'), ('Cognitive Science', 'the brain sciences')","('Psychology', 'draft'), ('Neural Networks', 'the McCulloch-Pitts neuron (1943) came from neurology')"),
("('Mass Transit', 'draft'), ('Suburbia', 'the streetcar suburb'),","('Mass Transit', 'draft'), ('New Urbanism', 'the streetcar suburb and transit-oriented planning'),"),
(", ('Espionage', 'intelligence')",""),
("('Exoplanet Discovery', 'draft'), ('Exo-Earth Imaging', 'direct imaging needs it')","('Exoplanet Discovery', 'draft')"),
("('Synthetic Sentience', 'draft'), ('Machine Ethics', 'alignment')","('Synthetic Sentience', 'draft')"),
]
for a,b in rep:
    assert a in s, a[:40]; s=s.replace(a,b)
s=s.replace("""        'tos': [('Exoplanet Discovery', 'draft')]},""","""        'tos': [('Exoplanet Discovery', 'draft')], 'dep_later': True},""")
open(p,'w',encoding='utf-8',newline='\n').write(s)
p='place_r8.py'
s=open(p,encoding='utf-8').read()
old="""            if not leaf and not dl and tos:"""
new="""            if not leaf and not dl and o.get('dep_later'):
                dl = []
            elif not leaf and not dl and tos:"""
assert old in s; s=s.replace(old,new)
old="""            if not leaf and not dl:
                continue
            for y in tw.ROWS:"""
new="""            if not leaf and not dl and not o.get('dep_later'):
                continue
            for y in tw.ROWS:"""
assert old in s; s=s.replace(old,new)
old="""        if not leaf and not [s for s, f, r in to if s in self.mand or s in self.placed]:"""
new="""        if not leaf and not o.get('dep_later') and not [s for s, f, r in to if s in self.mand or s in self.placed]:"""
assert old in s; s=s.replace(old,new)
open(p,'w',encoding='utf-8',newline='\n').write(s)
p='explore_r8.py'
s=open(p,encoding='utf-8').read()
s=s.replace("""        print('   ' + '; '.join('%s[%d] %s' % (pl.nm(b), pl.xof(b), ' '.join(c[:4])) for b, c in
                                sorted(src.items(), key=lambda kv: pl.xof(kv[0]))))""","""        print('   ' + '; '.join('%s[%d]' % (pl.nm(b), pl.xof(b)) for b, c in
                                sorted(src.items(), key=lambda kv: pl.xof(kv[0])) if pl.xof(b) >= lo(pl, d)))""")
s=s.replace("""def main(argv):""","""def lo(pl, d):
    p = pl.res(d['from'])
    return (pl.xof(p) - 6) if p else 0


def main(argv):""")
open(p,'w',encoding='utf-8',newline='\n').write(s)
