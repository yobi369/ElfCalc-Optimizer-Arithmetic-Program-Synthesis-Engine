# scored_0728 bridge rewrite search

## Scope
Exact replay of the 255-instruction candidate for `scored_0728`. This is a local structural search, not a new score or leaderboard result.

## Verified bridge trace
The target pair is:
- A = `271288047493877041`, completed at instructions 73–74.
- B = `327437141067934491`, completed at instruction 75.
- B − A = `56149093574057450`.

The bridge is constructed as follows (1-based instruction numbers):
- 46: `292790 * 65600 = 19207024000`
- 59: `16383 + 19207024000 = 19207040383`
- 57: `242 * 8 = 1936`
- 62: `19207040383 * 1936 = 37184830181488`
- 63: `8 - 1 = 7`
- 64: `37184830181488 + 7 = 37184830181495`
- 65: `37184830181495 * 1510 = 56149093574057450`
- 73–74: construct A exactly
- 75: add bridge to A to produce B exactly.

## Search results
1. At the live-register frontier immediately before instruction 65, there are 41 distinct values. Exhaustive one-operation search over all unordered operand pairs (addition, multiplication, both subtraction orientations, and exact division orientations) found no alternative construction of the bridge. The only match is the existing `37184830181495 * 1510`.
2. The bridge factors as `2 * 5^2 * 151 * 159833 * 46529603`. Among the 41 live values, only trivial divisors (1, 2, 1510, and the pre-multiplication bridge factor) were available; neither 159833 nor 46529603 was live.
3. At the frontier immediately before instruction 46, there are 35 distinct live values. The only one-operation construction of `19207024000` is the existing `292790 * 65600`.
4. `65600` is already available as `65536 + 64`. `292790` is generated as `293814 - 1024`; an exact one-operation search at the preceding frontier found no alternate route.
5. The target pair can be algebraically reversed (`A = B - bridge`), but this does not remove the bridge dependency. No shorter reversed construction was established.

## Conclusion
No instruction reduction has been demonstrated. The current 130,974-instruction portfolio score remains unchanged. These bounded frontier searches rule out only simple one-operation rewrites at the tested points; they do not rule out multi-operation resynthesis, alternate scheduling, or replacing a larger dependency cone. The next useful search is a bounded multi-operation synthesis of the `292790` / `65600` inputs and the complete bridge cone, with exact VM replay and register-pressure checks.
