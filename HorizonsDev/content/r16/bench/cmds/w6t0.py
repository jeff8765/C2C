hookCost()
# dial: 2/8 to the sails so the flight is shortened while the fields come
for k in range(2):
    HzSunward.setDial(0, 2, 1)
do(hideGP)
do(tabTimed, "tab0_1920")
wait(3)
shot("tab0_1920", False)
do(tabClose)
say("hooked; %s; %s" % (recS(), ship15()))
