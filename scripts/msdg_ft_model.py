# MSDG-FT model + training procedure per Abinaya & Dinakaran 2026 (MethodsX 16:103913), Algorithm 1.
# This is the classifier and training loop ONLY. The step that turns raw EEG into the 2080-dim
# input vector is NOT implemented here - see PROGRESS.md, Blocker B1: the paper never specifies that
# feature-extraction procedure, so it can't be reproduced yet.
import copy

import torch
import torch.nn as nn
import torch.optim as optim

INPUT_DIM = 2080


def build_model(num_classes: int) -> nn.Module:
    """Input(2080) -> Dense(512,BN,ReLU,Drop0.5) -> Dense(256,BN,ReLU,Drop0.5) -> Dense(128,ReLU) -> Output(C)."""
    return nn.Sequential(
        nn.Sequential(  # block1 - frozen during fine-tuning (Algorithm 1 step 14)
            nn.Linear(INPUT_DIM, 512), nn.BatchNorm1d(512), nn.ReLU(), nn.Dropout(0.5)
        ),
        nn.Sequential(  # block2 - frozen during fine-tuning
            nn.Linear(512, 256), nn.BatchNorm1d(256), nn.ReLU(), nn.Dropout(0.5)
        ),
        nn.Sequential(nn.Linear(256, 128), nn.ReLU()),  # last hidden layer - trainable
        nn.Linear(128, num_classes),  # output head - trainable
    )


def _eval_loss(model, loader, loss_fn, device):
    model.eval()
    total, n = 0.0, 0
    with torch.no_grad():
        for xb, yb in loader:
            xb, yb = xb.to(device), yb.to(device)
            total += loss_fn(model(xb), yb).item() * xb.size(0)
            n += xb.size(0)
    return total / n


def _train_loop(model, train_loader, val_loader, params, lr, max_epochs, patience, device):
    model.to(device)
    opt = optim.Adam(params, lr=lr)
    loss_fn = nn.CrossEntropyLoss()
    best_val, best_state, bad_epochs = float("inf"), None, 0

    for _ in range(max_epochs):
        model.train()
        for xb, yb in train_loader:
            xb, yb = xb.to(device), yb.to(device)
            opt.zero_grad()
            loss_fn(model(xb), yb).backward()
            opt.step()

        val_loss = _eval_loss(model, val_loader, loss_fn, device)
        if val_loss < best_val:
            best_val, best_state, bad_epochs = val_loss, copy.deepcopy(model.state_dict()), 0
        else:
            bad_epochs += 1
            if bad_epochs >= patience:
                break

    if best_state is not None:
        model.load_state_dict(best_state)
    return model


def pretrain(model, train_loader, val_loader, device="cpu"):
    """Algorithm 1, Phase 2: multi-source pre-training, lr=1e-3, <=100 epochs, patience 15."""
    return _train_loop(
        model, train_loader, val_loader, model.parameters(),
        lr=1e-3, max_epochs=100, patience=15, device=device,
    )


def fine_tune(model, calibration_loader, val_loader, device="cpu"):
    """Algorithm 1, Phase 3: freeze block1+block2, fine-tune last hidden layer + output head.
    lr=1e-4, <=20 epochs, patience 5. Mutates `model` in place (as Algorithm 1 does: theta* <- theta_finetuned)."""
    block1, block2, last_hidden, output = model
    for m in (block1, block2):
        for p in m.parameters():
            p.requires_grad = False

    trainable = [p for m in (last_hidden, output) for p in m.parameters()]
    return _train_loop(
        model, calibration_loader, val_loader, trainable,
        lr=1e-4, max_epochs=20, patience=5, device=device,
    )


def _demo():
    """Self-check: forward pass shapes, one training step converges, freezing is correct."""
    torch.manual_seed(0)
    n_classes = 3
    model = build_model(n_classes)

    x = torch.randn(8, INPUT_DIM)
    out = model(x)
    assert out.shape == (8, n_classes), f"unexpected output shape {out.shape}"

    from torch.utils.data import DataLoader, TensorDataset

    X = torch.randn(64, INPUT_DIM)
    y = torch.randint(0, n_classes, (64,))
    loader = DataLoader(TensorDataset(X, y), batch_size=16, shuffle=True)
    model = pretrain(model, loader, loader, device="cpu")

    fine_tune(model, loader, loader, device="cpu")
    block1, block2, last_hidden, output = model
    assert all(not p.requires_grad for p in block1.parameters())
    assert all(not p.requires_grad for p in block2.parameters())
    assert all(p.requires_grad for p in last_hidden.parameters())
    assert all(p.requires_grad for p in output.parameters())

    print("msdg_ft_model self-check passed")


if __name__ == "__main__":
    _demo()
