p='regress_r7.py'
s=open(p,encoding='utf-8').read()
s=s.replace("""    cut = '\\n'.join('\\t'.join(l.split('\\t')[:-1]) if l else l for l in raw8)
    rounds = set(l.split('\\t')[-1] for l in raw8[1:] if l)
    okp = head[-1] == 'round' and rounds == {'7'} and""","""    cut = '\\n'.join('\\t'.join(l.split('\\t')[:12]) if l else l for l in raw8)
    rounds = set(l.split('\\t')[12] for l in raw8[1:] if l)
    okp = head[12:] == ['round', 'leaf'] and rounds == {'7'} and""")
s=s.replace("'TECH_PLAN_R8.tsv without its last column `round`'","'TECH_PLAN_R8.tsv without its columns `round` `leaf`'")
open(p,'w',encoding='utf-8',newline='\n').write(s)
