import json, os, io
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
R = json.load(io.open(os.path.join(S, "tools", "hz_refs.json"), encoding='utf-8'))
P = R['kinds']['BuildingInfo']['paths']
out = io.open(os.path.join(S, "staging", "HT", "work", "paths.txt"), 'w', encoding='utf-8')
for k in sorted(P):
    out.write('%6d  %s\n' % (P[k], k))
out.close()
print(len(P))
