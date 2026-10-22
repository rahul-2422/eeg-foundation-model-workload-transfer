# Unit test for the fine-tuning wrappers (item "pilot bug"): one forward + backward pass per model, for LoRA and full fine-tuning, plus a per-layer check that
# every LoRA-adapted layer actually influences the output (a direct F.linear(x, layer.weight) call must not bypass the adapter).
import sys, warnings, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
warnings.filterwarnings("ignore")
sys.path.insert(0, "scripts")
import fm_adapter as A, pe_ft_pilot as P

dev = torch.device("cuda")
UNUSED = {"patch_embedding.mask_encoding", "final_layer.classification_head.weight", "final_layer.classification_head.bias", "cls_query_token",
          "final_layer.0.weight", "final_layer.0.bias", "final_layer.1.weight", "final_layer.1.bias"}   # mask token (pretraining only), released classifier heads (replaced by our own), REVE attention query (unused: tokens are pooled by us)
x = (np.random.default_rng(0).standard_normal((4, 14, 256)) * 8e-6)
for model in A.MODELS:
    for mode in ("lora", "full"):
        fm = A.FM(model, True, 0, "native"); fm.fit_norm(x)
        xp = torch.from_numpy(fm.prepare(x)).to(dev); net = fm.model
        for p in net.parameters(): p.requires_grad_(mode == "full")
        nl = P.add_lora(net) if mode == "lora" else 0; net.to(dev).train()
        D = P.tokens_grad(fm, xp[:2]).shape[-1]; head = nn.Linear(D, 3).to(dev)
        if mode == "lora":                                                   # make every adapter non-trivial, then require that each one changes the output
            base = P.tokens_grad(fm, xp).detach().clone(); changed = 0; ads = [m for m in net.modules() if isinstance(m, P._LoRAParam)]
            for m in ads:
                with torch.no_grad(): m.B.add_(0.5)
                out = P.tokens_grad(fm, xp).detach()
                with torch.no_grad(): m.B.sub_(0.5)
                changed += int(not torch.allclose(out, base, atol=1e-6))
            assert changed == len(ads), f"{model}: only {changed} of {len(ads)} LoRA adapters influence the output (a layer is bypassing the adapter)"
        loss = F.cross_entropy(head(P.tokens_grad(fm, xp).mean(1).float()), torch.tensor([0, 1, 2, 0], device=dev)); loss.backward()
        tr = [(n_, p) for n_, p in net.named_parameters() if p.requires_grad]; none = [n_ for n_, p in tr if p.grad is None]
        assert tr and all(torch.isfinite(p.grad).all() for _, p in tr if p.grad is not None), f"{model} {mode}: non-finite gradients"
        assert set(none) <= UNUSED, f"{model} {mode}: unexpected parameters without gradient: {sorted(set(none) - UNUSED)}"   # only pretraining-only / replaced-head parameters may be unused
        print(f"{model:8s} {mode:5s} forward+backward OK; trainable tensors {len(tr)} ({len(none)} unused by the embedding path)" + (f"; {nl} adapted layers, all {len(ads)} influence the output" if mode == "lora" else ""), flush=True)
        del fm, net, head; torch.cuda.empty_cache()
print("ALL FINE-TUNING WRAPPER TESTS PASSED")
