# FM input adapter, built to PROTOCOL.md Section 17. Input: epochs (n, 14, 256) in VOLTS at 128 Hz, 0.5-45 Hz,
# channels in OURS14 order. Output: frozen-encoder token tensors pooled two ways (mean over tokens, flatten).
# Nothing here is tuned. Models come from braindecode 1.8.1 with the released weights in data/fm_weights/.
import json
import os

import numpy as np
import torch
from safetensors.torch import load_file
from scipy.signal import resample_poly

ROOT = os.path.join(os.path.dirname(__file__), "..")
W = os.path.join(ROOT, "data", "fm_weights")
os.environ.setdefault("REVE_POSITIONS_PATH", os.path.join(W, "reve_positions_cache"))  # keep braindecode from writing elsewhere

# Emotiv native order = left hemisphere front->back then right back->front: one contiguous path around the scalp.
# Fixed for every dataset; this is the single topographic order CBraMod's channel-axis convolution sees (Sec. 17).
OURS14 = ["AF3", "F7", "F3", "FC5", "T7", "P7", "O1", "O2", "P8", "T8", "FC6", "F4", "F8", "AF4"]
N_TIMES_FM = 400  # 2 s at 200 Hz
MODELS = ("labram", "cbramod", "biot", "reve")
BIOT_CKPT = "six-datasets-18chs"  # Interpretation: the checkpoint trained on the most datasets; others unused
CLIP_SD = 15.0


def to_200hz(x):
    """(n, c, 256) at 128 Hz -> (n, c, 400) at 200 Hz (anti-aliased polyphase, 25/16)."""
    return resample_poly(x, 25, 16, axis=-1).astype(np.float32)


def _reve_positions():
    pos = json.load(open(os.path.join(W, "brain-bzh__reve-positions", "positions.json")))
    return torch.tensor([pos[c] for c in OURS14], dtype=torch.float32)


def build(name, pretrained=True, seed=0):
    from braindecode.models import REVE, BIOT, CBraMod, Labram
    torch.manual_seed(seed)
    chs = [{"ch_name": c} for c in OURS14]
    if name == "labram":
        m = Labram(n_outputs=0, n_chans=14, n_times=N_TIMES_FM, sfreq=200, chs_info=chs)
        if pretrained:
            sd = load_file(os.path.join(W, "braindecode__labram-pretrained", "model.safetensors"))
            n_t = m.temporal_embedding.shape[1]  # time-patch table: use the first 1 + n_patches slots (as the original does)
            sd["temporal_embedding"] = sd["temporal_embedding"][:, :n_t]
            r = m.load_state_dict(sd, strict=False)
            assert not r.unexpected_keys, r.unexpected_keys
            assert all(k.startswith("final_layer") for k in r.missing_keys), r.missing_keys
    elif name == "cbramod":
        m = CBraMod(n_outputs=0, n_chans=14, n_times=N_TIMES_FM, sfreq=200, chs_info=chs, return_encoder_output=True)
        if pretrained:
            sd = load_file(os.path.join(W, "braindecode__cbramod-pretrained", "model.safetensors"))
            r = m.load_state_dict(sd, strict=False)
            assert not r.missing_keys and not r.unexpected_keys, (r.missing_keys, r.unexpected_keys)
    elif name == "biot":
        m = BIOT(n_outputs=2, n_chans=18, n_times=N_TIMES_FM, sfreq=200, hop_length=100)  # 18 = checkpoint channel table
        if pretrained:
            sd = load_file(os.path.join(W, f"braindecode__biot-pretrained-{BIOT_CKPT}", "model.safetensors"))
            r = m.load_state_dict(sd, strict=False)
            assert not r.missing_keys and set(r.unexpected_keys) <= {"encoder.index"}, (r.missing_keys, r.unexpected_keys)
    elif name == "reve":
        m = REVE(n_outputs=0, n_chans=14, n_times=N_TIMES_FM, sfreq=200, chs_info=chs, attention_pooling=True)
        if pretrained:
            sd = load_file(os.path.join(W, "brain-bzh__reve-base", "model.safetensors"))
            r = m.load_state_dict(sd, strict=False)
            assert not r.unexpected_keys and all(k.startswith("final_layer") for k in r.missing_keys), (r.missing_keys, r.unexpected_keys)
    else:
        raise ValueError(name)
    return m.eval()


def _biot_tokens(enc, x):
    """BIOT encoder forward minus the final mean: (b, 14*3, 256). Same ops as braindecode's _BIOTEncoder.forward."""
    seq = []
    for i in range(x.shape[1]):
        spec = enc.patch_embedding(enc.stft(x[:, i:i + 1, :]))
        b, ts, _ = spec.shape
        tok = enc.channel_tokens(enc.index[i]).unsqueeze(0).unsqueeze(0).repeat(b, ts, 1)
        seq.append(enc.positional_encoding(spec + tok))
    return enc.transformer(torch.cat(seq, dim=1))


class FM:
    def __init__(self, name, pretrained=True, seed=0, scheme="native", device=None, precision="fp32"):
        """device: None = GPU if available else CPU. precision: "fp32" (default, matches CPU to ~1e-4) or "bf16" (autocast; speed, validate before use)."""
        assert scheme in ("native", "epochz") and precision in ("fp32", "bf16")
        self.name, self.pretrained, self.seed, self.scheme, self.precision = name, pretrained, seed, scheme, precision
        self.device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
        if self.device.type == "cuda":  # keep fp32 truly fp32 (no TF32) so GPU embeddings match the CPU ones
            torch.backends.cuda.matmul.allow_tf32 = False
            torch.backends.cudnn.allow_tf32 = False
        self.model = build(name, pretrained, seed).to(self.device)
        self.ch_mu = self.ch_sd = None
        self.pos = _reve_positions().to(self.device) if name == "reve" else None

    def fit_norm(self, x_train_volts):
        """REVE native scheme: per-channel mean/SD from the TRAINING fold only (Sec. 17). No-op otherwise."""
        if self.name == "reve" and self.scheme == "native":
            x = to_200hz(x_train_volts)
            self.ch_mu = x.mean(axis=(0, 2), keepdims=True)[0]
            self.ch_sd = x.std(axis=(0, 2), keepdims=True)[0] + 1e-12

    def prepare(self, x_volts_128):
        """Everything before the network: resample, scale/normalize per scheme. Returns float32 (n, 14, 400)."""
        x = to_200hz(x_volts_128)
        if self.scheme == "epochz":
            x = (x - x.mean(-1, keepdims=True)) / (x.std(-1, keepdims=True) + 1e-12)
            if self.name == "reve":
                x = np.clip(x, -CLIP_SD, CLIP_SD)
        elif self.name in ("labram", "cbramod"):
            x = x * 1e4  # volts -> 0.1 mV (= uV / 100), as in both original data loaders
        elif self.name == "biot":
            xu = x * 1e6  # BIOT's own scaling is done on uV data (its 1e-8 epsilon is negligible there)
            q = np.quantile(np.abs(xu), 0.95, axis=-1, keepdims=True)
            x = xu / (q + 1e-8)
        elif self.name == "reve":
            assert self.ch_mu is not None, "call fit_norm(train) first"
            x = np.clip((x - self.ch_mu) / self.ch_sd, -CLIP_SD, CLIP_SD)
        return x.astype(np.float32)

    @torch.no_grad()
    def tokens(self, xp):
        x = torch.from_numpy(xp).to(self.device)
        with torch.autocast(self.device.type, dtype=torch.bfloat16, enabled=(self.precision == "bf16")):
            return self._tokens(x).float()

    def _tokens(self, x):
        m = self.model
        if self.name == "labram":
            return m(x, ch_names=OURS14, return_patch_tokens=True)  # (b, 14*2, 200)
        if self.name == "cbramod":
            return m(x).flatten(1, 2)  # (b, 14, 2, 200) -> (b, 28, 200)
        if self.name == "biot":
            return _biot_tokens(m.encoder, x)  # first 14 of the 18 pretrained channel embeddings are used
        out = m(x, pos=self.pos[None].expand(x.shape[0], -1, -1), return_output=True)  # list of layer outputs
        return out[-1]  # (b, 28, 512)

    def embed(self, x_volts_128, batch=512):
        """Batched: each batch is cast to float64 only for the resample/normalize step (exact, and no giant float64 copy of the whole array)."""
        means, flats = [], []
        for i in range(0, len(x_volts_128), batch):
            t = self.tokens(self.prepare(np.asarray(x_volts_128[i:i + batch], dtype=np.float64)))
            means.append(t.mean(1).cpu().numpy())
            flats.append(t.flatten(1).cpu().numpy())
        return np.concatenate(means).astype(np.float32), np.concatenate(flats).astype(np.float32)


def embed_attn(self, x_volts_128, batch=512):
    """REVE only (Phase E sensitivity): attention pooling of the last-layer tokens with the RELEASED pretrained query (cls_query_token), exactly braindecode's
    _attention_pooling: softmax(q K^T / sqrt(512)) weighted sum. Returns (n, 512)."""
    assert self.name == "reve" and self.pretrained, "attention pooling uses the released REVE query token"
    q = self.model.cls_query_token.detach().to(self.device)
    out = []
    for i in range(0, len(x_volts_128), batch):
        t = self.tokens(self.prepare(np.asarray(x_volts_128[i:i + batch], dtype=np.float64)))
        w = torch.softmax(torch.matmul(q.expand(t.shape[0], -1, -1), t.transpose(1, 2)) / (t.shape[-1] ** 0.5), dim=-1)
        out.append(torch.matmul(w, t).squeeze(1).cpu().numpy())
    return np.concatenate(out).astype(np.float32)


FM.embed_attn = torch.no_grad()(embed_attn)


def param_count(name):
    return sum(p.numel() for p in build(name, pretrained=False).parameters())
