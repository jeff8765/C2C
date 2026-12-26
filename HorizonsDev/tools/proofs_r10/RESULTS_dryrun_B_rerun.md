| proof | result | detail |
|---|---|---|
| S0 the sandbox is the round-9 state | PASS | 4865 of 4865 files identical |
| B1 install killed right after the DLL switch; remove round 10 = round-9 state | PASS | kill exit 9 (DLL then rebuilt8-rc1); check exit 1; remove exit 0; 4865 of 4865 files identical; DLL now rebuilt7g |
| B2 install killed after 10 files; install again completes | PASS | kill exit 9; check exit 1; install again exit 0 |
| B3 removal killed after 3 files; remove again = round-9 state | PASS | kill exit 9; check exit 0; remove again exit 0; 4865 of 4865 files identical |
| B4 removal killed just before the DLL goes back; remove again = round-9 state | PASS | kill exit 9 (DLL then rebuilt8-rc1); remove again exit 0; 4865 of 4865 files identical; DLL now rebuilt7g |
