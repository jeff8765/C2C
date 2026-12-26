"""Keep the PC from sleeping while this process lives (argument: minutes)."""
import ctypes, sys, time
ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
time.sleep(60 * float(sys.argv[1]) if len(sys.argv) > 1 else 1800)
ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS)
