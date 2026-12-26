import io, json, sys
R = json.load(io.open('C:/Users/jeffr/Downloads/Caveman2Cosmos/HorizonsDev/content/r16/tools/hz_refs_r16.json', encoding='utf-8'))
print(list(R.keys()))
for k, v in R.items():
    if isinstance(v, dict):
        kk = list(v.keys())[:2]
        print(k, len(v), [(x, v[x]) for x in kk][:2] if kk else '')
    else:
        print(k, type(v), str(v)[:200])
