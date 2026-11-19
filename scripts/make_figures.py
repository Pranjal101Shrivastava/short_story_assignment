"""
Figures for the LLMVisor short story.

Paper numbers (figs 6-9) are transcribed from Tables 1-2 of
  Jin, Liu, Shan, Xu, Zhang, Xie, Mao. "LLMVisor: A Real-Time Latency Attribution Model
  for Multi-Tenant LLM Serving." arXiv:2608.08382 (NeurIPS 2025 ML for Systems workshop).
Toy-simulation figures (figs 10-13) read results/toy_results.json, produced by
scripts/llmvisor_toy_experiment.py, and are labelled "synthetic".

Run:  python scripts/make_figures.py
"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "figures"; OUT.mkdir(exist_ok=True)
TOY = json.loads((ROOT / "results" / "toy_results.json").read_text())

SURFACE, INK, INK2, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8984", "#e4e3df"
C = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
T = {0: "#dbe8f8", 1: "#fbe1d6", 2: "#d3f0e5", 3: "#fbecc9", 4: "#f9e2eb", 6: "#e1ddf7", 7: "#f8dada"}
VTC_C, LV_C = C[1], C[0]          # baseline = orange, LLMVisor = blue, everywhere

plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.titlecolor": INK, "axes.titleweight": "bold",
    "axes.titlesize": 13.5, "axes.spines.top": False, "axes.spines.right": False,
})


def save(fig, name, source):
    fig.text(0.01, 0.005, f"Source: {source}  |  Figure: P. Shrivastava", fontsize=8, color=MUTED)
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", pad_inches=0.25); plt.close(fig); print("wrote", name)


def box(ax, x, y, w, h, text, fc, fs=10, bold=False, color=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.006,rounding_size=0.02", fc=fc, ec=fc))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color,
            weight="bold" if bold else "normal", linespacing=1.3)


def arrow(ax, x1, y1, x2, y2, color=INK2, lw=1.6, style="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=14, color=color,
                                 lw=lw, shrinkA=2, shrinkB=2, linestyle=ls))


def canvas(w=12, h=6):
    fig, ax = plt.subplots(figsize=(w, h)); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); return fig, ax


def grid(ax, axis="y"):
    ax.grid(axis=axis, color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0)


# ---------------------------------------------------------------- paper tables (transcribed)
PREFILL_CFG = ["Llama-8B\nA1", "Llama-8B\nH1", "Llama-8B\nH4", "Qwen-14B\nH1", "Qwen-14B\nH2", "Qwen-14B\nH4",
               "Qwen-32B\nA2", "Qwen-32B\nH2", "Qwen-32B\nH4"]
PRE = {"vtc_r2": [0.998, 0.998, 0.995, 1.000, 0.997, 0.998, 1.000, 1.000, 1.000],
       "vtc_p90": [0.08, 0.09, 0.04, 0.03, 0.14, 0.08, 0.02, 0.03, 0.02],
       "vtc_p99": [0.50, 0.79, 0.16, 0.09, 1.24, 0.57, 0.10, 0.07, 0.11],
       "lv_r2": [1.000, 0.999, 1.000, 1.000, 1.000, 1.000, 1.000, 1.000, 1.000],
       "lv_p90": [0.03, 0.10, 0.01, 0.02, 0.02, 0.01, 0.01, 0.02, 0.03],
       "lv_p99": [0.14, 0.92, 0.08, 0.08, 0.08, 0.13, 0.05, 0.07, 0.08]}
DECODE_CFG = ["Llama-8B\nA1", "Llama-8B\nH1", "Llama-8B\nH2", "Qwen-14B\nH1", "Qwen-14B\nH2", "Qwen-14B\nH4",
              "Qwen-32B\nA2", "Qwen-32B\nH2", "Qwen-32B\nH4"]
DEC = {"vtc_r2": [0.947, 0.958, 0.778, 0.991, 0.948, 0.938, 0.972, 0.991, 0.992],
       "vtc_p90": [0.23, 0.24, 0.42, 0.12, 0.24, 0.27, 0.15, 0.12, 0.11],
       "vtc_p99": [0.50, 0.54, 0.88, 0.18, 0.45, 0.63, 0.29, 0.20, 0.31],
       "lv_r2": [0.974, 0.997, 0.995, 0.998, 0.997, 0.996, 0.979, 0.997, 0.999],
       "lv_p90": [0.10, 0.04, 0.05, 0.04, 0.04, 0.07, 0.11, 0.06, 0.03],
       "lv_p99": [0.16, 0.08, 0.09, 0.06, 0.07, 0.10, 0.16, 0.10, 0.05]}


# ================================================================ 01 workflow
def f01():
    fig, ax = canvas(13, 5.6)
    ax.text(0.5, 0.95, "Where LLMVisor sits in a multi-tenant inference engine", ha="center", fontsize=15, weight="bold")
    for i, (t, c) in enumerate([("Tenant A\nchat app", 0), ("Tenant B\nRAG / long docs", 1), ("Tenant C\ncoding agent", 2)]):
        box(ax, 0.02, 0.62 - i * 0.22, 0.13, 0.16, t, T[c], fs=10, bold=True)
        arrow(ax, 0.15, 0.70 - i * 0.22, 0.21, 0.48)
    box(ax, 0.21, 0.28, 0.11, 0.40, "Request\nqueue", "#f0efec", fs=11, bold=True)
    ax.add_patch(FancyBboxPatch((0.37, 0.12), 0.6, 0.72, boxstyle="round,pad=0.006,rounding_size=0.02", fc="none", ec=MUTED, lw=1.2, ls="--"))
    ax.text(0.67, 0.80, "Inference engine (e.g. vLLM)", ha="center", fontsize=11, color=INK2, weight="bold")
    box(ax, 0.40, 0.50, 0.17, 0.20, "Scheduler\n(every step:\nwho joins the batch?)", T[3], fs=10, bold=True)
    box(ax, 0.40, 0.17, 0.17, 0.22, "LLMVisor\nper-request latency\nshares in µs", C[0], fs=10.5, bold=True, color="white")
    box(ax, 0.66, 0.50, 0.28, 0.20, "Executor (GPU)\nprefill: compute-bound\ndecode: memory-bound", T[6], fs=10)
    box(ax, 0.66, 0.17, 0.28, 0.22, "Per-tenant ledger\nGPU-time used vs reserved\n→ admission · billing · what-if", T[2], fs=10)
    arrow(ax, 0.32, 0.55, 0.40, 0.60); arrow(ax, 0.57, 0.60, 0.66, 0.60)
    arrow(ax, 0.485, 0.39, 0.485, 0.50, style="<|-|>"); arrow(ax, 0.57, 0.28, 0.66, 0.28)
    arrow(ax, 0.80, 0.39, 0.80, 0.50, style="<|-", ls="--", color=MUTED)
    ax.text(0.805, 0.445, "quota feedback", fontsize=8.5, color=MUTED)
    save(fig, "fig01_serving_workflow.png", "redrawn after LLMVisor Fig. 1 (arXiv 2608.08382)")


# ================================================================ 02 roofline
def f02():
    P, L, D, KVB = 8e9, 32, 4096, 131072
    peak, bw = 989e12, 3.35e12
    def ai(p, c):
        p = np.asarray(p, float); c = np.asarray(c, float)
        fl = 2 * P * p.sum() + 2 * L * D * np.sum(p * p) + 4 * L * D * np.sum(p * c)
        by = 2 * P + KVB * (c.sum() + p.sum())
        return fl / by, fl
    x = np.logspace(-0.5, 4, 300)
    fig, ax = plt.subplots(figsize=(11, 5.2))
    ax.plot(x, np.minimum(peak, bw * x) / 1e12, color=INK, lw=2)
    ridge = peak / bw
    ax.axvline(ridge, color=GRID, lw=1, ls="--"); ax.text(ridge * 1.08, 30, f"ridge ≈ {ridge:.0f} FLOP/byte", color=INK2, fontsize=9.5)
    pts = [("decode, batch 1, 2K ctx", [1], [2048], C[1]), ("decode, batch 64, 2K ctx", [1] * 64, [2048] * 64, C[3]),
           ("decode, batch 256, 512 ctx", [1] * 256, [512] * 256, C[4]), ("prefill, 1 × 512 tokens", [512], [0], C[2]),
           ("prefill, 8 × 2K tokens", [2048] * 8, [0] * 8, C[0])]
    for name, p, c, col in pts:
        a, _ = ai(p, c); y = min(peak, bw * a) / 1e12
        ax.scatter([a], [y], s=110, color=col, zorder=3, edgecolor=SURFACE, lw=2, label=name)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(0.5, 2000)
    ax.set_xlabel("arithmetic intensity (FLOPs per byte moved)"); ax.set_ylabel("attainable TFLOP/s")
    ax.set_title("Roofline intuition: decode lives on the memory slope, prefill on the compute roof", loc="left")
    ax.legend(frameon=False, fontsize=9.5, loc="lower right"); grid(ax, "both")
    save(fig, "fig02_roofline.png", "illustration: Llama-3.1-8B-like model on H100-like specs (989 TFLOP/s, 3.35 TB/s)")


# ================================================================ 03 approaches
def f03():
    rows = ["Black-box ML predictor\n(e.g. random forest)", "Analytical roofline\n(FLOPs & bytes ÷ peaks)",
            "Token-count proxy\n(VTC, OSDI '24)", "LLMVisor\n(roofline-guided, fitted)"]
    cols = ["Accurate\n(incl. tails)", "Additive per-\nrequest shares", "µs-scale, fits in\nscheduler loop", "Interpretable"]
    M = [[2, 0, 0, 0], [1, 0, 2, 2], [1, 2, 2, 2], [2, 2, 2, 2]]
    sym = {0: ("✗", C[7], T[7]), 1: ("~", "#9a6b00", T[3]), 2: ("✓", C[5], T[2])}
    fig, ax = canvas(12, 5.4)
    ax.text(0.5, 0.95, "Four ways to answer \"how much GPU time did this request cost?\"", ha="center", fontsize=15, weight="bold")
    for j, c in enumerate(cols):
        ax.text(0.36 + j * 0.16 + 0.07, 0.80, c, ha="center", va="center", fontsize=10.5, weight="bold", color=INK)
    for i, r in enumerate(rows):
        y = 0.62 - i * 0.16
        box(ax, 0.02, y, 0.31, 0.13, r, C[0] if i == 3 else "#f0efec", fs=10, bold=True, color="white" if i == 3 else INK)
        for j in range(4):
            s, col, bg = sym[M[i][j]]
            box(ax, 0.36 + j * 0.16, y, 0.14, 0.13, "", bg)
            ax.text(0.36 + j * 0.16 + 0.07, y + 0.065, s, ha="center", va="center", fontsize=20, color=col, weight="bold")
    ax.text(0.5, 0.02, "✓ yes   ~ partly   ✗ no  —  my reading of the paper's related-work section (§2)", ha="center", fontsize=9.5, color=INK2, style="italic")
    save(fig, "fig03_attribution_approaches.png", "LLMVisor §2 (related work), author's synthesis")


# ================================================================ 04 model
def f04():
    fig, ax = canvas(13, 6.2)
    ax.text(0.5, 0.95, "The LLMVisor model: four physical costs, one linear form, two regimes", ha="center", fontsize=15, weight="bold")
    ax.text(0.5, 0.83, "T(batch) = β + a₁·Σ pᵢ + a₂·Σ cᵢ + a₃·Σ pᵢ² + a₄·(batch-size term)",
            ha="center", fontsize=15, color=INK, family="DejaVu Sans Mono")
    terms = [("β", "fixed per-step cost\n(loading model weights)", 6), ("Σ pᵢ", "tokens processed\n→ MLP & projection FLOPs", 0),
             ("Σ cᵢ", "cached context tokens\n→ KV-cache memory traffic", 3), ("Σ pᵢ²", "quadratic self-attention\n(long prompts)", 1),
             ("|B|", "batch size\n→ utilisation gain", 2)]
    for i, (k, d, ci) in enumerate(terms):
        x = 0.03 + i * 0.193
        box(ax, x, 0.52, 0.175, 0.17, k, C[ci], fs=15, bold=True, color="white")
        box(ax, x, 0.33, 0.175, 0.16, d, T[ci], fs=9.6)
    box(ax, 0.03, 0.08, 0.30, 0.17, "Two coefficient sets per phase\n(memory-bound vs compute-bound,\nsplit on Σ pᵢ) → 4 sets total", "#f0efec", fs=10)
    box(ax, 0.355, 0.08, 0.30, 0.17, "Fit once with ordinary least\nsquares on short warm-up\nprofiling runs", "#f0efec", fs=10)
    box(ax, 0.68, 0.08, 0.29, 0.17, "Linear in per-request sums\n→ closed-form additive shares\n→ µs-scale per step", "#f0efec", fs=10)
    save(fig, "fig04_llmvisor_model.png", "LLMVisor Eq. (1) and §2.1")


# ================================================================ 05 additive decomposition (toy coefficients)
def f05():
    w = TOY["prefill"]["coef_segment_low"]
    reqs = [("chat 180 tok", 180), ("chat 420 tok", 420), ("code 1.5K", 1500), ("RAG 6K", 6000), ("doc 14K", 14000)]
    b = len(reqs)
    comp = {"β share": [w["const"] / b] * b, "Σp (MLP)": [w["sum_p"] * p for _, p in reqs],
            "Σp² (attention)": [w["sum_p2"] * p * p for _, p in reqs], "batch term": [w["batch"] * b] * b}
    fig, ax = plt.subplots(figsize=(11, 4.8))
    left = np.zeros(b); cols = [C[6], C[0], C[1], C[2]]
    for (k, v), col in zip(comp.items(), cols):
        if max(v) <= 0:
            continue
        v = np.array(v) * 1e3
        ax.barh(range(b), v, left=left, color=col, height=0.6, label=k, edgecolor=SURFACE, lw=1.5); left += v
    for i, t in enumerate(left):
        ax.text(t + 0.3, i, f"{t:.1f} ms  ({t / left.sum() * 100:.0f}% of step)", va="center", fontsize=10, color=INK)
    ax.set_yticks(range(b), [r[0] for r in reqs]); ax.set_xlim(0, left.max() * 1.45)
    ax.set_xlabel("attributed share of the step's latency (ms)")
    ax.set_title("Additive attribution of one co-batched prefill step (synthetic coefficients)", loc="left")
    ax.legend(frameon=False, ncol=1, fontsize=9.5, loc="lower right"); grid(ax, "x")
    save(fig, "fig05_additive_attribution.png", "toy model fitted in scripts/llmvisor_toy_experiment.py (synthetic)")


# ================================================================ 06 / 07 paper results
def err_fig(D, cfg, name, title, src):
    fig, axes = plt.subplots(1, 2, figsize=(14, 4.9), sharex=True)
    x = np.arange(len(cfg)); w = 0.38
    for ax, m, lab in [(axes[0], "p90", "p90 relative error"), (axes[1], "p99", "p99 relative error")]:
        v1, v2 = D[f"vtc_{m}"], D[f"lv_{m}"]
        ax.bar(x - w / 2, v1, w, color=VTC_C, label="VTC (token count)"); ax.bar(x + w / 2, v2, w, color=LV_C, label="LLMVisor")
        for i in range(len(x)):
            ax.text(x[i] - w / 2, v1[i] + 0.01, f"{v1[i]:.2f}", ha="center", fontsize=7.5, color=INK2)
            ax.text(x[i] + w / 2, v2[i] + 0.01, f"{v2[i]:.2f}", ha="center", fontsize=7.5, color=INK)
        ax.set_xticks(x, cfg, fontsize=8.5); ax.set_title(lab, loc="left", fontsize=12); grid(ax)
    axes[0].legend(frameon=False, fontsize=9.5)
    fig.suptitle(title, x=0.01, ha="left", fontsize=14.5, weight="bold", y=1.03)
    fig.text(0.5, -0.04, "A = A100 SXM, H = H100 SXM; digit = tensor-parallel size.  Lower is better.", ha="center", fontsize=9.5, color=INK2)
    fig.tight_layout(); save(fig, name, src)


def f06():
    err_fig(PRE, PREFILL_CFG, "fig06_prefill_results.png", "Prefill: both fit the trend, but LLMVisor's tail errors are far smaller",
            "LLMVisor Table 1 (arXiv 2608.08382)")


def f07():
    err_fig(DEC, DECODE_CFG, "fig07_decode_results.png", "Decode: token counting breaks down; LLMVisor stays within ~10% at p99",
            "LLMVisor Table 2 (arXiv 2608.08382)")


def f08():
    fig, ax = plt.subplots(figsize=(11, 4.6))
    x = np.arange(9)
    for i in x:
        ax.plot([i, i], [DEC["vtc_r2"][i], DEC["lv_r2"][i]], color=GRID, lw=5, zorder=1)
    ax.scatter(x, DEC["vtc_r2"], s=110, color=VTC_C, zorder=3, label="VTC (token count)", edgecolor=SURFACE, lw=2)
    ax.scatter(x, DEC["lv_r2"], s=110, color=LV_C, zorder=3, label="LLMVisor", edgecolor=SURFACE, lw=2)
    ax.annotate("R² = 0.778\nVTC misses even the trend", (2, 0.778), (3.0, 0.80), fontsize=9.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=MUTED))
    ax.set_xticks(x, DECODE_CFG, fontsize=8.5); ax.set_ylim(0.75, 1.01); ax.set_ylabel("R² (decode step latency)")
    ax.set_title("Decode goodness-of-fit: LLMVisor > 0.97 in every configuration", loc="left")
    ax.legend(frameon=False, loc="lower right"); grid(ax)
    save(fig, "fig08_decode_r2.png", "LLMVisor Table 2")


def f09():
    groups = ["prefill p90", "prefill p99", "decode p90", "decode p99"]
    vtc = [0.05, 0.30, 0.21, 0.44]; lv = [0.02, 0.09, 0.06, 0.10]
    fig, ax = plt.subplots(figsize=(11, 4.6)); x = np.arange(4); w = 0.36
    ax.bar(x - w / 2, vtc, w, color=VTC_C, label="VTC (token count)"); ax.bar(x + w / 2, lv, w, color=LV_C, label="LLMVisor")
    for i in x:
        ax.text(i - w / 2, vtc[i] + 0.01, f"{vtc[i]:.2f}", ha="center", fontsize=10)
        ax.text(i + w / 2, lv[i] + 0.01, f"{lv[i]:.2f}", ha="center", fontsize=10, weight="bold")
        ax.text(i, max(vtc[i], lv[i]) + 0.06, f"{vtc[i] / lv[i]:.1f}× lower", ha="center", fontsize=10.5, color=LV_C, weight="bold")
    ax.set_xticks(x, groups); ax.set_ylim(0, 0.58); ax.set_ylabel("mean relative error across configs")
    ax.set_title("Headline: 2.5–4.4× lower tail error than token counting", loc="left")
    ax.legend(frameon=False, loc="upper left"); grid(ax)
    save(fig, "fig09_headline.png", "LLMVisor §3.2–3.3 (prefill averages exclude the two marked outliers)")


# ================================================================ 10-13 toy
def f10():
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
    for ax, ph in zip(axes, ["prefill", "decode"]):
        s = TOY["scatter"][ph]; y = np.array(s["y"])
        ax.scatter(y, s["vtc"], s=10, color=VTC_C, alpha=0.55, label="token count")
        ax.scatter(y, s["lv"], s=10, color=LV_C, alpha=0.65, label="LLMVisor-style")
        lim = [0, y.max() * 1.05]; ax.plot(lim, lim, color=INK, lw=1)
        ax.set_xlim(lim); ax.set_ylim(lim); ax.set_xlabel("simulated true step latency (ms)"); ax.set_ylabel("predicted (ms)")
        r = TOY[ph]
        ax.set_title(f"{ph}:  p99 err {r['TokenCount']['p99']:.2f} → {r['LLMVisor']['p99']:.2f}", loc="left", fontsize=12.5)
        grid(ax, "both")
    axes[0].legend(frameon=False, markerscale=2.5)
    fig.suptitle("My synthetic re-run: predicted vs true step latency on held-out batches (30% test split)",
                 x=0.01, ha="left", fontsize=14, weight="bold", y=1.03)
    fig.tight_layout(); save(fig, "fig10_toy_scatter.png", "synthetic roofline simulator, scripts/llmvisor_toy_experiment.py — not the paper's data")


def f11():
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    for ax, ph in zip(axes, ["prefill", "decode"]):
        a = TOY[ph]["ablation"]; names = list(a.keys()); v = [a[n]["p99"] for n in names]
        cols = [LV_C if n == "full model" else (VTC_C if "token" in n else "#9ec5f4") for n in names]
        ax.barh(range(len(v)), v, color=cols, height=0.6)
        for i, val in enumerate(v):
            ax.text(val + max(v) * 0.01, i, f"{val:.3f}", va="center", fontsize=9.5)
        ax.set_yticks(range(len(v)), names, fontsize=10); ax.invert_yaxis(); ax.set_xlim(0, max(v) * 1.2)
        ax.set_xlabel("p99 relative error (lower is better)"); ax.set_title(ph, loc="left", fontsize=12.5); grid(ax, "x")
    fig.suptitle("Ablation (my addition): which term earns its place?", x=0.01, ha="left", fontsize=14.5, weight="bold", y=1.03)
    fig.tight_layout(); save(fig, "fig11_toy_ablation.png", "synthetic simulator — the paper does not report an ablation")


def f12():
    rt = TOY["runtime_us"]; names = list(rt.keys()); v = [rt[n] for n in names]
    fig, ax = plt.subplots(figsize=(11, 4.2))
    cols = [LV_C, LV_C, C[3], C[7]]
    ax.barh(range(len(v)), v, color=cols, height=0.55)
    for i, val in enumerate(v):
        ax.text(val * 1.15, i, f"{val:,.1f} µs", va="center", fontsize=10.5, weight="bold" if i < 2 else "normal")
    ax.set_xscale("log"); ax.set_xlim(1, 2e4); ax.set_yticks(range(len(v)), names, fontsize=10); ax.invert_yaxis()
    ax.axvline(1000, color=MUTED, ls="--", lw=1)
    ax.set_xlabel("time per call (µs, log scale); dashed line = 1 ms")
    ax.set_title(f"Attribution cost per scheduling step: ~{v[3] / v[0]:.0f}× faster than a random forest", loc="left")
    grid(ax, "x"); save(fig, "fig12_toy_runtime.png", "measured on a laptop CPU, scripts/llmvisor_toy_experiment.py")


def f13():
    sh = TOY["tenant_share_of_gpu_time"]; tok = TOY["tenant_share_of_tokens"]
    names = ["share of tokens", "token-count accounting", "LLMVisor-style accounting", "marginal-cost reference"]
    vals = [tok[1], sh["token count"][1], sh["LLMVisor"][1], sh["marginal-cost reference"][1]]
    fig, ax = plt.subplots(figsize=(11, 4.4))
    cols = [MUTED, VTC_C, LV_C, INK]
    for i, v in enumerate(vals):
        ax.plot([78, v * 100], [i, i], color=GRID, lw=2, zorder=1)
        ax.scatter([v * 100], [i], s=160, color=cols[i], zorder=3, edgecolor=SURFACE, lw=2)
        ax.text(v * 100 + 0.25, i, f"{v * 100:.1f}%", va="center", fontsize=11, weight="bold")
    ax.set_xlim(78, 90); ax.set_yticks(range(4), names); ax.invert_yaxis()
    ax.set_xlabel("share of GPU time charged to the long-document tenant (%)")
    ax.set_title("Who pays for quadratic attention? Token counting under-charges long prompts", loc="left")
    grid(ax, "x"); save(fig, "fig13_toy_tenant_billing.png", "synthetic simulator, 400 mixed prefill batches (chat tenant + long-document tenant)")


# ================================================================ 14 KV taxonomies
def f14():
    fig, ax = canvas(13.5, 6.4)
    ax.text(0.5, 0.96, "Context from two July-2026 surveys: the KV cache is now a first-class serving object", ha="center", fontsize=14.5, weight="bold")
    ax.text(0.24, 0.86, "Jiang et al. (2607.08057): behaviour view", ha="center", fontsize=11.5, weight="bold", color=C[0])
    dims = [("TEMPORAL\nexecution & scheduling", "KV-centric scheduling · pipelining &\noverlap · disaggregated prefill/decode ·\ncompute offloading", 0),
            ("SPATIAL\nplacement & migration", "GPU↔CPU↔SSD hierarchy ·\nintra-GPU memory · cross-device\nKV orchestration", 2),
            ("STRUCTURAL\nrepresentation & retention", "quantization · low-rank ·\neviction · allocation & reuse", 3)]
    for i, (t, d, ci) in enumerate(dims):
        y = 0.62 - i * 0.25
        box(ax, 0.02, y, 0.19, 0.19, t, C[ci], fs=8.8, bold=True, color="white")
        box(ax, 0.22, y, 0.26, 0.19, d, T[ci], fs=9)
    ax.text(0.76, 0.86, "Li et al. (2607.02574): systems view", ha="center", fontsize=11.5, weight="bold", color=C[6])
    axes_ = [("A  Locality", "local · direct remote · shared store · shared memory"), ("B  Lifetime", "request · session · cross-session · opportunistic · durable"),
             ("C  Ownership", "per-worker · coordinator · distributed · shared memory"), ("D  Substrate", "HBM · host DRAM · SSD · RDMA · CXL …")]
    for i, (t, d) in enumerate(axes_):
        y = 0.71 - i * 0.105
        box(ax, 0.52, y, 0.13, 0.085, t, C[6], fs=9.5, bold=True, color="white")
        box(ax, 0.66, y, 0.33, 0.085, d, T[6], fs=8.2)
    arch = ["local-paged\n(vLLM)", "disagg-pipeline\n(DistServe)", "shared-store\n(LMCache)", "memory-pool\n(TraCT)", "hybrid-tier\n(Mooncake)"]
    ax.text(0.76, 0.24, "→ five archetypes", ha="center", fontsize=10.5, weight="bold", color=INK)
    for i, a in enumerate(arch):
        box(ax, 0.525 + i * 0.094, 0.08, 0.082, 0.13, a, "#f0efec", fs=8)
    ax.text(0.5, 0.005, "Both surveys flag sparse tail-latency reporting; Li et al. list \"tail-latency attribution\" as a missing measurement (MG6).",
            ha="center", fontsize=9.5, color=INK2, style="italic")
    save(fig, "fig14_kv_cache_taxonomies.png", "Jiang et al. arXiv 2607.08057 Fig. 2; Li et al. arXiv 2607.02574 Tables 2–6")


def f15():
    data = [("NSNQuant", 1.2), ("CQ", 1.3), ("QAQ", 2.25), ("CacheGen", 2.4), ("KIVI", 2.0), ("CommVQ", 2.0), ("SKVQ", 2.25),
            ("OTT", 2.5), ("SQuat", 3.1), ("ChanMix", 3.1), ("ZipCache", 3.2), ("FlexGen", 4.0), ("QoQ", 4.0),
            ("Atom", 4.25), ("KVQuant", 4.3), ("GEAR", 4.4), ("SmoothQuant", 8.0)]
    data.sort(key=lambda d: d[1])
    fig, ax = plt.subplots(figsize=(11, 5.2))
    ax.barh(range(len(data)), [d[1] for d in data], color=C[2], height=0.65)
    for i, (n, b) in enumerate(data):
        ax.text(b + 0.1, i, f"{b:g}", va="center", fontsize=9)
    ax.axvline(16, color=MUTED); ax.set_yticks(range(len(data)), [d[0] for d in data], fontsize=9.5)
    ax.set_xlim(0, 9); ax.set_xlabel("average bits per KV element (BF16 baseline = 16)")
    ax.set_title("KV-cache quantization leaderboard: from 8 bits down to ~1–2 bits", loc="left")
    grid(ax, "x")
    save(fig, "fig15_kv_quant_leaderboard.png", "Jiang et al., arXiv 2607.08057, Table 3 (ranges at midpoint; for 'a/b' settings the lower one)")


def f16():
    fig, ax = canvas(13, 5.4)
    ax.text(0.5, 0.95, "Multi-tenant LLM serving: from sharing throughput to attributing every microsecond", ha="center", fontsize=14.5, weight="bold")
    ax.plot([0.04, 0.96], [0.55, 0.55], color=GRID, lw=3)
    ev = [(0.08, "2023", "vLLM (PagedAttn)", "continuous batching makes\nco-batching the default", 6),
          (0.25, "OSDI '24", "VTC", "fair share by weighted\ntoken counts", 1),
          (0.42, "Jun 2026", "DriftSched", "re-estimates token budgets\nfrom runtime drift", 3),
          (0.59, "Aug 2026", "LLMVisor", "roofline-guided, additive\nper-request latency shares", 0),
          (0.76, "Sep 2026", "FairInference", "δ-token latency\nisolation guarantee", 2),
          (0.92, "Nov 2026", "Agent-level fairness", "slowdown across multi-call\nagent tasks", 7)]
    for x, d, t, s, ci in ev:
        ax.scatter([x], [0.55], s=220, color=C[ci], zorder=3, edgecolor=SURFACE, lw=2)
        ax.text(x, 0.66, d, ha="center", fontsize=10, color=INK2)
        box(ax, x - 0.075, 0.27, 0.15, 0.2, "", T.get(ci, "#f0efec"))
        ax.text(x, 0.42, t, ha="center", va="center", fontsize=9.5, weight="bold", color=INK)
        ax.text(x, 0.33, s, ha="center", va="center", fontsize=8.2, color=INK2, linespacing=1.3)
    ax.text(0.5, 0.08, "Accurate per-request cost is the shared primitive: fairness, isolation and billing all need it.",
            ha="center", fontsize=10.5, color=INK2, style="italic")
    save(fig, "fig16_fairness_landscape.png", "arXiv 2309.06180, Sheng et al. OSDI'24, 2606.02982, 2608.08382, 2609.18112, 2611.23558")


def f17():
    fig, ax = canvas(13, 6.0)
    ax.text(0.5, 0.95, "My two cents on LLMVisor", ha="center", fontsize=16, weight="bold")
    ax.text(0.25, 0.85, "What I like", ha="center", fontsize=13, weight="bold", color=C[5])
    ax.text(0.75, 0.85, "What I'd want next", ha="center", fontsize=13, weight="bold", color=C[7])
    good = ["Physics-informed features: every term maps to\na real cost (FLOPs, KV bytes, attention, batching)",
            "Additive by construction → billing, quotas and\nadmission all fall out of one equation",
            "µs-scale: cheap enough for every decode step",
            "Honest metric choice: p90/p99, not just R²"]
    want = ["End-to-end scheduler results (SLO hits, fairness),\nnot only prediction error",
            "Chunked prefill, prefix caching, speculative decoding,\nMoE, disaggregated KV — all break the 4-feature form",
            "How β and the regime split are assigned/chosen;\nan ablation of each term",
            "Comparison of accuracy (not just speed) vs ML predictors;\ndrift handling when vLLM or drivers change"]
    for i, t in enumerate(good):
        box(ax, 0.03, 0.66 - i * 0.165, 0.44, 0.14, t, T[2], fs=10)
    for i, t in enumerate(want):
        box(ax, 0.53, 0.66 - i * 0.165, 0.44, 0.14, t, T[7], fs=10)
    save(fig, "fig17_two_cents.png", "author's assessment")


if __name__ == "__main__":
    for f in [f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16, f17]:
        f()
