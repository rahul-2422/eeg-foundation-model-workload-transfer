# A1 - Direct reproduction of Hinss et al. 2023's technical validation

Comparing sign and significance only (Hinss et al. use a GLM with t(256); this project uses Wilcoxon signed-rank across 29 subjects - different statistics, not compared numerically).

## Band: theta (4-8 Hz)

### Cluster: frontal
- MATB medium minus easy (n=29): diff=+12.18, p_raw=0.0000, p_fdr=0.0000 ***
- MATB difficult minus easy (n=29): diff=+15.85, p_raw=0.0000, p_fdr=0.0000 ***
- n-back 1-back minus 0-back (n=29): diff=-3.084, p_raw=0.4169, p_fdr=0.4811
- n-back 2-back minus 1-back (n=29): diff=+4.348, p_raw=0.0028, p_fdr=0.0064 ***
- n-back 2-back minus 0-back (n=29): diff=+1.264, p_raw=0.0877, p_fdr=0.1548

### Cluster: central (missing from montage: Cz)
- MATB medium minus easy (n=29): diff=+17.66, p_raw=0.0000, p_fdr=0.0000 ***
- MATB difficult minus easy (n=29): diff=+22.64, p_raw=0.0000, p_fdr=0.0000 ***
- n-back 1-back minus 0-back (n=29): diff=-4.631, p_raw=0.3467, p_fdr=0.4522
- n-back 2-back minus 1-back (n=29): diff=+6.292, p_raw=0.0052, p_fdr=0.0111 ***
- n-back 2-back minus 0-back (n=29): diff=+1.66, p_raw=0.1689, p_fdr=0.2743

### Cluster: parieto_occipital
- MATB medium minus easy (n=29): diff=+21.28, p_raw=0.0000, p_fdr=0.0000 ***
- MATB difficult minus easy (n=29): diff=+26.98, p_raw=0.0000, p_fdr=0.0000 ***
- n-back 1-back minus 0-back (n=29): diff=-5.002, p_raw=0.3927, p_fdr=0.4811
- n-back 2-back minus 1-back (n=29): diff=+6.939, p_raw=0.0086, p_fdr=0.0172 ***
- n-back 2-back minus 0-back (n=29): diff=+1.937, p_raw=0.1828, p_fdr=0.2743

## Band: alpha (8-13 Hz)

### Cluster: frontal
- MATB medium minus easy (n=29): diff=+2.058, p_raw=0.0000, p_fdr=0.0000 ***
- MATB difficult minus easy (n=29): diff=+2.794, p_raw=0.0000, p_fdr=0.0000 ***
- n-back 1-back minus 0-back (n=29): diff=-0.0882, p_raw=0.7332, p_fdr=0.7819
- n-back 2-back minus 1-back (n=29): diff=+0.07831, p_raw=0.4047, p_fdr=0.4811
- n-back 2-back minus 0-back (n=29): diff=-0.009886, p_raw=0.5793, p_fdr=0.6436

### Cluster: central (missing from montage: Cz)
- MATB medium minus easy (n=29): diff=+2.845, p_raw=0.0000, p_fdr=0.0000 ***
- MATB difficult minus easy (n=29): diff=+3.827, p_raw=0.0000, p_fdr=0.0000 ***
- n-back 1-back minus 0-back (n=29): diff=-0.1935, p_raw=0.7819, p_fdr=0.7819
- n-back 2-back minus 1-back (n=29): diff=-0.3362, p_raw=0.2383, p_fdr=0.3369
- n-back 2-back minus 0-back (n=29): diff=-0.5297, p_raw=0.2470, p_fdr=0.3369

### Cluster: parieto_occipital
- MATB medium minus easy (n=29): diff=+3.572, p_raw=0.0000, p_fdr=0.0000 ***
- MATB difficult minus easy (n=29): diff=+5.029, p_raw=0.0000, p_fdr=0.0000 ***
- n-back 1-back minus 0-back (n=29): diff=-0.2061, p_raw=0.7819, p_fdr=0.7819
- n-back 2-back minus 1-back (n=29): diff=-0.6341, p_raw=0.0274, p_fdr=0.0514
- n-back 2-back minus 0-back (n=29): diff=-0.8403, p_raw=0.1757, p_fdr=0.2743

## Comparison against Hinss et al.'s reported results

Hinss et al. report (their exact comparisons, GLM t(256)):
- MATB theta, easy minus medium: frontal t=-4.35, posterior t=-5.74 (both significant, theta HIGHER in medium/difficult than easy)
- MATB theta, easy minus difficult: frontal t=-3.54, posterior t=-6.18 (both significant)
- MATB alpha, easy minus difficult, posterior only: t=-3.45 (significant, alpha HIGHER in difficult than easy - opposite of the textbook direction, as they themselves note)
- n-back: no significant difficulty effect on theta or alpha in any cluster

## Findings relative to Hinss et al.

**MATB theta: matches in sign and significance, all three clusters.** Easy-vs-medium and
easy-vs-difficult both significant and correctly signed (theta up with difficulty) in frontal,
central, and parieto-occipital. Hinss et al. only report frontal and posterior (no central result
stated), so central is an extension, not a discrepancy.

**MATB alpha: matches Hinss et al. in sign, but is significant in a wider set of clusters than
they report.** Hinss et al. state the alpha difficulty effect (higher in difficult, non-textbook
direction) only in their posterior cluster. This reproduction finds it significant, same direction,
in **all three clusters** - frontal (p_fdr<0.0001), central (p_fdr<0.0001), and
parieto-occipital (p_fdr<0.0001). This sharpens B8's "whole-scalp extent" finding: it is not just
an artifact of checking all 62 channels broadly - even restricted to Hinss et al.'s own 3
clusters, the effect's reach exceeds what they report. Still unexplained (B8 resulting action 4
diagnostics - aperiodic/broadband offset, relative vs. absolute power, EMG, session - remain the
live candidates).

**n-back: the specific contrast used in A1 (2-back minus 0-back) is null, matching Hinss et al. -
but a new, more granular result complicates "no effect" as a blanket statement.** 2-back minus
1-back theta is **significant in all three clusters** (frontal p_fdr=0.0064, central p_fdr=0.0111,
parieto-occipital p_fdr=0.0172), and 2-back minus 1-back alpha at parieto-occipital is borderline
(p_fdr=0.0514, correctly signed - decrease). 1-back minus 0-back is null everywhere, in both
bands. So theta does respond to n-back difficulty, but non-monotonically: little or no change from
0-back to 1-back, then a real jump from 1-back to 2-back - a pattern an omnibus "no difficulty
effect" test (or a 0-vs-2 contrast alone) can miss if it's tested as a linear trend across all
three levels, or if 0-back's own level behaves atypically (0-back still requires continuous
target-monitoring and a motor response every trial, which may not fit a simple "lowest load"
prediction). This does not contradict Hinss et al.'s own statement (plausibly from an omnibus
test across levels, not this pairwise breakdown) and does not reopen B8's conclusion that the
n-back null is not a front-end defect, but it is new information worth carrying forward: a 1-vs-2
contrast carries more n-back signal than 0-vs-2, which matters for A4's baseline re-run and any
future n-back-focused calibration work.
