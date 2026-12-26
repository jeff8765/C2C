import re, sys
SKIP = {"Description","Civilopedia","Strategy","Help","ArtDefineTag","MovieDefineTag","Advisor","fVisibilityPriority","ConstructSound","iCostSizeModifier","iCostCountModifier","iCostMaterialsModifier","iCostComplexityModifier","FlavorType","iFlavor"}
t = open(sys.argv[1], encoding="utf-8").read()
t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
tagname = sys.argv[2] if len(sys.argv) > 2 else "BuildingInfo"
for m in re.finditer(r"<%s>(.*?)</%s>" % (tagname, tagname), t, re.S):
    b = m.group(1)
    typ = re.search(r"<Type>(.*?)</Type>", b).group(1)
    out = ["%s=%s" % (tm.group(1), tm.group(2).strip()) for tm in re.finditer(r"<(\w+)>([^<]*)</\1>", b) if tm.group(1) not in SKIP and tm.group(1) != "Type"]
    print(typ); print("   " + " ".join(out))
