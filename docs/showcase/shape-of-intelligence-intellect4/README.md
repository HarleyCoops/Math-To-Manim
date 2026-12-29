# The Shape of Intelligence: Mapping PrimeIntellect/INTELLECT-4 in 3D

A 6-act 3D Manim film (`166.3 s` `measured`, `1920x1080` `measured`, `30.0 fps` `measured`, `4,989` frames `measured`) built exclusively from real extracted weight tensors, calibration energy statistics, Raspberry Pi 5 hardware routing traces, and exact 43-layer loss-gradient and Hessian-curvature slices of `PrimeIntellect/INTELLECT-4` (`284.33B` total parameters `measured`, `13.80B` active per token `measured`, `43` MoE layers $\times$ `256` routed experts = `11,008` routed expert bricks `measured`, packed at `1.91` bits per weight `measured` into a `67,912,630,272`-byte expert store `measured`).

> **Core mathematical construction.** Every surface, curve, spectrum, and slope in this film comes directly from the packed `INTELLECT-4` tensors in [`papers/intellect4-landscape/anc/`](../../../papers/intellect4-landscape/anc/):
> $$\mathcal{L}(\theta_0 + \alpha d_1 + \beta d_2) \;=\; -\log p_{\theta_0 + \alpha d_1 + \beta d_2}(y^\star \mid h_{42}), \qquad d_1 \;=\; \frac{\nabla_\theta f(\theta_0)}{\|\nabla_\theta f(\theta_0)\|_2}, \qquad d_2 \;=\; v_{\max}\!\left(P_\perp \nabla_\theta^2 f(\theta_0) P_\perp\right),$$
> evaluated across `1,681` (`41 x 41` `measured`) exact forward passes of Layer 42 (`176,160,768` differentiated active FFN parameters `measured`) through the `4`-stream Sinkhorn hyper-connection residual merge, final RMSNorm, and `129,280 x 4,096` output head on an `NVIDIA H200` (`155.62 s` extraction runtime `measured`), cross-checked against unmodified `llama.cpp` across all `129,280` vocabulary logits ($r = 0.999951$ and $r = 0.999962$ `measured`).

- **Film:** [720p](https://github.com/HarleyCoops/Math-To-Manim/releases/download/shape-of-intelligence-intellect4-film-2026-12-21/shape-of-intelligence-intellect4-720p30.mp4)
  (`12,772,281` bytes `measured`)
  · [1080p30 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/shape-of-intelligence-intellect4-film-2026-12-21/shape-of-intelligence-intellect4-1080p30.mp4)
  (`28,392,103` bytes `measured`, `2 min 46.3 s` `measured`, 6 acts, no sound)
  - Animated sampler: [`shape-of-intelligence-intellect4-preview.gif`](../../assets/shape-of-intelligence-intellect4-preview.gif) (`3,659,954` bytes `measured`)
  - Scene source: [`examples/mythos/shape_of_intelligence_intellect4.py`](../../../examples/mythos/shape_of_intelligence_intellect4.py) (snapshot copy in [`mythos_scene.py`](./mythos_scene.py))

![Contact sheet](../../assets/shape-of-intelligence-intellect4-contact-sheet.jpg)

## Pipeline Architecture

```mermaid
flowchart LR
    A["INTELLECT-4 Store & GGUF (67.91 GB, 1.91 bpw)"] --> B["dump_l42_state.cpp (llama.cpp cb_eval tap)"]
    A --> C["extract_intellect4_geometry.py (PyTorch CUDA on H200)"]
    B -->|"hc_attn_post-42 + 129,280 oracle logits"| C
    D["Calibration GGUFs (Cree 1865, Dakota 1890, Manim)"] --> C
    E["Pi 5 Routes CSVs (multiply & 6EQUJ5 Wow!)"] --> F["shape_of_intelligence_intellect4.py (6-Act Mythos ThreeDScene)"]
    C -->|"intellect4_surfaces.npz (405 KB)"| F
    F -->|"6 parallel Manim workers + frame-exact join"| G["1080p30 MP4 + 720p30 MP4 + Contact Sheet"]
```

## What the Film Shows

1. **Act 1 (`26.6 s` `measured`): 11,008 mountains across 43 layers of 256 routed experts.** Each layer's `256` routed experts are ordered around the circle $[-\pi, \pi)$ by the spectral angle $\theta_{l,e} = \mathrm{atan2}(u_{l,e,2}, u_{l,e,1})$ of its `4,096`-dimensional learned router gate matrix $W_{\text{inp}} \in \mathbb{R}^{256 \times 4096}$ (`Layers 3..42`), with elevation $z(l, e) = \log_{10} \|I_{l,e}\|_2$ from the final `11,008 / 11,008` importance-matrix calibration tensor (`energy_full_43x256` spans `12.88` to `29,261.25` `measured`). Beacons contrast habitual peak `Layer 27, Expert 172` (`138 / 149` recorded Raspberry Pi 5 positions `measured`, `3,077` calibration samples `measured`) against isolated specialist coves such as `Layer 41, Expert 230`.
2. **Act 2 (`28.1 s` `measured`): Closing the last 14 dark valleys — Cree, Dakota, and Manim.** After six standard calibration passes (`calibration-80.gguf`), `10,994 / 11,008` experts had calibration coverage (`14` missing `measured`). Four distinct pillar groups rise at the exact `(layer, router_angle)` coordinates unlocked by each probe:
   - **1865 Watkins Cree dictionary (`+4` `measured`)**: `(17, 30)`, `(22, 184)`, `(40, 254)`, `(41, 74)` $\to$ `10,998`.
   - **1890 Riggs Dakota lexicon (`+1` `measured`)**: `(41, 230)` $\to$ `10,999`, completing `256 / 256` experts of Layer 41.
   - **Math-To-Manim `rosenfeld_vizing_disproof.py` (`+1` `measured`)**: `(20, 90)` $\to$ `11,000`.
   - **Diversified multilingual corpus (`+8` `measured`)**: `(4, 6)`, `(4, 173)`, `(16, 60)`, `(37, 130)`, `(39, 122)`, `(40, 58)`, `(42, 121)`, `(42, 245)` $\to$ `11,008 / 11,008` (`0` missing `measured`).
3. **Act 3 (`28.1 s` `measured`): A 3.58% RAM flashlight and 4 Sinkhorn streams across 43 rings.** Folds the `43 x 256` manifold into a `43`-ring cylindrical tunnel. Emerald radial pins mark top-demand slots corresponding to the Raspberry Pi 5's `2 GiB` LRU expert cache (`394 / 11,008 = 3.58%` of bricks resident in RAM `measured`). Real Pi 5 trajectories trace `multiply(17, 23) = 391` (`position 102` `measured`) and the `4`-stream Sinkhorn hyper-connection braid ($S_l \in \mathbb{R}_+^{4 \times 4}, S_l \mathbf{1} = \mathbf{1}$) of `6EQUJ5 Wow!` (`position 4,262` `measured`) terminating on Layer 42 experts `140, 227, 153, 63, 194, 144` (`measured`).
4. **Act 4 (`28.1 s` `measured`): Inside one 5.44 MB brick — singular spikes and 1.56-bit `IQ1_S` terraces.** Dequantizes the bit-exact `IQ1_S` gate matrices $W_{\text{gate}} \in \mathbb{R}^{2048 \times 4096}$ (`1.5625` bpw `measured`) of habitual generalist `L27:E172` and rare Dakota specialist `L41:E230`, ordering rows and columns by their top singular vectors $(u_1, v_1)$ and comparing full `2,048`-value singular spectra on a log-rank axis before zooming into a `12 x 12` sub-patch of raw discrete quantized weights inside the `Math-To-Manim`-unlocked brick `L20:E90`.
5. **Act 5 (`29.1 s` `measured`): The true 43-layer gradient slope descending into `'391'`.** Plots the exact cross-entropy surface $\mathcal{L}(\theta_0 + \alpha d_1 + \beta d_2) = -\log p_\theta(\text{``391''} \mid 17 \times 23)$ at position `177` (`token 23005` `measured`) across $(\alpha, \beta) \in [-2.4, +2.4]^2$. Five negative-gradient streamlines $-\nabla \mathcal{L}$ cascade down the `7.5 million-fold` cliff ($\mathcal{L} = 151.21$ down to $\mathcal{L}(\theta_0) = 1.991 \times 10^{-5}$ `measured`), while 3D norm bars display the exact Layer-42 per-expert gradient distribution.
6. **Act 6 (`27.1 s` `measured`): Across the decision ridge — `'U'` versus `'6'` on the `6EQUJ5 Wow!` signal.** Plots the exact logit-margin landscape $\Delta(\theta_0 + \alpha d_1 + \beta d_2) = \mathrm{logit}_\theta(\text{``6''}) - \mathrm{logit}_\theta(\text{`` U''})$ across `1,681` Layer-42 parameter perturbations. A glowing gold fault line traces the exact $\Delta(\theta) = 0$ zero-crossing across all `41` orthogonal curvature columns (`measured`), showing that a parameter perturbation of Euclidean norm `8.997 / 102.47 = 0.0878` (`measured`) along $d_1$ — `76.2%` of whose squared gradient norm lives inside a single `5.44 MB` brick (`Layer 42, Expert 178`, $\|\nabla_{\text{E178}}\Delta\|_2 = 89.47$ `measured`) — flips the top-1 prediction between `'U'` (intensity `30`) and `'6'`.

## Measured Numbers on Screen

All numerical tables below are `measured` directly from [`papers/intellect4-landscape/anc/intellect4_geometry.json`](../../../papers/intellect4-landscape/anc/intellect4_geometry.json) and [`intellect4_surfaces.npz`](../../../papers/intellect4-landscape/anc/intellect4_surfaces.npz).

### 1. Singular-Value Geometry of Landmark Expert Bricks (`W_gate`, `IQ1_S`, `2,048 x 4,096`)

| Expert Brick | Unlock / Role | Calibration Samples (`measured`) | $\|I_{l,e}\|_2$ (`measured`) | $\|W_{\text{gate}}\|_F$ (`measured`) | Top Singular Value $\sigma_1$ (`measured`) | Median $\sigma_{\text{med}}$ (`measured`) | Effective Rank (`measured`) |
|---|---|---:|---:|---:|---:|---:|---:|
| `L27:E172` | Habitual Pi core (`138/149` hits) | `3,077` | `810.51` | `77.90` | `4.559` | `1.564` | `1,894.29 / 2,048` |
| `L20:E090` | `Math-To-Manim` Rosenfeld-Vizing | `20` | `78.87` | `76.19` | `6.345` | `1.483` | `1,873.85 / 2,048` |
| `L41:E230` | 1890 Riggs Dakota lexicon | `42` | `226.89` | `76.80` | `9.236` (`2.03x`) | `1.399` | `1,826.77 / 2,048` |
| `L41:E074` | 1865 Watkins Cree dictionary | `115` | `338.94` | `75.77` | `9.526` (`2.09x`) | `1.449` | `1,861.48 / 2,048` |

### 2. Exact Layer-42 Causal Loss & Decision Landscapes (`176,160,768` Differentiated Parameters)

| Quantity | Act 5: `multiply(17, 23) -> "391"` (`measured`) | Act 6: `6EQUJ5 Wow!` `"6"` vs `" U"` Margin (`measured`) |
|---|---|---|
| Active Layer-42 routed experts | `[27, 186, 147, 12, 155, 40]` | `[217, 120, 178, 137, 45, 189]` |
| Pearson $r$ vs `llama.cpp` (`129,280` logits) | `0.99995071` | `0.99996194` |
| Max $\|\Delta \text{logit}\|_\infty$ vs `llama.cpp` | `0.2094` | `0.3593` |
| Top-5 token ID agreement (`llama.cpp` vs PyTorch) | `[23005, 1002, 23123, 2116, 17979]` (`5/5` exact) | `[628, 56955, 223, 47523, 3955]` (`5/5` exact) |
| Objective value at packed weights $\theta_0$ | $\mathcal{L}(\theta_0) = 1.9908 \times 10^{-5}$ | $\Delta(\theta_0) = -8.9971\text{ logits}$ (`" U"` leads) |
| Grid range across $(\alpha, \beta) \in [-2.4, +2.4]^2$ | `[0.0000, 151.2096]` | `[-189.40, +183.18]` logits |
| Total Layer-42 gradient norm $\|\nabla_\theta\|_2$ | `1.3728e-3` | `102.4674` |
| Orthogonal Hessian eigenvalue $\lambda_\perp(d_2)$ | `-5.0861e-3` | `-371.2657` |
| Dominant routed brick(s) by $\|\nabla\|_2^2$ share | `E147` (`8.83e-4`) + `E40` (`7.27e-4`) = `69.6%` | `E178` (`89.47`) = `76.2%` of total $\|\nabla\|_2^2$ |
| Shared expert gradient norm (`expert_id = -1`) | `9.3640e-5` (`0.47%` of $\|\nabla\|_2^2$) | `4.3954` (`0.18%` of $\|\nabla\|_2^2$) |

## Scientific Scope and Boundaries

- **Exact 2D orthonormal slice, not a global 284B embedding.** Acts 5 and 6 differentiate all `176,160,768` active FFN parameters of Layer 42 (`6` selected `IQ1_S`/`IQ2_XXS` routed bricks + `1` `Q4_K`/`Q6_K` shared expert, fed by exact `42`-layer `llama.cpp` pre-FFN hyper-connection stream states `hc_attn_post-42`) and evaluate exact `129,280`-token logits across `1,681` points in the plane spanned by the true normalized gradient $d_1$ and top orthogonal Hessian eigenvector $d_2$ (computed via Pearlmutter Hessian-vector products). Any 3D surface over a hundred-million-dimensional parameter space displays a specific 2D cross-section; orthogonal directions outside $\mathrm{span}(d_1, d_2)$ are held at $\theta_0$.
- **Quantized inference manifold vs BF16 pretraining dynamics.** All weights visualized here belong to the deployed `1.91`-bpw `Substrate` expert store (`SHA-256: 2a8e33453322bea68efe7fa2f8fc4f1d30dde7827d50ea94388fb9a33a3584b6` `measured`) and matching GGUF (`SHA-256: 7a2330e2df0c3d98a6315be7813d11bcd793e8f86d75f5a8c78824b2c3989ff6` `measured`). Continuous perturbations $\theta_0 + \alpha d_1 + \beta d_2$ probe the continuous float32 differentiability around the dequantized operating point $\theta_0$, showing local sensitivity and single-brick repair geometry rather than the historical BF16 training trajectory.

## Artifact Verification & Render Timings

All 6 acts rendered in parallel on 6 local Manim `0.22.1` (`measured`) workers in `476.22 s` total wall-clock time (`measured`), followed by a frame-exact `ffmpeg` `SETUP_FRAMES = 4` trim-and-concat pass (`manifest.json`).

| Act | Title | Film Duration (`measured`) | Frames (`measured`) | `1080p30` Worker Render Time (`measured`) |
|---:|---|---:|---:|---:|
| 1 | 11,008 mountains: 43 layers of 256 routed experts | `26.599 s` | `798` | `232.01 s` |
| 2 | Closing the last 14 dark valleys: Cree, Dakota, and Manim | `28.099 s` | `843` | `112.13 s` |
| 3 | A 3.58% flashlight: 4 Sinkhorn streams across 43 rings | `28.099 s` | `843` | `80.50 s` |
| 4 | Inside one 5.44 MB brick: singular spikes and 1.56-bit terraces | `28.099 s` | `843` | `355.21 s` |
| 5 | The true 43-layer gradient slope: descending into 391 | `29.099 s` | `873` | `224.00 s` |
| 6 | Across the decision ridge: U versus 6 on the Wow! signal | `27.099 s` | `813` | `407.72 s` |
| **Joined Master** | **`shape-of-intelligence-intellect4-1080p30.mp4`** | **`166.300 s`** | **`4,989`** | **`476.22 s` wall** |

| File | Bytes (`measured`) | SHA-256 (`measured`) |
|---|---:|---|
| `shape-of-intelligence-intellect4-1080p30.mp4` | `28,392,103` | `781e2d22a55eaf316ca20843f217cc85d417271d4d77f842e9f1edd10b703a93` |
| `shape-of-intelligence-intellect4-720p30.mp4` | `12,772,281` | `b168e974c871c98f570096c5821290ba43c332e88a5c3c35a6dbccbfa711b893` |
| `shape-of-intelligence-intellect4-contact-sheet.jpg` | `567,004` | `23489d0f83084ae1bb5a598f49e6baaad024f1a22c90da93b822f247ffc15432` |
| `shape-of-intelligence-intellect4-preview.gif` | `3,659,954` | `1f2a936cbea11b97803af83aa29fb4f1e4f74355ee98ba53a8151d1fbfc8764b` |
| `papers/intellect4-landscape/anc/intellect4_surfaces.npz` | `405,348` | `3b0b06d30c71a9f6c8d2ec326dc3c2f7c9a983b17ca6b76e2188eb8f8c43da16` |
