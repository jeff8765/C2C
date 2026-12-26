# validate_r8 over every staged round-8 batch

Written by `tools\validate_all_r8.py` on 2026-11-15 17:02. Tool errors (crashes): 0. Rule list: `VALIDATOR_R8.md`.

| batch | files | errors | warnings | remaining errors: whose fault |
|---|---|---|---|---|
| CA | 2 | 0 | 0 |  |
| CB | 2 | 0 | 0 |  |
| CS | 2 | 0 | 0 |  |
| CT | 2 | 0 | 0 |  |
| CI | 2 | 0 | 1 |  |
| CL | 2 | 0 | 0 |  |
| CF | 2 | 0 | 0 |  |
| CM | 2 | 0 | 1 |  |
| CW | 2 | 0 | 2 |  |
| CV | 2 | 0 | 0 |  |
| CD | 2 | 0 | 0 |  |
| CH | 2 | 0 | 1 |  |
| CR | 2 | 0 | 2 |  |
| CU | 2 | 0 | 1 |  |
| CP | 2 | 0 | 0 |  |
| CZ | 2 | 0 | 1 |  |
| CG | 2 | 0 | 1 |  |
| CC | 2 | 0 | 0 |  |
| CO | 2 | 0 | 0 |  |
| CN | 2 | 0 | 0 |  |
| DS | 8 | 0 | 0 |  |
| DV | 9 | 0 | 0 |  |
| DG | 6 | 0 | 0 |  |
| DC | 8 | 0 | 0 |  |
| DK | 6 | 0 | 0 |  |
| DF | 4 | 0 | 0 |  |
| DA | 6 | 0 | 2 |  |
| VP | 3 | 0 | 7 |  |
| VA | 2 | 0 | 1 |  |
| VB | 2 | 0 | 1 |  |
| ZD | 3 | 0 | 0 |  |
| ZE | 3 | 0 | 0 |  |
| ZF | 3 | 0 | 0 |  |
| ZG | 3 | 0 | 1 |  |
| MA | 4 | 0 | 0 |  |
| MB | 4 | 0 | 0 |  |
| MC | 4 | 0 | 0 |  |
| MD | 4 | 0 | 0 |  |
| MS | 4 | 0 | 0 |  |
| MU | 3 | 0 | 0 |  |
| NS | 5 | 0 | 0 |  |
| NT | 3 | 0 | 21 |  |
| NV | 3 | 0 | 0 |  |
| FA | 6 | 0 | 0 |  |
| FB | 6 | 0 | 0 |  |
| FC | 6 | 0 | 0 |  |
| YP | 3 | 0 | 12 |  |
| YS | 2 | 0 | 1 |  |
| YE | 2 | 0 | 0 |  |
| WA | 6 | 0 | 0 |  |
| WC | 7 | 0 | 0 |  |
| WI | 7 | 0 | 3 |  |
| WT | 6 | 0 | 0 |  |
| JA | 2 | 0 | 0 |  |
| XA | 2 | 0 | 0 |  |
| KY | 4 | 0 | 0 |  |

Errors in full (first 3 per batch):


DC re-run 17:10 after the fix to the movie-define exception (the taken define lives in the installed Horizons folder): 0 errors, 0 warnings. Since 17:00 the validator judges against the game WITHOUT Assets\Modules\Horizons (HZ_EXCLUDE=Horizons is its default).
