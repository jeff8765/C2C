cap = capital()
iP = GC.getInfoTypeForString("PROCESS_RESEARCH")
cap.clearOrderQueue()
cap.pushOrder(OrderTypes.ORDER_MAINTAIN, iP, -1, False, False, False, True)
say("ORDER: process %d queue %d" % (iP, cap.getOrderQueueLength()))
ST['xres'] = 1920
HzSunward.D.FEATURES_PER_TURN = 20
autoplay(9)

