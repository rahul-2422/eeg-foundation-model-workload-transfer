# Phase C — foundation-model input spec draft (SUPERSEDED 2026-10-15: approved with corrections, see `PROTOCOL.md` Section 17)

**Status: draft only. Nothing below is applied anywhere — stopping here per my explicit
instruction ("Stop for my approval on this item"). Built entirely from facts already vetted and
cited in execution plan v2 (`PLAN.md`) Section 7.1/7.2 (LaBraM/BIOT/CBraMod/REVE source table) — no new
literature search was done to produce this draft, per `PLAN.md` rule 4 (open conceptual
questions get logged, not resolved by a fresh search in-session).**

For each model: sampling rate, input length vs. this project's 2 s epochs, channel handling for
the 14-channel Emotiv harmonization set, and normalization — each fact tagged with its source.
Anything not already stated in a vetted source is marked `UNVERIFIED` rather than filled in.

---

## CBraMod

| Field | Value | Source |
|---|---|---|
| Sampling rate | 200 Hz (native). Our data is 128 Hz (COG-BCI/STEW harmonized) — needs resampling to 200 Hz before input. | execution plan v2 (`PLAN.md`) Section 7.1, CBraMod arXiv 2412.07236 |
| Filtering | 0.3–75 Hz band-pass, 60 Hz notch | same |
| Input length vs. our 2 s epochs | 1 s patches of 200 points each. A 2 s epoch at 200 Hz = 400 samples = **2 patches** — fits our epoch length natively without padding or truncation, patch count just doubles vs. a 1 s epoch. | same |
| Input shape | `(batch, channels, patches, 200)` | same |
| Channel handling (14 ch) | Model natively accepts **arbitrary channel counts** — 14 channels should pass through without a channel-count-specific adapter. Whether CBraMod additionally expects/benefits from explicit channel-position metadata for a 14-channel Emotiv montage specifically is `UNVERIFIED` — check the actual model code/config before assuming "arbitrary count" means "no channel-identity input needed at all." | same, extended with this project's own caveat |
| Normalization | Amplitude scaling uV/100 | same |
| Known pitfall | Mubaroq et al. found CBraMod's frozen-probe STEW score depends heavily on input scaling (0.649 uV/100, 0.707 plain uV, 0.682 per-epoch z-score, 0.579 random-init control, macro-F1) — **do not assume uV/100 is "the" correct scaling without testing the alternatives**, since a 6-point swing from scaling alone exceeds most method differences this project will measure. | execution plan v2 (`PLAN.md`) Section 7.1 "Scaling bug check" |
| Params / weights | ~5M parameters; weights on Hugging Face and braindecode; native head is large (~22.4M head params for 62 ch/3 s/4 classes via Flatten-Linear-ELU-Linear-ELU-Linear); an alternative 2D adaptive-average-pooling head exists in the release | same |

## LaBraM

| Field | Value | Source |
|---|---|---|
| Sampling rate | 200 Hz. Same resampling need as CBraMod (128 Hz -> 200 Hz). | execution plan v2 (`PLAN.md`) Section 7.1, LaBraM README |
| Filtering | 0.1–75 Hz band-pass, notch | same |
| Input length vs. our 2 s epochs | Patch of 200 samples (1 s at 200 Hz). A 2 s epoch -> **2 patches**, same arithmetic as CBraMod. | same |
| Channel handling (14 ch) | README states you **must pass an input channel-order list**, and that the order "matters for performance." Whether all 14 Emotiv channel names (`AF3, F7, F3, FC5, T7, P7, O1, O2, P8, T8, FC6, F4, F8, AF4`) exist in LaBraM's pretrained channel vocabulary, and what the correct order/index mapping is, is **`UNVERIFIED`** — this has to be checked directly against the `labram-base.pth` release's channel list/config before any LaBraM run, not assumed. | same |
| Normalization | Values in uV, rescaled to 0.1 mV (i.e. divide by 100) | same |
| Params / weights | `labram-base.pth`; Avg-Linear head of ~0.8k parameters (small, unlike CBraMod's) | same |

## REVE

| Field | Value | Source |
|---|---|---|
| Sampling rate | 200 Hz | execution plan v2 (`PLAN.md`) Section 7.1, Identity Trap Section 3.3; arXiv 2510.21585 |
| Input length vs. our 2 s epochs | **5 s windows** used in the Identity Trap study — more than double our 2 s epoch length. Whether REVE natively supports shorter (2 s) windows, or whether 2 s epochs would need to be concatenated/padded to 5 s, is `UNVERIFIED` — the only window length confirmed from a vetted source is the 5 s figure the Identity Trap authors happened to use, not a stated architectural constraint. **This is the one real open mismatch in this table** — flag before attempting any REVE run on this project's 2 s epochs. |
| Channel handling (14 ch) | 4D Fourier positional encoding + raw-signal linear patch embedding is stated to support **arbitrary electrode setups** — no channel-order list requirement analogous to LaBraM's is mentioned in the vetted source. | same |
| Normalization | `UNVERIFIED` — not stated in either cited source | — |
| Pooling | 512-d attention-pooled token | same |
| Params / weights | `UNVERIFIED` beyond what's listed here | — |

## BIOT

| Field | Value | Source |
|---|---|---|
| Sampling rate | 200 Hz | execution plan v2 (`PLAN.md`) Section 7.1, Yang et al. Table F.1 |
| Input length vs. our 2 s epochs | `UNVERIFIED` — no patch/window length is stated in the cited source (unlike CBraMod/LaBraM's explicit 1 s/200-sample patches) | — |
| Channel handling (14 ch) | `UNVERIFIED` — no channel-count or channel-order requirement stated in the cited source | — |
| Normalization | 95th-percentile standardization | same |
| Params / weights | Avg-ELU-Linear head of ~1k parameters | same |

---

## Cross-model notes

- **Resampling to 200 Hz is required for all four models** before input, since this project's
  harmonized pipeline runs at 128 Hz (COG-BCI/STEW) — a single shared resample step in the FM input
  adapter (execution plan v2 (`PLAN.md`) Section 7.2 item 2) covers CBraMod, LaBraM, REVE, and (pending
  confirmation) BIOT.
- **Two models (CBraMod, LaBraM) have an explicit, stated patch length (1 s/200 samples) that
  divides evenly into our 2 s epochs (2 patches) — no length mismatch.** REVE's 5 s window is the
  one confirmed mismatch; BIOT's window length is simply unknown, not confirmed to mismatch.
- **Channel handling is the least-verified field across all four models.** Only CBraMod
  ("arbitrary channel counts") and REVE ("arbitrary electrode setups") have an explicit claim
  about channel-count flexibility; LaBraM has an explicit but *unverified-for-our-14-channels*
  requirement (channel-order list); BIOT has nothing stated at all. Per `PLAN.md`
  Section 7.2 item 2's own instruction, every one of these needs checking against the actual
  released model code/config before any real run — this draft does not substitute for that check.
- **Not applying any of this yet** — per instruction, this is a draft for review, not an
  implementation. The build step (reusable FM input adapter, unit-tested on a synthetic signal and
  one real subject) is execution plan v2 (`PLAN.md`) Section 7.2 item 2, inside Phase D, which has not
  started.
