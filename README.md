# Who Pays for the Batch?
### LLMVisor and the missing accounting layer of multi-tenant LLM serving

**Short Story Assignment (individual)** · Pranjal Shrivastava · San José State University · November 2026

This repository contains my short story on **LLMVisor** (arXiv [2608.08382](https://arxiv.org/abs/2608.08382)), an LLMOps / LLM-serving paper from the University of Michigan and ByteDance. I read it alongside two 2026 surveys on KV-cache serving and recent multi-tenant fairness work. The repo includes:

- **Medium article**, written from scratch, with 17 figures
- **Slide deck** (`.pptx` and `.pdf`) with speaker notes
- **Paper notes**: taxonomy, leaderboard tables, my assessment
- **Synthetic simulator** that re-creates the paper's idea and adds an ablation the paper does not include

![Where LLMVisor sits](figures/fig01_serving_workflow.png)

---

## 📌 Submission links

| Deliverable | Link |
|---|---|
| GitHub repository (this page) | https://github.com/Pranjal101Shrivastava/short_story_assignment |
| Medium article | _add after publishing_: `https://medium.com/@<handle>/...` |
| SlideShare presentation | _add after uploading_: `https://www.slideshare.net/...` |

---

## 📄 The paper

> **LLMVisor: A Real-Time Latency Attribution Model for Multi-Tenant LLM Serving**
> Shuowei Jin, Xueshen Liu, Jiaxin Shan, Le Xu, Tieying Zhang, Liguang Xie, Z. Morley Mao
> University of Michigan & ByteDance · ML for Systems Workshop @ NeurIPS 2025 · arXiv 2608.08382 (Aug 2026)

**Problem.** Continuous batching packs requests from many tenants into one GPU batch. That is good for throughput, but it hides how much GPU time each request used. Without that number you can't do fair quotas, SLO-aware admission or accurate billing.

**Idea.** A *roofline-guided, piecewise-linear* latency model over four physically meaningful features:

| Term | Physical cost |
|---|---|
| β | fixed per-step cost (weight streaming) |
| Σ pᵢ | tokens processed (MLP compute) |
| Σ cᵢ | cached context (KV-cache memory traffic) |
| Σ pᵢ² | quadratic self-attention |
| batch term | utilization gain from batching |

The model has two coefficient sets per phase (memory-bound vs compute-bound) and is fitted by least squares on warm-up profiles. Because it is linear, each request's share of the step latency has a closed form, and the shares add up to the total. It runs in microseconds per scheduling step.

**Results** (vLLM 0.7.3; Llama 3.1-8B, Qwen 2.5-14B/32B; A100/H100; TP 1/2/4), against the token-count baseline VTC:

| Phase | p90 relative error | p99 relative error | R² |
|---|---|---|---|
| Prefill | 0.05 → **0.02** (≈2.5×) | 0.30 → **0.09** (≈3.3×) | both ≈ 1.0 |
| Decode | 0.21 → **0.06** (3.5×) | 0.44 → **0.10** (4.4×) | VTC as low as 0.778; LLMVisor > 0.97 |

![Headline](figures/fig09_headline.png)

Full tables, the taxonomy of prior approaches, and companion-survey notes are in [`papers/paper_notes.md`](papers/paper_notes.md).

---

## 🧪 My addition: a synthetic re-creation, ablation and billing study

The paper has no ablation and no billing analysis, so I wrote a small **roofline-based step-latency simulator**. It models a Llama-3.1-8B-like model on an H100-like GPU with quadratic attention, KV reads, small-batch inefficiency, per-step overhead and 3% jitter. On it I fit an LLMVisor-style model and a token-count baseline, using a 70/30 train/test split.

> These results are **synthetic**. They illustrate the mechanism and do not reproduce the paper's measurements.

| Experiment | Finding |
|---|---|
| Accuracy | p99 error: token count **0.80 → 0.08** (prefill), **0.21 → 0.08** (decode) |
| Ablation | Prefill depends on the **p²** term (p99 0.08 → 0.31 without it). Decode depends on the **context** term (0.08 → 0.20). The second segment and the batch term made little difference in this smooth simulator |
| Runtime | ~**5 µs** for all 256 per-request shares vs ~**1.3 ms** for a 100-tree random forest (batch total only), about 275× |
| Billing | Long-document tenant's share of GPU time: token count **85.0%**, LLMVisor-style **86.5%**, marginal-cost reference **87.1%** |

| | |
|---|---|
| ![](figures/fig11_toy_ablation.png) | ![](figures/fig13_toy_tenant_billing.png) |

---

## 📚 Companion surveys and related work

| Paper | Why it's here | arXiv |
|---|---|---|
| *Towards Efficient LLM Serving: A Survey on System-Aware KV Cache Optimization* (Jiang, Yang, Zhang, Liu) | temporal / spatial / structural taxonomy; KV-quantization leaderboard; notes that tail latency is rarely reported | [2607.08057](https://arxiv.org/abs/2607.08057) |
| *From Tensor Buffer to Distributed Memory Hierarchy: A Survey of KV Cache Management for LLM Serving* (Li, Wang, Chen) | 4-axis taxonomy, 5 archetypes, lists "tail-latency attribution" as a missing measurement | [2607.02574](https://arxiv.org/abs/2607.02574) |
| *Token Latency Fairness* (Bali, …, Shenker, Zaharia) | δ-token latency-isolation guarantee | [2609.18112](https://arxiv.org/abs/2609.18112) |
| *Towards Fair Resource Sharing in Agentic LLM Serving* (Lee et al.) | agent-level fairness across multi-call tasks | [2611.23558](https://arxiv.org/abs/2611.23558) |
| *DriftSched* (Palaniappan) | runtime recalibration of token-budget estimates | [2606.02982](https://arxiv.org/abs/2606.02982) |
| *Fairness in Serving LLMs* (VTC, Sheng et al.) | the baseline LLMVisor compares against | OSDI 2024 |

![KV cache taxonomies](figures/fig14_kv_cache_taxonomies.png)

---

## 📂 Repository contents

```
short_story_assignment/
├── README.md
├── article/
│   ├── medium_article.md          ← full Medium article (renders on GitHub with figures)
│   └── medium_article.html        ← same article with hosted image URLs, ready to paste/import into Medium
├── slides/
│   ├── short_story_deck.pptx      ← 20-slide deck (upload to SlideShare)
│   ├── short_story_deck.pdf       ← PDF export
│   └── speaker_notes.md           ← presenter notes for every slide
├── papers/
│   └── paper_notes.md             ← paper summary, transcribed result tables, survey notes, assessment
├── figures/                       ← 17 figures used in the article and deck
├── results/
│   └── toy_results.json           ← output of the synthetic experiment
└── scripts/
    ├── llmvisor_toy_experiment.py ← simulator, model fitting, ablation, runtime, billing
    ├── make_figures.py            ← all figures (paper tables + simulator results)
    └── build_deck.js              ← builds the .pptx and speaker notes
```

## 🔁 Reproduce

```bash
pip install numpy scipy scikit-learn matplotlib
python scripts/llmvisor_toy_experiment.py      # -> results/toy_results.json
python scripts/make_figures.py                 # -> figures/*.png
npm install pptxgenjs@3.12.0 && node scripts/build_deck.js   # -> slides/
```

---

## ✅ Assignment checklist

| Requirement | Where |
|---|---|
| Recent paper from strong authors on an LLMOps / LLM-development topic | LLMVisor (Aug 2026; Z. Morley Mao's group + ByteDance infrastructure team) |
| Summarize the main taxonomy (various approaches) | Article § "A taxonomy of approaches"; `papers/paper_notes.md`; fig 3; KV-survey taxonomies in fig 14 |
| Explain the important techniques on the leaderboard | Paper Tables 1–2 (figs 6–9); KV-quantization leaderboard (fig 15) |
| Add more survey content | Two July-2026 KV-cache serving surveys + 2026 fairness papers |
| Focus on architecture, ablations, metrics rather than math | Architecture (figs 1, 4, 5), metrics (p90/p99, R²), my ablation (fig 11) |
| Original article written from scratch, many visuals, my own two cents | `article/medium_article.md` (~3,600 words, 17 figures, "My two cents" section, fig 17) |
| Slide deck explaining the short story | `slides/short_story_deck.pptx` / `.pdf` |
| Public GitHub repo with a proper README | this repository |
| Medium and SlideShare links | Submission links table above |

---

*All text and figures are my own. Figures 6–9 re-plot numbers from the LLMVisor paper. Figures 14–15 summarize the cited surveys. Figures 2, 5 and 10–13 come from my own simulator and are labeled as synthetic.*
