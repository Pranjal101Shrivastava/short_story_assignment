"""
A small, self-contained *synthetic* re-creation of the LLMVisor idea (arXiv 2608.08382).

IMPORTANT: this is NOT the paper's experiment and the numbers here are NOT the paper's
numbers. The paper profiles real vLLM steps on A100/H100 GPUs. I do not have those GPUs,
so I built a roofline-style step-latency simulator (a Llama-3.1-8B-like model on an
H100-like GPU) and use it to:

  1. fit the LLMVisor piecewise-linear model and the token-count (VTC-style) baseline,
  2. run a feature ablation that the paper does not report (drop p^2, drop context, drop
     the batch term, use one segment instead of two),
  3. measure how fast per-request attribution is compared to tree-ensemble predictors,
  4. compare per-tenant GPU-time accounting (token count vs LLMVisor vs a marginal-cost
     reference that is only computable inside a simulator).

Run:  python scripts/llmvisor_toy_experiment.py      -> results/toy_results.json
"""
import json
import time
from pathlib import Path

import numpy as np
from scipy.optimize import nnls
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
RES.mkdir(exist_ok=True)
rng = np.random.default_rng(7)

# ----------------------------------------------------------- simulated hardware / model
N_PARAMS = 8.0e9                  # Llama-3.1-8B-like
LAYERS, D_MODEL = 32, 4096
KV_BYTES_PER_TOKEN = 2 * LAYERS * 8 * 128 * 2   # K+V, 8 KV heads x 128 dims, bf16 = 128 KiB
PEAK_FLOPS, PEAK_BW = 989e12, 3.35e12           # H100 SXM dense bf16, HBM3
FIXED_OVERHEAD_S = 150e-6                       # kernel launch / scheduler per step
PER_REQ_OVERHEAD_S = 2e-6                       # per-request bookkeeping
NOISE = 0.03                                    # 3 % multiplicative log-normal noise


def step_latency(p, c, noise=True):
    """Ground-truth latency (seconds) of one engine step.
    p[i] = tokens processed for request i this step, c[i] = cached context tokens attended."""
    p = np.asarray(p, float); c = np.asarray(c, float)
    tokens = p.sum()
    flops = 2 * N_PARAMS * tokens + 2 * LAYERS * D_MODEL * np.sum(p * p) + 4 * LAYERS * D_MODEL * np.sum(p * c)
    bytes_moved = 2 * N_PARAMS + KV_BYTES_PER_TOKEN * (c.sum() + tokens)
    eff = 0.72 * tokens / (tokens + 192.0)            # small batches under-use tensor cores
    t = max(flops / (PEAK_FLOPS * eff), bytes_moved / (PEAK_BW * 0.8))
    t += FIXED_OVERHEAD_S + PER_REQ_OVERHEAD_S * len(p)
    if noise:
        t *= rng.lognormal(0.0, NOISE)
    return t


def sample_prefill_batch():
    n = int(rng.integers(1, 48))
    p = np.clip(rng.lognormal(6.5, 1.4, n), 16, 32768).astype(int)
    while p.sum() > 32768 and len(p) > 1:            # token budget per prefill step
        p = p[:-1]
    return p, np.zeros_like(p)


def sample_decode_batch():
    n = int(rng.integers(1, 512))
    c = np.clip(rng.lognormal(7.0, 1.1, n), 16, 16384).astype(int)
    while c.sum() > 480_000 and len(c) > 1:          # ~90 % of a KV-cache budget
        c = c[:-1]
    return np.ones_like(c), c


# ----------------------------------------------------------- models
FEATURES = ["const", "sum_p", "sum_c", "sum_p2", "batch"]


def feats(p, c):
    p = np.asarray(p, float); c = np.asarray(c, float); b = len(p)
    # Eq. (1) of the paper: beta + a1*sum p + a2*sum c + a3*sum p^2 + a4*sum_i |B|
    return np.array([1.0, p.sum(), c.sum(), np.sum(p * p), b * b])


class LLMVisorModel:
    """Two-segment (split on sum_p) non-negative linear model over roofline features."""

    def __init__(self, use=("const", "sum_p", "sum_c", "sum_p2", "batch"), segments=2):
        self.mask = np.array([f in use for f in FEATURES])
        self.segments = segments

    def _fit_one(self, X, y):
        w, _ = nnls(X[:, self.mask], y)
        full = np.zeros(len(FEATURES)); full[self.mask] = w
        return full

    def fit(self, X, y):
        if self.segments == 1:
            self.split = np.inf; self.w = [self._fit_one(X, y)] * 2
            return self
        best = None
        for q in np.linspace(0.1, 0.9, 33):
            s = np.quantile(X[:, 1], q)
            lo, hi = X[:, 1] <= s, X[:, 1] > s
            if lo.sum() < 30 or hi.sum() < 30:
                continue
            w0, w1 = self._fit_one(X[lo], y[lo]), self._fit_one(X[hi], y[hi])
            sse = np.sum((X[lo] @ w0 - y[lo]) ** 2) + np.sum((X[hi] @ w1 - y[hi]) ** 2)
            if best is None or sse < best[0]:
                best = (sse, s, w0, w1)
        _, self.split, w0, w1 = best
        self.w = [w0, w1]
        return self

    def predict(self, X):
        seg = (X[:, 1] > self.split).astype(int)
        return np.einsum("ij,ij->i", X, np.stack([self.w[s] for s in seg]))

    def attribute(self, p, c):
        """Closed-form additive per-request shares that sum to the batch prediction."""
        p = np.asarray(p, float); c = np.asarray(c, float); b = len(p)
        w = self.w[int(p.sum() > self.split)]
        return w[0] / b + w[1] * p + w[2] * c + w[3] * p * p + w[4] * b


class TokenCountModel:
    """VTC-style baseline: latency is linear in the number of tokens processed."""

    def fit(self, X, y):
        A = np.c_[np.ones(len(X)), X[:, 1]]
        self.w, *_ = np.linalg.lstsq(A, y, rcond=None)
        return self

    def predict(self, X):
        return self.w[0] + self.w[1] * X[:, 1]

    def attribute(self, p, c):
        p = np.asarray(p, float)
        return self.w[0] / len(p) + self.w[1] * p


def metrics(y, yhat):
    rel = np.abs(yhat - y) / y
    r2 = 1 - np.sum((y - yhat) ** 2) / np.sum((y - y.mean()) ** 2)
    return {"r2": float(r2), "p50": float(np.quantile(rel, 0.5)),
            "p90": float(np.quantile(rel, 0.9)), "p99": float(np.quantile(rel, 0.99))}


def make_dataset(sampler, n):
    batches = [sampler() for _ in range(n)]
    X = np.array([feats(p, c) for p, c in batches])
    y = np.array([step_latency(p, c) for p, c in batches])
    return batches, X, y


# ----------------------------------------------------------- experiments
def main():
    out = {"note": "Synthetic simulator results, not the paper's numbers."}
    scatter = {}
    for phase, sampler in [("prefill", sample_prefill_batch), ("decode", sample_decode_batch)]:
        batches, X, y = make_dataset(sampler, 4000)
        idx = rng.permutation(len(y)); tr, te = idx[:2800], idx[2800:]   # 70 / 30 split
        lv = LLMVisorModel().fit(X[tr], y[tr]); vtc = TokenCountModel().fit(X[tr], y[tr])
        res = {"LLMVisor": metrics(y[te], lv.predict(X[te])), "TokenCount": metrics(y[te], vtc.predict(X[te]))}
        res["split_sum_p"] = float(lv.split)
        res["coef_segment_low"] = dict(zip(FEATURES, map(float, lv.w[0])))
        res["coef_segment_high"] = dict(zip(FEATURES, map(float, lv.w[1])))
        # ablation
        abl = {}
        variants = {
            "full model": LLMVisorModel(),
            "no p^2 (attention)": LLMVisorModel(use=("const", "sum_p", "sum_c", "batch")),
            "no context (KV I/O)": LLMVisorModel(use=("const", "sum_p", "sum_p2", "batch")),
            "no batch term": LLMVisorModel(use=("const", "sum_p", "sum_c", "sum_p2")),
            "one segment": LLMVisorModel(segments=1),
        }
        for name, m in variants.items():
            m.fit(X[tr], y[tr]); abl[name] = metrics(y[te], m.predict(X[te]))
        abl["token count (VTC-style)"] = res["TokenCount"]
        res["ablation"] = abl
        out[phase] = res
        sel = te[:600]
        scatter[phase] = {"y": (y[sel] * 1e3).tolist(), "lv": (lv.predict(X[sel]) * 1e3).tolist(),
                          "vtc": (vtc.predict(X[sel]) * 1e3).tolist()}
        if phase == "decode":
            decode_models = (lv, vtc, X[tr], y[tr])
        else:
            prefill_models = (lv, vtc)

    # ---- runtime: per-step attribution for a 256-request decode batch
    lv, vtc, Xtr, ytr = decode_models
    p, c = np.ones(256), np.clip(rng.lognormal(7.0, 1.1, 256), 16, 16384)
    x = feats(p, c)[None, :]
    rf = RandomForestRegressor(n_estimators=100, random_state=0, n_jobs=1).fit(Xtr, ytr)
    gb = GradientBoostingRegressor(n_estimators=200, random_state=0).fit(Xtr, ytr)

    def bench(fn, reps):
        fn()
        t0 = time.perf_counter()
        for _ in range(reps):
            fn()
        return (time.perf_counter() - t0) / reps * 1e6

    rt = {
        "LLMVisor attribution (all 256 shares)": bench(lambda: lv.attribute(p, c), 5000),
        "LLMVisor batch prediction": bench(lambda: lv.predict(x), 5000),
        "Gradient boosting (200 trees), batch only": bench(lambda: gb.predict(x), 300),
        "Random forest (100 trees), batch only": bench(lambda: rf.predict(x), 100),
    }
    rf_m = metrics(ytr[:0] if False else ytr, rf.predict(Xtr))  # train fit, for reference only
    out["runtime_us"] = rt
    out["runtime_note"] = "Measured on a laptop CPU (single thread for the forest). Tree models predict only the batch total and give no per-request shares."

    # ---- per-tenant accounting on mixed prefill batches
    lvp, vtcp = prefill_models
    tot = {"marginal-cost reference": np.zeros(2), "LLMVisor": np.zeros(2), "token count": np.zeros(2)}
    tokens = np.zeros(2)
    for _ in range(400):
        na, nb = int(rng.integers(8, 32)), 1
        pa = np.clip(rng.lognormal(5.0, 0.5, na), 16, 1024).astype(int)    # tenant A: chat
        pb = np.clip(rng.lognormal(9.7, 0.3, nb), 8192, 32768).astype(int)  # tenant B: long-document prompts
        p = np.r_[pa, pb]; c = np.zeros_like(p); ten = np.r_[np.zeros(na), np.ones(nb)].astype(int)
        T = step_latency(p, c, noise=False)
        marg = np.array([T - step_latency(np.delete(p, i), np.delete(c, i), noise=False) for i in range(len(p))])
        marg = marg / marg.sum() * T
        for name, sh in [("marginal-cost reference", marg), ("LLMVisor", lvp.attribute(p, c)), ("token count", vtcp.attribute(p, c))]:
            sh = sh / sh.sum() * T
            for k in (0, 1):
                tot[name][k] += sh[ten == k].sum()
        for k in (0, 1):
            tokens[k] += p[ten == k].sum()
    out["tenant_share_of_gpu_time"] = {k: (v / v.sum()).tolist() for k, v in tot.items()}
    out["tenant_share_of_tokens"] = (tokens / tokens.sum()).tolist()
    out["scatter"] = scatter
    (RES / "toy_results.json").write_text(json.dumps(out, indent=1))
    for phase in ("prefill", "decode"):
        print(phase, json.dumps({k: {m: round(v, 4) for m, v in d.items()} for k, d in out[phase]["ablation"].items()}, indent=0))
    print("runtime_us", {k: round(v, 2) for k, v in rt.items()})
    print("tenant shares", out["tenant_share_of_gpu_time"], "tokens", out["tenant_share_of_tokens"])


if __name__ == "__main__":
    main()
