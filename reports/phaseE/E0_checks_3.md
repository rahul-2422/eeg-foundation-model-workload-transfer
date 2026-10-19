### E0.3 EEGNet smoke test with negative control (D2: STEW rest vs SIMKAP, LOSO, 100-epoch cap, lr 1e-3, 30 epochs)
EEGNet trainable parameters: 1330 (Mubaroq's 3.8k net is not matched; no attempt to match)
true-label mean AUC 0.876 (74 s)
balanced-flip control (5 repetitions): [0.569, 0.503, 0.451, 0.494, 0.499], mean 0.503
pass criteria: true AUC >= 0.70 and |control mean - 0.5| <= 0.05: **PASS**

E0 summary: {'3': np.True_}