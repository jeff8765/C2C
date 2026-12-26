p='place_r8.py'
s=open(p,encoding='utf-8').read()
old="""            if not leaf and not dl and deps and not tos:"""
new="""            if not leaf and not dl and deps and not tos and not o.get('dep_later'):"""
assert old in s; s=s.replace(old,new)
open(p,'w',encoding='utf-8',newline='\n').write(s)
