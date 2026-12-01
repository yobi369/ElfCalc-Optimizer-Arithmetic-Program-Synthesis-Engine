# Live target-difference bridge trace: scored_0762

**Date:** 2026-12-01  
**Candidate:** 130,974 mixed-source portfolio  
**Puzzle:** scored_0762  
**Puzzle data SHA-256:** `b0c70d849eca078a0e1cf9a4f7b47fd40b7435663f6f84de6725f84724500428`  
**Candidate CSV SHA-256:** `90f68edb0ebef9c7f2c1839dbc0935cabc13066c60f3de989e0320d49b5d2f36`

## Finding

The target difference first reported at instruction 205 is a live dependency, not dead arithmetic.

`694185342751194814 - 633642967460268532 = 60542375290926282`

The candidate constructs that difference at instruction 205, then consumes it at instruction 254:

`694185342751194814 - 60542375290926282 = 633642967460268532`

Thus the bridge is built 49 instruction positions before its use. It is part of the exact dependency path for the second target.

## Bridge construction tail

| Instruction | Operation | Result |
|---:|---|---:|
| 201 | 51,851,025 − 184,802 | 51,666,223 |
| 202 | 51,666,223 × 3,406 | 176,604,591,150 |
| 203 | 176,604,591,150 − 13,833,680 | 176,590,757,470 |
| 204 | 176,590,757,470 × 342,840 | 60,542,375,291,014,800 |
| 205 | 60,542,375,291,014,800 − 88,518 | 60,542,375,290,926,282 |

Instruction 254 consumes the result of instruction 205 to produce the target exactly.

## Optimization implications

1. The five-instruction tail (201–205) is a concrete local optimization target.
2. A valid replacement must preserve the exact bridge value, remain within the value limit, and respect the 48-register machine.
3. Moving the bridge later is not automatically cheaper: the target at instruction 253 must exist before instruction 254 can consume the bridge.
4. Replacing the bridge with a direct subtraction of the two targets is circular in the current ordering because the second target is the output of instruction 254.
5. The next search should look for a shorter exact construction of the bridge from values available before instruction 254, and for a different construction/order of the two target outputs.

## Status

This is a verified dependency-trace finding, not a score improvement. The 273-instruction puzzle program and 130,974-instruction portfolio are unchanged. No official leaderboard score is claimed.
