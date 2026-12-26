import re, sys
sys.path.insert(0, r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/content/r8/research/r8-res-endgame")
from cgrep import load, MOD
t = load(MOD + "/XML/GameInfo/CIV4VoteInfo.xml")
for m in re.finditer(r"<VoteInfo>(.*?)</VoteInfo>", t, re.S):
    b = m.group(1)
    typ = re.search(r"<Type>(.*?)</Type>", b).group(1)
    tags = []
    for tm in re.finditer(r"<(\w+)>([^<]*)</\1>", b):
        k, v = tm.group(1), tm.group(2).strip()
        if k in ('Type', 'Description', 'Help'):
            continue
        if v in ('0', '', 'NONE'):
            continue
        tags.append("%s=%s" % (k, v))
    srcs = re.findall(r"<VoteSourceType>(.*?)</VoteSourceType>.*?<bVoteSource>(\d)</bVoteSource>", b, re.S)
    print(typ, "|", ", ".join(t for t in tags if not t.startswith('VoteSourceType') and not t.startswith('bVoteSource')), "| src:", ",".join(s for s, f in srcs if f == '1'))
