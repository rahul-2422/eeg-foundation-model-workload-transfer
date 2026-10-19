### E0.2 REVE attention-pooling unit test
query equals released cls_query_token: True; two passes identical (max diff 0.0): True; differs from mean pooling: True; CPU vs GPU rel diff 1.0e-06 (< 1e-3): True; equals braindecode _attention_pooling: True
**PASS**
### E0.4 A1 methods on synthetic data
EA gives identity mean covariance: True; re-centering gives identity Riemannian mean: True; one-class units are rejected by EA and re-centering: True; all-class unit accepted: True; CORAL zero for identical covariances and positive otherwise: True; DANN reversal flips and scales the gradient by -lambda: True
**PASS**

E0 summary: {'2': True, '4': True}