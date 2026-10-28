# E3 cost projection (auto, 2026-10-28 03:27:36)

Expected total F5 by the item 17 formula: 97.1 GPU-h (trigger 100). Measured so far: 94.33 worker-hours over 2480 groups.

| block | groups | measured h | expected h | ratio |
|---|---|---|---|---|
| biot:pre | 310/310 | 4.20 | 4.10 | 1.02 |
| biot:rand | 310/310 | 4.23 | 4.10 | 1.03 |
| cbramod:pre | 310/310 | 13.25 | 14.71 | 0.90 |
| cbramod:rand | 310/310 | 13.37 | 14.81 | 0.90 |
| labram:pre | 310/310 | 7.07 | 6.84 | 1.03 |
| labram:rand | 310/310 | 6.93 | 6.84 | 1.01 |
| reve:pre | 310/310 | 22.33 | 22.79 | 0.98 |
| reve:rand | 310/310 | 22.94 | 22.79 | 1.01 |

Indicative projection (all completed groups, ratio 0.973): **94.4 GPU-h**.
Formal projection from 8 complete block(s) (ratio 0.973): **94.4 GPU-h** against the 100 GPU-h trigger.

F6: 3480 subject records; complete (model, init, seed) triples: 40.
F6 projection from biot:pre seed 0 (0.23 h, weights by pilot LoRA ms/step): **22.2 GPU-h** against the 40 GPU-h budget (k grid now: 5,10,20,50).
