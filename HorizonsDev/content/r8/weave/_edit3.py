p='place_r8.py'
s=open(p,encoding='utf-8').read()
s=s.replace("for depth, pen in ((1, 20), (2, 26), (3, 34)):","for depth, pen in BRIDGE_DEPTHS:")
s=s.replace("and self.builds_on(s, d0)]","and self.builds_on(s, d0, DEP_DEPTH)]")
s=s.replace("""OVR = {}
""","""OVR = {}
BRIDGE_DEPTHS = ((1, 20),)
DEP_DEPTH = 1
try:
    from place_r8_ovr import OVR  # noqa: F401,E402  (the hand decisions, kept apart)
except ImportError:
    pass
""")
open(p,'w',encoding='utf-8',newline='\n').write(s)
