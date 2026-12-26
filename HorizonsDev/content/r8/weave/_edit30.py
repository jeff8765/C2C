p='place_r8.py'
s=open(p,encoding='utf-8').read()
old="""NEW_COLS = [
"""
new="""NEW_COLS = [
    (40, 'CLASSICAL: room at the end of the era (the edge into Medieval is crossed by one arrow)'),
    (60, 'RENAISSANCE: room at the end of the era (the edge into Industrial is crossed by one arrow)'),
    (70, 'INDUSTRIAL: fourth column at the end of the era'),
    (85, 'ATOMIC: third column at the end of the era'),
    (98, 'INFORMATION: room at the end of the era (the edge into Nanotech is crossed by three arrows)'),
    (109, 'NANOTECH: second column at the end of the era'),
"""
assert old in s; s=s.replace(old,new,1)
old="""                score += 8 * (len(deps) - len([dd for dd in dl if dd in deps])) + (12 if fb else 0)"""
new="""                score += 8 * (len(deps) - len([dd for dd in dl if dd in deps])) + (12 if fb else 0)
                # fill round 8's own columns (an inserted column must hold at least three techs)
                if x in self.r8cols:
                    score -= COLUMN_FILL_BONUS"""
assert old in s; s=s.replace(old,new,1)
old="""        self.maxx = max(a.x for a in self.after.values() if not a.disabled)"""
new="""        self.maxx = max(a.x for a in self.after.values() if not a.disabled)
        self.r8cols = set(x for a, k, m, x in self.cols.ins if k > self.fr.get(a, 0))"""
assert old in s; s=s.replace(old,new,1)
s=s.replace("BRIDGE_DEPTHS = ((1, 20), (2, 26), (3, 34))","BRIDGE_DEPTHS = ((1, 20), (2, 26), (3, 34))\nCOLUMN_FILL_BONUS = 8")
open(p,'w',encoding='utf-8',newline='\n').write(s)
