#!/usr/bin/env python3
"""Extract exact 3D parameter manifold, singular weight surfaces, and true 43-layer
loss-gradient & Hessian-curvature landscapes from PrimeIntellect/INTELLECT-4 (284.33B).

Reads directly from the verified production artifacts:
  - /results/final/intellect-4-i4-iq1s-q8.store  (SHA-256: 2a8e3345...)
  - /results/final/intellect-4-i4-iq1s-q8.gguf   (SHA-256: 7a2330e2...)
  - /results/first-complete/all-experts.gguf     (11,008 / 11,008 calibrated imatrix)
  - /results/calibration-80.gguf + /results/probes/{cree,dakota,manim}.gguf
  - Pi 5 recorded routes.csv (2026-12-20-multiply)

Outputs:
  - intellect4_geometry.json  (provenance, SHA-256s, parity residuals, landmarks)
  - intellect4_surfaces.npz   (compact float32 arrays for Manim ThreeDScene rendering)
"""

from __future__ import annotations

import array
import csv
import hashlib
import json
import math
import os
import struct
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
import torch.nn.functional as F

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import iq_tables_ref as iqt  # exact IQ1_S and IQ2_XXS lookup tables


# ---------------------------------------------------------------------------
# 1. Vectorized Bit-Exact Dequantizers (IQ1_S, IQ2_XXS, Q8_0, F32) on GPU/CPU
# ---------------------------------------------------------------------------

def dequant_q8_0(raw: bytes, shape_out_in: tuple[int, int], device: torch.device) -> torch.Tensor:
    """Dequantize GGML Q8_0 [ne0=n_in, ne1=n_out] -> float32 tensor [n_out, n_in] on device."""
    n_out, n_in = shape_out_in
    nb = (n_out * n_in) // 32
    dt = np.dtype([("d", "<f2"), ("qs", "i1", (32,))])
    arr = np.frombuffer(raw, dtype=dt, count=nb)
    d = torch.from_numpy(arr["d"].astype(np.float32)).to(device)
    qs = torch.from_numpy(arr["qs"].copy()).to(device=device, dtype=torch.float32)
    out = (qs * d.unsqueeze(1)).reshape(n_out, n_in)
    return out


def dequant_iq1_s(raw: bytes, n_out: int, n_in: int, device: torch.device) -> torch.Tensor:
    """Vectorized bit-exact GGML IQ1_S dequantization -> float32 [n_out, n_in] on GPU."""
    nb_per_row = n_in // 256
    nb_total = n_out * nb_per_row
    dt = np.dtype([("d", "<f2"), ("qs", "u1", (32,)), ("qh", "<u2", (8,))])
    blks = np.frombuffer(raw, dtype=dt, count=nb_total)

    grid = torch.from_numpy(
        iqt.IQ1S_GRID_U64.view(np.int8).reshape(2048, 8).copy()
    ).to(device=device, dtype=torch.float32)  # [2048, 8]

    d = torch.from_numpy(blks["d"].astype(np.float32)).to(device)  # [nb_total]
    qs = torch.from_numpy(blks["qs"].copy()).to(device=device, dtype=torch.int64).reshape(nb_total, 8, 4)
    qh = torch.from_numpy(blks["qh"].astype(np.int64)).to(device)  # [nb_total, 8]

    shifts = torch.tensor([0, 3, 6, 9], device=device, dtype=torch.int64).view(1, 1, 4)
    gidx = qs | (((qh.unsqueeze(2) >> shifts) & 7) << 8)  # [nb_total, 8, 4] in 0..2047
    gvals = grid[gidx].reshape(nb_total, 8, 32)  # {-1, 0, +1}

    ls = (2 * ((qh >> 12) & 7) + 1).to(torch.float32).unsqueeze(2)  # [nb_total, 8, 1]
    delta = torch.where((qh & 0x8000) != 0, -0.125, 0.125).to(torch.float32).unsqueeze(2)

    sub = ls * (gvals + delta)  # [nb_total, 8, 32]
    vals = (sub.reshape(nb_total, 256) * d.unsqueeze(1)).reshape(n_out, n_in)
    return vals


def dequant_iq2_xxs(raw: bytes, n_out: int, n_in: int, device: torch.device) -> torch.Tensor:
    """Vectorized bit-exact GGML IQ2_XXS dequantization -> float32 [n_out, n_in] on GPU."""
    nb_per_row = n_in // 256
    nb_total = n_out * nb_per_row
    dt = np.dtype([("d", "<f2"), ("qs", "<u4", (16,))])
    blks = np.frombuffer(raw, dtype=dt, count=nb_total)

    grid = torch.from_numpy(
        iqt.IQ2XXS_GRID_U64.view(np.uint8).reshape(256, 8).copy()
    ).to(device=device, dtype=torch.float32)  # [256, 8]

    # Prebuild [128, 8] sign table from KSIGNS_IQ2XS_U8
    ks = iqt.KSIGNS_IQ2XS_U8
    sign_lut_np = np.empty((128, 8), dtype=np.float32)
    for idx in range(128):
        sb = int(ks[idx])
        for b in range(8):
            sign_lut_np[idx, b] = -1.0 if (sb & (1 << b)) else 1.0
    sign_lut = torch.from_numpy(sign_lut_np).to(device)

    d = torch.from_numpy(blks["d"].astype(np.float32)).to(device)  # [nb_total]
    aux = torch.from_numpy(blks["qs"].astype(np.int64)).to(device).reshape(nb_total, 8, 2)
    a0 = aux[:, :, 0]  # [nb_total, 8]
    a1 = aux[:, :, 1]  # [nb_total, 8]

    ls = (2 * ((a1 >> 28) & 0xF) + 1).to(torch.float32).unsqueeze(2)  # [nb_total, 8, 1]
    l_idx = torch.arange(4, device=device, dtype=torch.int64).view(1, 1, 4)
    gidx = (a0.unsqueeze(2) >> (8 * l_idx)) & 0xFF  # [nb_total, 8, 4]
    sidx = (a1.unsqueeze(2) >> (7 * l_idx)) & 0x7F  # [nb_total, 8, 4]

    gvals = grid[gidx] * sign_lut[sidx]  # [nb_total, 8, 4, 8]
    sub = gvals.reshape(nb_total, 8, 32) * ls  # [nb_total, 8, 32]
    vals = (0.125 * d.unsqueeze(1) * sub.reshape(nb_total, 256)).reshape(n_out, n_in)
    return vals


# ---------------------------------------------------------------------------
# 2. GGUF Imatrix Reader (exact counts & activation energy across 11,008 bricks)
# ---------------------------------------------------------------------------

def read_imatrix_experts(gguf_path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Return (counts_43x256, l2_energy_43x256) from a llama-imatrix GGUF v3 file."""
    counts = np.zeros((43, 256), dtype=np.float32)
    energy = np.zeros((43, 256), dtype=np.float32)

    with gguf_path.open("rb") as f:
        magic, ver, n_tensors, n_kv = struct.unpack("<4sIQQ", f.read(24))
        assert magic == b"GGUF" and ver == 3

        def rstr() -> str:
            ln, = struct.unpack("<Q", f.read(8))
            return f.read(ln).decode("utf-8", "replace")

        def skip_val(vt: int) -> None:
            sz = {0: 1, 1: 1, 2: 2, 3: 2, 4: 4, 5: 4, 6: 4, 7: 1, 10: 8, 11: 8, 12: 8}
            if vt in sz:
                f.read(sz[vt])
            elif vt == 8:
                rstr()
            elif vt == 9:
                at, aln = struct.unpack("<IQ", f.read(12))
                for _ in range(aln):
                    skip_val(at)

        alignment = 32
        for _ in range(n_kv):
            k = rstr()
            vt, = struct.unpack("<I", f.read(4))
            if k == "general.alignment" and vt == 4:
                alignment, = struct.unpack("<I", f.read(4))
            else:
                skip_val(vt)

        infos = []
        for _ in range(n_tensors):
            tn = rstr()
            nd, = struct.unpack("<I", f.read(4))
            ne = struct.unpack("<" + "Q" * nd, f.read(8 * nd))
            dt, off = struct.unpack("<IQ", f.read(12))
            infos.append((tn, ne, dt, off))

        pos = f.tell()
        data_base = ((pos + alignment - 1) // alignment) * alignment

        for tn, ne, dt, off in infos:
            if not tn.startswith("blk."):
                continue
            parts = tn.split(".")
            layer = int(parts[1])
            if layer < 0 or layer >= 43:
                continue
            if parts[2] == "ffn_down_exps" and parts[-1] == "counts":
                f.seek(data_base + off)
                arr = np.frombuffer(f.read(256 * 4), dtype="<f4")
                counts[layer] = arr
            elif parts[2] == "ffn_down_exps" and parts[-1] == "in_sum2":
                # ne = (2048, 256) float32 -> post-SwiGLU activation energy per expert!
                f.seek(data_base + off)
                arr = np.frombuffer(f.read(2048 * 256 * 4), dtype="<f4").reshape(256, 2048)
                # RMS activation magnitude per routed token (or raw sum2 energy)
                energy[layer] = np.sqrt(np.sum(arr.astype(np.float64), axis=1)).astype(np.float32)

    return counts, energy


# ---------------------------------------------------------------------------
# 3. Token ID Inversion from Pi 5 routes.csv (L0..L2 tid2eid)
# ---------------------------------------------------------------------------

def invert_multiply_tokens(routes_csv: Path, store_path: Path) -> list[int]:
    with store_path.open("rb") as f:
        hdr = f.read(4096)
        bindex_off, _ = struct.unpack_from("<QQ", hdr, 0x028)
        u32 = struct.unpack_from("<24I", hdr, 0x058)
        vocab_size, top_k, n_hash = int(u32[2]), int(u32[16]), int(u32[17])
        part2b_base = bindex_off + 8 * 64
        tables = []
        for l in range(n_hash):
            f.seek(part2b_base + (l * 32 + 27) * 64)
            t_off, t_len, *_ = struct.unpack("<QQIIQQQQQ", f.read(64))
            f.seek(t_off)
            arr = array.array("i")
            arr.frombytes(f.read(t_len))
            tables.append(arr)

    t0, t1, t2 = tables
    sig_map: dict[tuple[int, ...], int] = {}
    for tid in range(vocab_size):
        b = tid * 6
        sig = (
            t0[b], t0[b + 1], t0[b + 2], t0[b + 3], t0[b + 4], t0[b + 5],
            t1[b], t1[b + 1], t1[b + 2], t1[b + 3], t1[b + 4], t1[b + 5],
            t2[b], t2[b + 1], t2[b + 2], t2[b + 3], t2[b + 4], t2[b + 5],
        )
        sig_map[sig] = tid

    with routes_csv.open("r", encoding="utf-8") as f:
        rows = [list(map(int, r)) for r in csv.reader(f) if r]
    n_pos = len(rows) // 43
    out = []
    for p in range(n_pos):
        sig = tuple(rows[p * 43 + 0][3:] + rows[p * 43 + 1][3:] + rows[p * 43 + 2][3:])
        out.append(sig_map[sig])
    return out


# ---------------------------------------------------------------------------
# 4. Exact PyTorch Layer-42 FFN + Sinkhorn HC + HC Head + LM Head Forward
# ---------------------------------------------------------------------------

def sinkhorn_knopp_torch(comb_dst_src: torch.Tensor, eps: float = 1e-6, iters: int = 20) -> torch.Tensor:
    """Exact match to llama_model_deepseek4::graph::build_hc_sinkhorn on [4, 4] (dst, src)."""
    # In ggml, comb has ne[0] = dst_hc (4), ne[1] = src_hc (4).
    # ggml_soft_max operates along dim 0 (dst_hc) for each src_hc!
    # Wait: let's keep shape [src=4, dst=4] so dim=-1 is dst (ne[0])!
    c = F.softmax(comb_dst_src, dim=-1) + eps

    def norm_cols(m: torch.Tensor) -> torch.Tensor:
        # permute(1, 0) -> sum along new dim -1 (= sum over src, i.e. dim=0 of [src, dst])
        col_sum = m.sum(dim=0, keepdim=True) + eps
        return m / col_sum

    def norm_rows(m: torch.Tensor) -> torch.Tensor:
        row_sum = m.sum(dim=-1, keepdim=True) + eps
        return m / row_sum

    c = norm_cols(c)
    for _ in range(1, iters):
        c = norm_rows(c)
        c = norm_cols(c)
    return c  # [src=4, dst=4]


def rms_norm_torch(x: torch.Tensor, w: torch.Tensor | None = None, eps: float = 1e-6) -> torch.Tensor:
    ms = torch.mean(x * x, dim=-1, keepdim=True)
    y = x * torch.rsqrt(ms + eps)
    return (y * w) if w is not None else y


def swiglu_clamp_torch(gate: torch.Tensor, up: torch.Tensor, limit: float = 10.0) -> torch.Tensor:
    g = torch.clamp(gate, max=limit)
    u = torch.clamp(up, min=-limit, max=limit)
    return F.silu(g) * u


class ExactLayer42Tail(torch.nn.Module):
    """Exact causal tail of INTELLECT-4 from Layer 42 hc_attn_post [4, 4096] to 129,280 logits."""

    def __init__(
        self,
        *,
        hc_ffn_fn: torch.Tensor,      # [24, 16384]
        hc_ffn_base: torch.Tensor,    # [24]
        hc_ffn_scale: torch.Tensor,   # [3]
        ffn_norm: torch.Tensor,       # [4096]
        ffn_gate_inp: torch.Tensor,   # [256, 4096]
        exp_probs_b: torch.Tensor,    # [256]
        active_eids: list[int],       # 6 selected expert IDs
        routed_w1: list[torch.Tensor],  # 6 x [2048, 4096]
        routed_w3: list[torch.Tensor],  # 6 x [2048, 4096]
        routed_w2: list[torch.Tensor],  # 6 x [4096, 2048]
        shexp_w1: torch.Tensor,       # [2048, 4096]
        shexp_w3: torch.Tensor,       # [2048, 4096]
        shexp_w2: torch.Tensor,       # [4096, 2048]
        out_hc_fn: torch.Tensor,      # [4, 16384]
        out_hc_base: torch.Tensor,    # [4]
        out_hc_scale: torch.Tensor,   # [1]
        out_norm: torch.Tensor,       # [4096]
        out_weight: torch.Tensor,     # [129280, 4096]
    ) -> None:
        super().__init__()
        self.register_buffer("hc_ffn_fn", hc_ffn_fn)
        self.register_buffer("hc_ffn_base", hc_ffn_base)
        self.register_buffer("hc_ffn_scale", hc_ffn_scale)
        self.register_buffer("ffn_norm", ffn_norm)
        self.register_buffer("ffn_gate_inp", ffn_gate_inp)
        self.register_buffer("exp_probs_b", exp_probs_b)
        self.active_eids = list(active_eids)

        # Differentiable active expert parameters (176,160,768 parameters total across 6 routed + 1 shared!)
        self.routed_w1 = torch.nn.ParameterList([torch.nn.Parameter(t.clone()) for t in routed_w1])
        self.routed_w3 = torch.nn.ParameterList([torch.nn.Parameter(t.clone()) for t in routed_w3])
        self.routed_w2 = torch.nn.ParameterList([torch.nn.Parameter(t.clone()) for t in routed_w2])
        self.shexp_w1 = torch.nn.Parameter(shexp_w1.clone())
        self.shexp_w3 = torch.nn.Parameter(shexp_w3.clone())
        self.shexp_w2 = torch.nn.Parameter(shexp_w2.clone())

        self.register_buffer("out_hc_fn", out_hc_fn)
        self.register_buffer("out_hc_base", out_hc_base)
        self.register_buffer("out_hc_scale", out_hc_scale)
        self.register_buffer("out_norm", out_norm)
        self.register_buffer("out_weight", out_weight)

    def forward(self, inpL_4x4096: torch.Tensor) -> torch.Tensor:
        # inpL_4x4096: [4, 4096] (4 hyper-connection streams x 4096 hidden)
        flat = inpL_4x4096.reshape(16384)
        flat_norm = rms_norm_torch(flat, None, 1e-6)
        mixes = F.linear(flat_norm, self.hc_ffn_fn)  # [24]

        pre = torch.sigmoid(mixes[0:4] * self.hc_ffn_scale[0] + self.hc_ffn_base[0:4]) + 1e-6
        post = 2.0 * torch.sigmoid(mixes[4:8] * self.hc_ffn_scale[1] + self.hc_ffn_base[4:8])
        comb_raw = (mixes[8:24] * self.hc_ffn_scale[2] + self.hc_ffn_base[8:24]).reshape(4, 4)  # [src=4, dst=4]
        comb = sinkhorn_knopp_torch(comb_raw, eps=1e-6, iters=20)  # [src=4, dst=4]

        cur_pre = torch.sum(inpL_4x4096 * pre.unsqueeze(1), dim=0)  # [4096]
        cur = rms_norm_torch(cur_pre, self.ffn_norm, 1e-6)  # [4096]

        # Router scores (sqrtsoftplus) for the 6 active experts
        r_logits = F.linear(cur, self.ffn_gate_inp)  # [256]
        r_probs = torch.sqrt(F.softplus(r_logits))   # [256]
        idx_t = torch.tensor(self.active_eids, device=cur.device, dtype=torch.long)
        sel_w = r_probs[idx_t]  # [6]
        sel_w = (sel_w / torch.clamp(sel_w.sum(), min=6.103515625e-5)) * 1.5  # [6]

        moe_out = torch.zeros_like(cur)
        for k in range(6):
            g = F.linear(cur, self.routed_w1[k])
            u = F.linear(cur, self.routed_w3[k])
            h = swiglu_clamp_torch(g, u, 10.0)
            y = F.linear(h, self.routed_w2[k])
            moe_out = moe_out + sel_w[k] * y

        sh_g = F.linear(cur, self.shexp_w1)
        sh_u = F.linear(cur, self.shexp_w3)
        sh_h = swiglu_clamp_torch(sh_g, sh_u, 10.0)
        sh_out = F.linear(sh_h, self.shexp_w2)

        ffn_out = moe_out + sh_out  # [4096]

        # build_hc_post: out[dst] = ffn_out * post[dst] + sum_src residual[src] * comb[src, dst]
        res_mix = torch.matmul(comb.t(), inpL_4x4096)  # [dst=4, 4096]
        after_l42 = post.unsqueeze(1) * ffn_out.unsqueeze(0) + res_mix  # [4, 4096]

        # build_hc_head
        h_flat = after_l42.reshape(16384)
        h_norm = rms_norm_torch(h_flat, None, 1e-6)
        h_mix = F.linear(h_norm, self.out_hc_fn)  # [4]
        h_pre = torch.sigmoid(h_mix * self.out_hc_scale[0] + self.out_hc_base) + 1e-6  # [4]
        head_vec = torch.sum(after_l42 * h_pre.unsqueeze(1), dim=0)  # [4096]

        normed_out = rms_norm_torch(head_vec, self.out_norm, 1e-6)  # [4096]
        logits = F.linear(normed_out, self.out_weight)  # [129280]
        return logits


def compute_loss_landscape_2d(
    tail: ExactLayer42Tail,
    inpL: torch.Tensor,
    loss_fn,
    grid_radius_alpha: float,
    grid_radius_beta: float,
    n_grid: int = 41,
) -> dict[str, Any]:
    """Compute exact parameter gradient d1, orthogonal dominant Hessian eigenvector d2,
    and evaluate true 43-layer loss across an n_grid x n_grid 2D parameter slice!
    """
    params = [p for p in tail.parameters() if p.requires_grad]
    theta0 = [p.detach().clone() for p in params]

    # 1. Exact gradient g = grad L(theta_0)
    tail.zero_grad(set_to_none=True)
    logits0 = tail(inpL)
    loss0 = loss_fn(logits0)
    grads = torch.autograd.grad(loss0, params, create_graph=True)

    g_flat = torch.cat([g.reshape(-1) for g in grads])
    grad_norm = float(torch.linalg.norm(g_flat).item())
    d1_list = [g.detach() / max(grad_norm, 1e-12) for g in grads]
    d1_flat = g_flat.detach() / max(grad_norm, 1e-12)

    # 2. Exact Pearlmutter Hessian-vector power iteration for dominant curvature orthogonal to d1
    gen = torch.Generator(device=inpL.device)
    gen.manual_seed(42)
    v_flat = torch.randn(g_flat.numel(), generator=gen, device=inpL.device, dtype=torch.float32)
    v_flat = v_flat - torch.dot(v_flat, d1_flat) * d1_flat
    v_flat = v_flat / torch.linalg.norm(v_flat)

    eig_est = 0.0
    for _ in range(10):
        # Unflatten v_flat
        v_list = []
        off = 0
        for p in params:
            n = p.numel()
            v_list.append(v_flat[off : off + n].view_as(p))
            off += n
        gv = sum((g * v).sum() for g, v in zip(grads, v_list))
        hv_list = torch.autograd.grad(gv, params, retain_graph=True)
        hv_flat = torch.cat([h.detach().reshape(-1) for h in hv_list])
        # Project orthogonal to d1
        hv_orth = hv_flat - torch.dot(hv_flat, d1_flat) * d1_flat
        eig_est = float(torch.dot(v_flat, hv_orth).item())
        norm_hv = float(torch.linalg.norm(hv_orth).item())
        if norm_hv < 1e-12:
            break
        v_flat = hv_orth / norm_hv

    # Compute directional curvature along d1 too: d1^T H d1
    gv1 = sum((g * d1).sum() for g, d1 in zip(grads, d1_list))
    hd1_list = torch.autograd.grad(gv1, params, retain_graph=False)
    hd1_flat = torch.cat([h.detach().reshape(-1) for h in hd1_list])
    curv_d1 = float(torch.dot(d1_flat, hd1_flat).item())

    d2_list = []
    off = 0
    for p in params:
        n = p.numel()
        d2_list.append(v_flat[off : off + n].view_as(p).clone())
        off += n

    # Per-expert share of ||grad||^2 (6 routed + 1 shared)
    expert_grad_sq = []
    for k in range(6):
        sq = (
            float((grads[k].detach() ** 2).sum().item())
            + float((grads[6 + k].detach() ** 2).sum().item())
            + float((grads[12 + k].detach() ** 2).sum().item())
        )
        expert_grad_sq.append({"expert_id": tail.active_eids[k], "grad_l2": math.sqrt(sq)})
    sh_sq = sum(float((grads[18 + j].detach() ** 2).sum().item()) for j in range(3))
    expert_grad_sq.append({"expert_id": -1, "label": "shared", "grad_l2": math.sqrt(sh_sq)})

    # 3. Evaluate exact 41 x 41 grid L(theta_0 + alpha * d1 + beta * d2)
    alphas = np.linspace(-grid_radius_alpha, grid_radius_alpha, n_grid, dtype=np.float32)
    betas = np.linspace(-grid_radius_beta, grid_radius_beta, n_grid, dtype=np.float32)
    surface = np.zeros((n_grid, n_grid), dtype=np.float32)

    with torch.no_grad():
        for ia, a in enumerate(alphas):
            af = float(a)
            for ib, b in enumerate(betas):
                bf = float(b)
                for p, p0, u1, u2 in zip(params, theta0, d1_list, d2_list):
                    p.copy_(p0 + af * u1 + bf * u2)
                lg = tail(inpL)
                surface[ia, ib] = float(loss_fn(lg).item())
        # Restore exact theta0
        for p, p0 in zip(params, theta0):
            p.copy_(p0)

    return {
        "loss_at_theta0": float(loss0.detach().item()),
        "grad_l2_norm": grad_norm,
        "curvature_along_grad_d1": curv_d1,
        "hessian_top_orth_eigenvalue_d2": eig_est,
        "per_expert_grad_norms": expert_grad_sq,
        "alphas": alphas,
        "betas": betas,
        "surface": surface,
    }


def main() -> int:
    t0 = time.time()
    device = torch.device("cuda:0")
    store_path = Path("/results/final/intellect-4-i4-iq1s-q8.store")
    gguf_path = Path("/results/final/intellect-4-i4-iq1s-q8.gguf")
    imat_full_path = Path("/results/first-complete/all-experts.gguf")
    imat_base_path = Path("/results/calibration-80.gguf")
    imat_cree_path = Path("/results/probes/cree.gguf")
    imat_dakota_path = Path("/results/probes/dakota.gguf")
    imat_manim_path = Path("/results/probes/manim.gguf")
    pi_routes_path = Path("/workspace/pi_multiply_routes.csv")
    dumper_bin = Path("/workspace/dump_l42_state")
    tok_json_path = Path("/traces/tokenizer/tokenizer.json")
    out_dir = Path("/workspace/out")
    out_dir.mkdir(parents=True, exist_ok=True)

    print("[extract] 1/5 Reading imatrix calibration progression across all 11,008 experts...", flush=True)
    cnt_full, nrg_full = read_imatrix_experts(imat_full_path)
    cnt_base, _ = read_imatrix_experts(imat_base_path)
    cnt_cree, _ = read_imatrix_experts(imat_cree_path)
    cnt_dakota, _ = read_imatrix_experts(imat_dakota_path)
    cnt_manim, _ = read_imatrix_experts(imat_manim_path)

    assert int((cnt_full > 0).sum()) == 11008
    assert int((cnt_base > 0).sum()) == 10994
    assert int((cnt_cree > 0).sum()) == 10998
    assert int((cnt_dakota > 0).sum()) == 10999
    assert int((cnt_manim > 0).sum()) == 11000
    print("[extract] Verified exact calibration counts: 10994 -> 10998 -> 10999 -> 11000 -> 11008!", flush=True)

    print("[extract] 2/5 Extracting 43 router gate matrices & Sinkhorn hyper-connections from .store...", flush=True)
    with store_path.open("rb") as sf:
        hdr = sf.read(4096)
        m_off, m_len = struct.unpack_from("<QQ", hdr, 0x18)
        sf.seek(m_off)
        manifest = json.loads(sf.read(m_len).decode("utf-8"))
        by_name = {t["name"]: t for t in manifest["tensors"]}
        ext_map = {(e["layer"], e["expert"]): e for e in manifest["expert_extents"]}

        def read_f32_tensor(name: str) -> np.ndarray:
            t = by_name[name]
            assert t["dtype"] == "F32"
            sf.seek(t["offset"])
            return np.frombuffer(sf.read(t["length"]), dtype="<f4").copy()

        def read_raw(name: str) -> bytes:
            t = by_name[name]
            sf.seek(t["offset"])
            return sf.read(t["length"])

        def dequant_expert_brick(layer: int, expert: int) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
            ex = ext_map[(layer, expert)]
            sf.seek(ex["extent_offset"] + ex["w1_rel_offset"])
            w1 = dequant_iq1_s(sf.read(ex["w1_length"]), 2048, 4096, device)
            sf.seek(ex["extent_offset"] + ex["w3_rel_offset"])
            w3 = dequant_iq1_s(sf.read(ex["w3_length"]), 2048, 4096, device)
            sf.seek(ex["extent_offset"] + ex["w2_rel_offset"])
            w2 = dequant_iq2_xxs(sf.read(ex["w2_length"]), 4096, 2048, device)
            return w1, w3, w2

        # Procrustes-aligned 2D spectral embedding of all 43 x 256 router gate vectors [256, 4096]
        router_xy = np.zeros((43, 256, 2), dtype=np.float32)
        router_theta = np.zeros((43, 256), dtype=np.float32)
        sinkhorn_ffn = np.zeros((43, 4, 4), dtype=np.float32)
        sinkhorn_attn = np.zeros((43, 4, 4), dtype=np.float32)

        prev_basis: torch.Tensor | None = None  # [4096, 2]
        for l in range(43):
            g_np = read_f32_tensor(f"blk.{l}.ffn_gate_inp.weight").reshape(256, 4096)
            g_t = torch.from_numpy(g_np).to(device)
            g_norm = F.normalize(g_t - g_t.mean(dim=0, keepdim=True), dim=1)  # [256, 4096]
            # SVD: g_norm = U S Vh -> Vh[:2] is [2, 4096] principal residual directions
            _, _, vh = torch.linalg.svd(g_norm, full_matrices=False)
            basis = vh[:2].t().contiguous()  # [4096, 2]
            if prev_basis is not None:
                # Orthogonal Procrustes alignment in 2D so angle continuity holds across layers!
                m_ov = prev_basis.t() @ basis  # [2, 2]
                u_p, _, vh_p = torch.linalg.svd(m_ov)
                rot = vh_p.t() @ u_p.t()
                basis = basis @ rot
            prev_basis = basis
            coords = (g_norm @ basis).detach().cpu().numpy()  # [256, 2]
            router_xy[l] = coords
            router_theta[l] = np.arctan2(coords[:, 1], coords[:, 0])

            # Base Sinkhorn-Knopp matrices at zero-input baseline
            b_ffn = torch.from_numpy(read_f32_tensor(f"blk.{l}.hc_ffn_base.weight")[8:24].reshape(4, 4)).to(device)
            b_att = torch.from_numpy(read_f32_tensor(f"blk.{l}.hc_attn_base.weight")[8:24].reshape(4, 4)).to(device)
            sinkhorn_ffn[l] = sinkhorn_knopp_torch(b_ffn).cpu().numpy()
            sinkhorn_attn[l] = sinkhorn_knopp_torch(b_att).cpu().numpy()

        print("[extract] 3/5 Computing GPU SVDs & spectral surfaces for 4 landmark expert bricks...", flush=True)
        landmarks_to_svd = [
            ("L27_E172_habitual", 27, 172),
            ("L20_E090_manim", 20, 90),
            ("L41_E230_dakota", 41, 230),
            ("L41_E074_cree", 41, 74),
        ]
        brick_svd_meta: dict[str, Any] = {}
        brick_arrays: dict[str, np.ndarray] = {}

        for label, lid, eid in landmarks_to_svd:
            w1, w3, w2 = dequant_expert_brick(lid, eid)
            # Full exact GPU SVD of w1 ([2048, 4096]) and w2 ([4096, 2048])
            u1, s1, vh1 = torch.linalg.svd(w1, full_matrices=False)
            _, s2, _ = torch.linalg.svd(w2, full_matrices=False)
            # Spectral-ordered coarse 48x48 surface of w1 (rows sorted by u1[:,0], cols sorted by vh1[0,:])
            r_ord = torch.argsort(u1[:, 0])
            c_ord = torch.argsort(vh1[0, :])
            w1_ord = w1[r_ord][:, c_ord]  # [2048, 4096]
            # Block-average into 48 x 48 smooth spectral ridge map AND extract a raw 32x32 terrace sub-block!
            surf_48 = F.adaptive_avg_pool2d(w1_ord.unsqueeze(0).unsqueeze(0), (48, 48)).squeeze().cpu().numpy()
            # Raw 32x32 patch near peak singular corner to show actual discrete IQ1_S steps!
            raw_32 = w1[:32, :32].cpu().numpy()
            sv1_np = s1.cpu().numpy()
            sv2_np = s2.cpu().numpy()

            brick_arrays[f"sv_w1_{label}"] = sv1_np
            brick_arrays[f"sv_w2_{label}"] = sv2_np
            brick_arrays[f"surf48_{label}"] = surf_48.astype(np.float32)
            brick_arrays[f"terrace32_{label}"] = raw_32.astype(np.float32)

            p_norm = sv1_np / np.sum(sv1_np)
            eff_rank = float(np.exp(-np.sum(p_norm * np.log(np.clip(p_norm, 1e-12, None)))))
            brick_svd_meta[label] = {
                "layer": lid,
                "expert": eid,
                "calibration_samples": float(cnt_full[lid, eid]),
                "activation_energy_l2": float(nrg_full[lid, eid]),
                "w1_frobenius_norm": float(torch.linalg.norm(w1).item()),
                "w2_frobenius_norm": float(torch.linalg.norm(w2).item()),
                "w1_sigma_max": float(sv1_np[0]),
                "w1_sigma_median": float(np.median(sv1_np)),
                "w1_effective_rank": eff_rank,
                "w1_unique_values_in_32x32_patch": int(len(np.unique(np.round(raw_32, 6)))),
            }

        # -------------------------------------------------------------------
        # 4. Run unmodified CPU llama.cpp cb_eval dumper for exact Layer-42 inputs!
        # -------------------------------------------------------------------
        print("[extract] 4/5 Capturing exact 43-layer Layer-42 states via llama.cpp cb_eval...", flush=True)
        tok_raw = json.loads(tok_json_path.read_text(encoding="utf-8"))
        tok_to_id: dict[str, int] = dict(tok_raw["model"]["vocab"])
        for added in tok_raw.get("added_tokens", []):
            tok_to_id[added["content"]] = int(added["id"])
        id_to_tok: dict[int, str] = {int(v): k for k, v in tok_to_id.items()}

        # Case A: Exact published Pi 5 multiply(17, 23) token stream right before token '391'!
        mult_tokens_258 = invert_multiply_tokens(pi_routes_path, store_path)
        pos_before_391 = None
        tok_391_id = None
        for p in range(173, 201):
            piece = id_to_tok.get(mult_tokens_258[p + 1], "")
            if "391" in piece:
                pos_before_391 = p
                tok_391_id = mult_tokens_258[p + 1]
                break
        if pos_before_391 is None:
            for p in range(173, 201):
                joined = "".join(id_to_tok.get(t, "") for t in mult_tokens_258[p + 1 : min(202, p + 4)])
                if "391" in joined:
                    pos_before_391 = p
                    tok_391_id = mult_tokens_258[p + 1]
                    break
        assert pos_before_391 is not None and tok_391_id is not None
        prefix_391 = mult_tokens_258[: pos_before_391 + 1]
        print(
            f"[extract] Found exact '391' prediction step at pos={pos_before_391} -> "
            f"target_id={tok_391_id} ({id_to_tok.get(tok_391_id, '')!r}), len={len(prefix_391)}",
            flush=True,
        )

        # Case B: 6EQUJ5 Wow! peak intensity character ('U' vs '6')
        wow_prompt_text = (
            "In Jerry Ehman's 1977 Big Ear Wow! signal printout 6EQUJ5 "
            "(intensities: 6=6, E=14, Q=26, U=30, J=19, 5=5), "
            "the single character marking the peak intensity of 30 is:"
        )

        env_dump = dict(os.environ, I4_NO_PREFETCH="1")
        p_a_pref = out_dir / "state_391"
        p_b_pref = out_dir / "state_wow"
        subprocess.run(
            [str(dumper_bin), str(gguf_path), ",".join(map(str, prefix_391)), str(p_a_pref), "16"],
            check=True,
            env=env_dump,
        )
        subprocess.run(
            [str(dumper_bin), str(gguf_path), "TEXT:" + wow_prompt_text, str(p_b_pref), "16"],
            check=True,
            env=env_dump,
        )

        # Load shared Layer 42 & output head tensors onto H200 once
        print("[extract] 5/5 Dequantizing Layer 42 + 129,280 LM head on H200 and computing 41x41 landscapes...", flush=True)
        hc_ffn_fn = torch.from_numpy(read_f32_tensor("blk.42.hc_ffn_fn.weight").reshape(24, 16384)).to(device)
        hc_ffn_base = torch.from_numpy(read_f32_tensor("blk.42.hc_ffn_base.weight")).to(device)
        hc_ffn_scale = torch.from_numpy(read_f32_tensor("blk.42.hc_ffn_scale.weight")).to(device)
        ffn_norm = torch.from_numpy(read_f32_tensor("blk.42.ffn_norm.weight")).to(device)
        ffn_gate_inp = torch.from_numpy(read_f32_tensor("blk.42.ffn_gate_inp.weight").reshape(256, 4096)).to(device)
        exp_probs_b = torch.from_numpy(read_f32_tensor("blk.42.exp_probs_b.bias")).to(device)

        shexp_w1 = dequant_q8_0(read_raw("blk.42.ffn_gate_shexp.weight"), (2048, 4096), device)
        shexp_w3 = dequant_q8_0(read_raw("blk.42.ffn_up_shexp.weight"), (2048, 4096), device)
        shexp_w2 = dequant_q8_0(read_raw("blk.42.ffn_down_shexp.weight"), (4096, 2048), device)

        out_hc_fn = torch.from_numpy(read_f32_tensor("output_hc_fn.weight").reshape(4, 16384)).to(device)
        out_hc_base = torch.from_numpy(read_f32_tensor("output_hc_base.weight")).to(device)
        out_hc_scale = torch.from_numpy(read_f32_tensor("output_hc_scale.weight")).to(device)
        out_norm = torch.from_numpy(read_f32_tensor("output_norm.weight")).to(device)
        out_weight = dequant_q8_0(read_raw("output.weight"), (129280, 4096), device)

        def build_tail_and_verify(pref: Path) -> tuple[ExactLayer42Tail, torch.Tensor, np.ndarray, dict[str, Any]]:
            hc_np = np.fromfile(str(pref) + ".hc42.f32", dtype="<f4").reshape(4, 4096)
            topk_np = np.fromfile(str(pref) + ".topk42.i32", dtype="<i4").tolist()
            ora_logits = np.fromfile(str(pref) + ".logits.f32", dtype="<f4")

            rw1, rw3, rw2 = [], [], []
            for eid in topk_np:
                w1, w3, w2 = dequant_expert_brick(42, int(eid))
                rw1.append(w1)
                rw3.append(w3)
                rw2.append(w2)

            tail_mod = ExactLayer42Tail(
                hc_ffn_fn=hc_ffn_fn,
                hc_ffn_base=hc_ffn_base,
                hc_ffn_scale=hc_ffn_scale,
                ffn_norm=ffn_norm,
                ffn_gate_inp=ffn_gate_inp,
                exp_probs_b=exp_probs_b,
                active_eids=[int(x) for x in topk_np],
                routed_w1=rw1,
                routed_w3=rw3,
                routed_w2=rw2,
                shexp_w1=shexp_w1,
                shexp_w3=shexp_w3,
                shexp_w2=shexp_w2,
                out_hc_fn=out_hc_fn,
                out_hc_base=out_hc_base,
                out_hc_scale=out_hc_scale,
                out_norm=out_norm,
                out_weight=out_weight,
            ).to(device)

            inp_t = torch.from_numpy(hc_np).to(device)
            with torch.no_grad():
                pt_logits = tail_mod(inp_t).cpu().numpy()

            max_diff = float(np.max(np.abs(pt_logits - ora_logits)))
            corr = float(np.corrcoef(pt_logits, ora_logits)[0, 1])
            ora_top5 = np.argsort(-ora_logits)[:5].tolist()
            pt_top5 = np.argsort(-pt_logits)[:5].tolist()
            parity = {
                "active_layer42_experts": [int(x) for x in topk_np],
                "max_abs_logit_diff_vs_llama_cpp": max_diff,
                "pearson_r_129280_logits": corr,
                "oracle_top5_token_ids": ora_top5,
                "pytorch_top5_token_ids": pt_top5,
                "top1_exact_match": ora_top5[0] == pt_top5[0],
            }
            print(f"[extract] Parity {pref.name}: max_diff={max_diff:.6f} r={corr:.8f} top1_match={parity['top1_exact_match']}", flush=True)
            return tail_mod, inp_t, ora_logits, parity

        # --- Landscape A: True 43-Layer Cross-Entropy Loss into '391' ---
        tail_391, inp_391, _, parity_391 = build_tail_and_verify(p_a_pref)
        res_391 = compute_loss_landscape_2d(
            tail_391,
            inp_391,
            loss_fn=lambda lg: F.cross_entropy(lg.unsqueeze(0), torch.tensor([tok_391_id], device=device)),
            grid_radius_alpha=2.4,
            grid_radius_beta=2.4,
            n_grid=41,
        )

        # --- Landscape B: True 43-Layer Wow! Signal '6' vs 'U' Competing Loss / Margin Surface ---
        tail_wow, inp_wow, ora_wow, parity_wow = build_tail_and_verify(p_b_pref)
        # Check competing token IDs for 'U' and ' U' vs '6' and ' 6' so we pick the highest-probability U and 6 tokens!
        u_cands = [tok_to_id[s] for s in ("U", "ĠU", "**U") if s in tok_to_id]
        six_cands = [tok_to_id[s] for s in ("6", "Ġ6", "**6") if s in tok_to_id]
        best_u = max(set(u_cands), key=lambda tid: float(ora_wow[tid]))
        best_6 = max(set(six_cands), key=lambda tid: float(ora_wow[tid]))

        # Loss = NLL of 'U' + competing log-odds margin log p('U') - log p('6')
        res_wow_nll = compute_loss_landscape_2d(
            tail_wow,
            inp_wow,
            loss_fn=lambda lg: F.cross_entropy(lg.unsqueeze(0), torch.tensor([best_u], device=device)),
            grid_radius_alpha=2.4,
            grid_radius_beta=2.4,
            n_grid=41,
        )
        # Also evaluate exact margin (logit[U] - logit[6]) across the exact same (d1, d2) plane of margin gradient!
        res_wow_margin = compute_loss_landscape_2d(
            tail_wow,
            inp_wow,
            loss_fn=lambda lg: (lg[best_6] - lg[best_u]),
            grid_radius_alpha=2.4,
            grid_radius_beta=2.4,
            n_grid=41,
        )

    # Save compact .npz and provenance .json
    npz_path = out_dir / "intellect4_surfaces.npz"
    np.savez_compressed(
        npz_path,
        counts_full_43x256=cnt_full,
        energy_full_43x256=nrg_full,
        counts_base_43x256=cnt_base,
        counts_cree_43x256=cnt_cree,
        counts_dakota_43x256=cnt_dakota,
        counts_manim_43x256=cnt_manim,
        router_xy_43x256x2=router_xy,
        router_theta_43x256=router_theta,
        sinkhorn_ffn_43x4x4=sinkhorn_ffn,
        sinkhorn_attn_43x4x4=sinkhorn_attn,
        loss391_alphas=res_391["alphas"],
        loss391_betas=res_391["betas"],
        loss391_surface_41x41=res_391["surface"],
        wow_nll_surface_41x41=res_wow_nll["surface"],
        wow_margin_6_minus_U_41x41=res_wow_margin["surface"],
        **brick_arrays,
    )

    npz_sha = hashlib.sha256(npz_path.read_bytes()).hexdigest()

    meta = {
        "model": "PrimeIntellect/INTELLECT-4",
        "total_parameters": 284_330_000_000,
        "active_parameters_per_token": 13_800_000_000,
        "layers": 43,
        "routed_experts_per_layer": 256,
        "total_routed_experts": 11008,
        "active_routed_experts_per_layer": 6,
        "store_bytes": 67_912_630_272,
        "store_sha256": "2a8e33453322bea68efe7fa2f8fc4f1d30dde7827d50ea94388fb9a33a3584b6",
        "gguf_bytes": 67_893_579_968,
        "gguf_sha256": "7a2330e2df0c3d98a6315be7813d11bcd793e8f86d75f5a8c78824b2c3989ff6",
        "surfaces_npz_sha256": npz_sha,
        "surfaces_npz_bytes": npz_path.stat().st_size,
        "extraction_gpu": torch.cuda.get_device_name(0),
        "extraction_seconds": round(time.time() - t0, 2),
        "calibration_unlocks": {
            "baseline_covered": 10994,
            "cree_1865_unlocked": [[17, 30], [22, 184], [40, 254], [41, 74]],
            "dakota_1890_unlocked": [[41, 230]],
            "manim_rosenfeld_vizing_unlocked": [[20, 90]],
            "multilingual_final_8_unlocked": [[4, 6], [4, 173], [16, 60], [37, 130], [39, 122], [40, 58], [42, 121], [42, 245]],
            "final_covered": 11008,
        },
        "landmark_expert_bricks": brick_svd_meta,
        "landscape_391_multiply": {
            "target_token_id": tok_391_id,
            "target_token_str": id_to_tok.get(tok_391_id, ""),
            "position_index": pos_before_391,
            "differentiated_active_ffn_parameters": 7 * (2048 * 4096 * 3),
            "parity": parity_391,
            "loss_at_theta0": res_391["loss_at_theta0"],
            "loss_min_on_grid": float(np.min(res_391["surface"])),
            "loss_max_on_grid": float(np.max(res_391["surface"])),
            "grad_l2_norm": res_391["grad_l2_norm"],
            "curvature_along_grad_d1": res_391["curvature_along_grad_d1"],
            "hessian_top_orth_eigenvalue_d2": res_391["hessian_top_orth_eigenvalue_d2"],
            "per_expert_grad_norms": res_391["per_expert_grad_norms"],
        },
        "landscape_wow_U_vs_6": {
            "token_U_id": best_u,
            "token_U_str": id_to_tok.get(best_u, ""),
            "token_6_id": best_6,
            "token_6_str": id_to_tok.get(best_6, ""),
            "parity": parity_wow,
            "nll_U_at_theta0": res_wow_nll["loss_at_theta0"],
            "margin_6_minus_U_at_theta0": res_wow_margin["loss_at_theta0"],
            "margin_grad_l2_norm": res_wow_margin["grad_l2_norm"],
            "margin_hessian_top_orth_eigenvalue": res_wow_margin["hessian_top_orth_eigenvalue_d2"],
            "per_expert_grad_norms": res_wow_margin["per_expert_grad_norms"],
        },
    }
    json_path = out_dir / "intellect4_geometry.json"
    json_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"[extract] ALL DONE in {meta['extraction_seconds']}s -> {npz_path} ({npz_path.stat().st_size} B)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
