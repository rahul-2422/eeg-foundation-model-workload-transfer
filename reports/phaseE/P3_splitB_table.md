# P3 secondary split B: frozen-probe label efficiency (support = session 1 prefix, query = session 2)

**Access level: A2 for k > 0; A0 for k = 0.**

descriptive; secondary split; not a registered comparison

Constructs: C2 harmonized extreme, STEW to COG-BCI; C3 MATB graded, 3-class; D1 COG-BCI harmonized extreme. Mean per-subject ROC-AUC over 29 subjects, the three seeds averaged within each subject first. k = 0 is the population reference scored on the session 2 query. personal = the held-out subject's own support; exchanged = another subject's support; target-only = same objective centred on zero, same k samples. Source: `p3_wB.pkl`. Script: `scripts/pe_p3_splitB_table.py`.

| cell | model | init | k=0 | personal k=5 | personal k=10 | personal k=20 | exchanged k=5 | exchanged k=10 | exchanged k=20 | target-only k=5 | target-only k=10 | target-only k=20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C2 | LaBraM | pretrained | 0.675 | 0.688 | 0.663 | 0.669 | 0.622 | 0.632 | 0.620 | 0.632 | 0.617 | 0.634 |
| C2 | LaBraM | random-init | 0.660 | 0.659 | 0.663 | 0.651 | 0.645 | 0.646 | 0.643 | 0.603 | 0.624 | 0.615 |
| C2 | CBraMod | pretrained | 0.606 | 0.591 | 0.589 | 0.595 | 0.594 | 0.591 | 0.597 | 0.510 | 0.514 | 0.528 |
| C2 | CBraMod | random-init | 0.613 | 0.635 | 0.636 | 0.631 | 0.605 | 0.607 | 0.605 | 0.613 | 0.621 | 0.616 |
| C2 | BIOT | pretrained | 0.570 | 0.679 | 0.678 | 0.678 | 0.606 | 0.612 | 0.624 | 0.698 | 0.685 | 0.683 |
| C2 | BIOT | random-init | 0.623 | 0.651 | 0.655 | 0.672 | 0.589 | 0.568 | 0.588 | 0.667 | 0.676 | 0.693 |
| C2 | REVE | pretrained | 0.738 | 0.763 | 0.772 | 0.781 | 0.729 | 0.724 | 0.719 | 0.701 | 0.725 | 0.747 |
| C2 | REVE | random-init | 0.537 | 0.546 | 0.552 | 0.553 | 0.536 | 0.541 | 0.551 | 0.529 | 0.546 | 0.542 |
| C3 | LaBraM | pretrained | 0.660 | 0.612 | 0.611 | 0.618 | 0.584 | 0.573 | 0.574 | 0.549 | 0.563 | 0.586 |
| C3 | LaBraM | random-init | 0.592 | 0.589 | 0.590 | 0.590 | 0.555 | 0.554 | 0.549 | 0.561 | 0.572 | 0.577 |
| C3 | CBraMod | pretrained | 0.574 | 0.566 | 0.566 | 0.573 | 0.563 | 0.562 | 0.562 | 0.507 | 0.510 | 0.532 |
| C3 | CBraMod | random-init | 0.602 | 0.610 | 0.613 | 0.614 | 0.584 | 0.582 | 0.579 | 0.564 | 0.580 | 0.586 |
| C3 | BIOT | pretrained | 0.636 | 0.554 | 0.563 | 0.602 | 0.531 | 0.527 | 0.540 | 0.528 | 0.545 | 0.592 |
| C3 | BIOT | random-init | 0.618 | 0.599 | 0.594 | 0.617 | 0.545 | 0.541 | 0.549 | 0.575 | 0.576 | 0.607 |
| C3 | REVE | pretrained | 0.712 | 0.715 | 0.716 | 0.723 | 0.705 | 0.697 | 0.688 | 0.581 | 0.601 | 0.625 |
| C3 | REVE | random-init | 0.595 | 0.588 | 0.594 | 0.596 | 0.581 | 0.579 | 0.575 | 0.532 | 0.552 | 0.561 |
| D1 | LaBraM | pretrained | 0.726 | 0.713 | 0.688 | 0.683 | 0.666 | 0.660 | 0.645 | 0.636 | 0.617 | 0.626 |
| D1 | LaBraM | random-init | 0.664 | 0.663 | 0.666 | 0.657 | 0.644 | 0.651 | 0.650 | 0.610 | 0.633 | 0.626 |
| D1 | CBraMod | pretrained | 0.603 | 0.592 | 0.592 | 0.592 | 0.598 | 0.598 | 0.600 | 0.509 | 0.513 | 0.528 |
| D1 | CBraMod | random-init | 0.626 | 0.655 | 0.654 | 0.647 | 0.617 | 0.619 | 0.617 | 0.612 | 0.620 | 0.616 |
| D1 | BIOT | pretrained | 0.756 | 0.737 | 0.713 | 0.712 | 0.673 | 0.654 | 0.663 | 0.696 | 0.681 | 0.691 |
| D1 | BIOT | random-init | 0.751 | 0.725 | 0.726 | 0.726 | 0.655 | 0.645 | 0.650 | 0.666 | 0.674 | 0.688 |
| D1 | REVE | pretrained | 0.795 | 0.811 | 0.815 | 0.822 | 0.791 | 0.787 | 0.780 | 0.682 | 0.705 | 0.729 |
| D1 | REVE | random-init | 0.602 | 0.607 | 0.608 | 0.610 | 0.604 | 0.605 | 0.608 | 0.552 | 0.572 | 0.574 |

## Comparison with the primary split (T4 in `PRE_E3_tables.md`), descriptive only

Each split is read against its own k = 0 (split B scores session 2 and stops at k = 20; the primary split scores session 3 and goes to k = 50). **Personal adapters:** mostly the same pattern. The four largest rises are in the same arms (C2 pretrained BIOT, C2 random-init BIOT, C2 pretrained REVE, D1 pretrained REVE): at k = 20, +0.108, +0.049, +0.043, +0.027 in split B and +0.171, +0.086, +0.045, +0.034 in the primary split. Unlike the primary split, D1 pretrained BIOT and D1 pretrained LaBraM fall below k = 0 (-0.044, -0.043; primary +0.019, -0.006). **Exchanged adapter:** same direction. At k = 20 it is below k = 0 in 21 of 24 arms (primary 16), with the largest drops again in pretrained LaBraM (all cells) and in BIOT in C3 and D1 (0.055 to 0.101; primary 0.048 to 0.066); C2 pretrained BIOT stays above k = 0 in both. **Target-only at the largest k:** same pattern. It reaches the personal adapter only for BIOT in C2 (+0.005, +0.021; primary +0.003, +0.018) and is below it in the other 22 arms. For C2 pretrained REVE it is further behind (-0.035; primary -0.009).
