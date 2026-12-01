# scored_0728 depth-2 resynthesis results

## Scope and baseline
This search uses the exact 255-instruction `scored_0728` candidate and the register snapshots from its exact replay. It explores expressions of the form: one operation on two values live at a chosen frontier, followed by one operation combining that intermediate with another live value. Operations tested: addition, multiplication, both subtraction orientations, and exact integer division orientations. Values exceeding the puzzle limit were excluded.

No candidate was accepted without full VM replay. This report records search findings only; it does not claim a score improvement.

## Search A: reconstruct 292,790
At the frontier before instruction 44, 34 distinct values were live. No one-operation construction of 292,790 was found. The depth-2 search found five expression shapes, including:
- `(65536 + 228278) - 1024` — the existing construction.
- `(65536 - 1024) + 228278` — a reordered two-operation equivalent.
- Variants using subtraction to form signed intermediates and then adding/subtracting the other operand.

All valid routes require two operations. No instruction saving was found.

## Search B: reconstruct 19,207,024,000
At the frontier before instruction 46, 35 distinct values were live. The direct search found the existing one-operation route:
- `292790 * 65600`.

The depth-2 search found seven expression shapes, but all were identity/reassociation variants of the existing product, e.g. `(292790 * 65600) * 1`, or `(64 + 65536) * 292790`. None uses fewer than the existing two instructions needed to form 292,790 and then multiply by 65,600.

## Search C: reconstruct the 56,149,093,574,057,450 bridge
At the frontier immediately before instruction 65, 41 distinct values were live. The depth-2 search found ten expression shapes. Every result either:
- reused the already-available `37184830181495` and multiplied by 1510, or
- used an identity/reassociation around the same multiplication, or
- formed an equivalent factor by a two-operation subtraction then multiplied by 1510.

No genuine shorter bridge construction was found.

## Conclusion
The bounded depth-2 search did not reduce this puzzle. The 130,974-instruction portfolio total remains unchanged. The tested search space is not exhaustive: it does not cover depth-3+ synthesis, alternative schedules, or joint resynthesis of the entire dependency cone with register-pressure-aware instruction scheduling.

## Next experiment
Move the synthesis frontier earlier than instruction 44 and search for a replacement of the full `292790 -> 19207024000 -> 37184830181488 -> 37184830181495 -> bridge` cone, using bounded depth-3/4 expression search with canonicalization, value-limit pruning, and exact VM replay.
