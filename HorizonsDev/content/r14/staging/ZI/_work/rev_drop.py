# reviewer helper (r14-rev-f): comment out whole B(...) entries of a generator by key, keeping a marker line.
#   python rev_drop.py gen_zi.py HZ_BRONZE_MIRROR_FOUNDRY HZ_WAKALA HZ_FABRI_HALL
import io, re, sys

path, keys = sys.argv[1], sys.argv[2:]
src = io.open(path, encoding='ascii').read().split('\n')
out, i = [], 0
while i < len(src):
    line = src[i]
    m = re.match(r"B\(key='([A-Z0-9_]+)'", line)
    if m and m.group(1) in keys:
        j = i
        while not src[j].rstrip().endswith("')"):
            j += 1
        # entry ends at the line closing the icon string with "')"
        out.append('# %s dropped by the reviewer (DROPPED above, review_ZI.md)' % m.group(1))
        i = j + 1
        continue
    out.append(line)
    i += 1
io.open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(out))
print('done')
