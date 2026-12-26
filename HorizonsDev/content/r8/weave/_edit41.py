p='techweave.py'
s=open(p,encoding='utf-8').read()
old="""        rows.append({'after_old_col': a, 'x_new': x, 'era': ERA_LABEL.get(cols.era_of(x), cols.era_of(x)),
                     'n_techs': percol[x], 'cost': cost, 'cost_col': cc, 'note': note})"""
new="""        rows.append({'after_old_col': a, 'x_new': x, 'era': ERA_LABEL.get(cols.era_of(x), cols.era_of(x)),
                     'n_techs': percol[x], 'cost': cost, 'cost_col': cc, 'note': note,
                     'round': 7 if k <= cols.frozen.get(a, 0) else 8})"""
assert old in s; s=s.replace(old,new)
open(p,'w',encoding='utf-8',newline='\n').write(s)
