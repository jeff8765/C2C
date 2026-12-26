import struct, sys, glob, os
for p in sorted(glob.glob(os.path.join(sys.argv[1], '*.dds'))):
    d = open(p, 'rb').read(128)
    h, w = struct.unpack('<II', d[12:20])
    mips = struct.unpack('<I', d[28:32])[0]
    pf_flags = struct.unpack('<I', d[80:84])[0]
    fourcc = d[84:88]
    bits = struct.unpack('<I', d[88:92])[0]
    amask = struct.unpack('<I', d[104:108])[0]
    print('%-60s %4dx%-4d mips=%d flags=%#x fourcc=%r bits=%d amask=%#x size=%d' % (os.path.basename(p), w, h, mips, pf_flags, fourcc, bits, amask, os.path.getsize(p)))
