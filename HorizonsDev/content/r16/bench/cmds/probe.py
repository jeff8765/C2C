def camAt(tag):
    try:
        cam = CyCamera()
        p = cam.GetLookAt()
        say("CAM %s lookat %d %d" % (tag, int(p.x), int(p.y)))
    except:
        say("CAM %s ERR %s; methods %s" % (tag, traceback.format_exc().split("\n")[-2], [m for m in dir(CyCamera()) if m.find('Look') >= 0 or m.find('Get') == 0][:20]))


do(dbg, True)
for x in (140, 158, 170, 186):
    look(x, 82, 0.45)
    wait(4)
    do(camAt, "x%d" % x)
    shot("t2_x%d_dbg" % x, False)
do(dbg, False)
