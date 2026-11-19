# Paper notes

## Main paper

**LLMVisor: A Real-Time Latency Attribution Model for Multi-Tenant LLM Serving**
Shuowei Jin\*, Xueshen Liu\* (equal contribution), Jiaxin Shan, Le Xu, Tieying Zhang, Liguang Xie, Z. Morley Mao
University of Michigan and ByteDance · ML for Systems Workshop, NeurIPS 2025 · arXiv [2608.08382](https://arxiv.org/abs/2608.08382) (v1, 9 Aug 2026) · 7 pages

### Problem
- Multi-tenant GPU clusters co-batch requests from many tenants. Throughput improves, but per-tenant usage becomes invisible, and tenants can't reserve or control their share.
- Renting dedicated GPUs wastes hardware on small interactive batches. GPT-J 6B on an A100 reaches only ~0.4% SM utilization at batch size 1 (cited from S³).
- Hardware partitioning (NVIDIA MIG) isolates well but is inflexible for LLM memory footprints.
- **Goal:** "virtualize the inference engine". Tenants reserve fractional GPU time, in the spirit of VMs, cgroups, containers and AWS t3 burst credits. The missing primitive is a **real-time per-request latency attribution model**.

### Why it is hard (five reasons given in the paper)
1. Co-batching couples requests, so their costs are not separable.
2. Prefill is compute-bound and decode is memory-bound.
3. Costs are nonlinear: quadratic attention, KV-cache loads that depend on context, batch-size effects.
4. Throughput shifts with architecture, tensor-parallel layout and hardware.
5. The scheduler runs at ms granularity, so attribution must take µs.

### Taxonomy of prior approaches (§2, related work)
| Approach | Strength | Weakness |
|---|---|---|
| Black-box ML predictors (e.g. random forest, roofline-driven ML) | accurate | not additive per request; too slow (ms) for the scheduling loop |
| Analytical roofline models | interpretable | inaccurate (modeling assumptions, time-varying throughput); no per-request attribution |
| Token-count proxy (VTC, OSDI'24) | cheap, additive | ignores context length and batching, so poor high-percentile accuracy |
| **LLMVisor** | roofline-guided features + fitted coefficients | (see limitations below) |

### Method
- **Requirements:** accuracy, attribution fidelity (non-negative shares that sum to the batch latency; per-tenant usage = sum of that tenant's shares), efficiency.
- **Features per step:** pᵢ = tokens to process (whole prompt in prefill, 1 in decode); cᵢ = context tokens attended (0 in prefill, prior length in decode); |B| = batch size.
- **Model (Eq. 1):** T_B = β + a₁Σpᵢ + a₂Σcᵢ + a₃Σpᵢ² + a₄·(batch term).
  - β: fixed per-batch cost (model-weight I/O)
  - Σp: MLP and causal-attention compute
  - Σc: KV-cache memory traffic
  - Σp²: quadratic self-attention
  - batch term: utilization gain
- **Two segments:** as Σp grows the FFN moves from memory-bound to compute-bound, so each phase gets two coefficient sets. That gives four sets in total (prefill × 2, decode × 2), fitted by **ordinary least squares** on warm-up profiling data.
- **Closed-form additive attribution** comes directly from linearity.
- **Efficiency:** >100× faster than ML predictors such as random forest (µs vs ms). A lightweight prototype runs in vLLM's scheduling path.

### Evaluation (§3, Appendix A)
- vLLM v0.7.3 internal profiler as ground truth.
- 4× H100 SXM 80 GB (TP 1/2/4 = H1/H2/H4) and 8× A100 SXM 80 GB (TP 1/2 = A1/A2).
- Llama 3.1-8B, Qwen 2.5-14B, Qwen 2.5-32B.
- 128–2,048 concurrent requests; total tokens from 4,096 up to 90% of KV-cache capacity; high-variance length mix.
- Metrics: R², relative error at p90 and p99. Baseline: VTC.

### Results ("leaderboard")
**Table 1, prefill** (configs: Llama A1/H1/H4 · Qwen-14B H1/H2/H4 · Qwen-32B A2/H2/H4)

| | A1 | H1 | H4 | H1 | H2 | H4 | A2 | H2 | H4 |
|---|---|---|---|---|---|---|---|---|---|
| VTC R² | .998 | .998 | .995 | 1.000 | .997 | .998 | 1.000 | 1.000 | 1.000 |
| VTC p90 | .08 | .09 | .04 | .03 | **.14**ᵒ | .08 | .02 | .03 | .02 |
| VTC p99 | .50 | .79 | .16 | .09 | **1.24**ᵒ | .57 | .10 | .07 | .11 |
| LLMVisor R² | 1.000 | .999 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| LLMVisor p90 | .03 | **.10**ᵒ | .01 | .02 | .02 | .01 | .01 | .02 | .03 |
| LLMVisor p99 | .14 | **.92**ᵒ | .08 | .08 | .08 | .13 | .05 | .07 | .08 |

ᵒ = outliers marked by the authors. Excluding them, mean error is VTC 0.05/0.30 vs LLMVisor 0.02/0.09 at p90/p99, i.e. **~2.5× / ~3.3×** better.

**Table 2, decode** (configs: Llama A1/H1/**H2** · Qwen-14B H1/H2/H4 · Qwen-32B A2/H2/H4)

| | A1 | H1 | H2 | H1 | H2 | H4 | A2 | H2 | H4 |
|---|---|---|---|---|---|---|---|---|---|
| VTC R² | .947 | .958 | **.778** | .991 | .948 | .938 | .972 | .991 | .992 |
| VTC p90 | .23 | .24 | .42 | .12 | .24 | .27 | .15 | .12 | .11 |
| VTC p99 | .50 | .54 | .88 | .18 | .45 | .63 | .29 | .20 | .31 |
| LLMVisor R² | .974 | .997 | .995 | .998 | .997 | .996 | .979 | .997 | .999 |
| LLMVisor p90 | .10 | .04 | .05 | .04 | .04 | .07 | .11 | .06 | .03 |
| LLMVisor p99 | .16 | .08 | .09 | .06 | .07 | .10 | .16 | .10 | .05 |

Mean p90 is 0.21 → 0.06 (**3.5×**) and mean p99 is 0.44 → 0.10 (**4.4×**). LLMVisor R² is > 0.97 everywhere.

### My assessment
**Strengths:** physics-informed, interpretable features; additivity built into the design; µs runtime; reports tail metrics.

**Gaps:**
- No end-to-end scheduling or fairness outcomes.
- No ablation.
- How β is split and how the regime breakpoint is chosen are not specified.
- Accuracy is not compared with ML predictors (only speed).
- Modern engine features are not covered: chunked prefill, prefix caching, speculative decoding, MoE, disaggregated or quantized KV.
- No discussion of drift or recalibration.
- Possible side-channel concerns if attribution is exposed to tenants.

---

## Companion surveys (the "more survey papers" part)

### Towards Efficient LLM Serving: A Survey on System-Aware KV Cache Optimization
Jiantong Jiang, Peiyu Yang, Rui Zhang, Feng Liu · arXiv [2607.08057](https://arxiv.org/abs/2607.08057) (July 2026)
- **Taxonomy ("sKis"):**
  - *Temporal*, execution and scheduling: KV-centric scheduling; pipelining and overlap; hardware-aware execution such as disaggregated inference and compute offloading.
  - *Spatial*, placement and migration: orchestration across the memory hierarchy (cross-device and intra-GPU); orchestration across compute devices.
  - *Structural*, representation and retention: compression (quantization, low-rank, structural/eviction); retention (allocation and reuse, eviction).
- **Observations:**
  - Structural work dominates memory savings.
  - Temporal methods affect latency most directly, but *tail-latency reporting is sparse*.
  - Energy is under-explored.
  - Every method family trades away some quality.
  - The strongest co-design pattern pairs hardware-aware execution with compute-device orchestration; KV compression is rarely co-designed with other techniques.
- **Leaderboard:** Table 3 lists the average bits per KV element for quantization methods, from SmoothQuant at 8 bits down to roughly 1–2 bits (CQ 1.3, NSNQuant 1.2/2.2, KIVI ~2, CommVQ 2).

### From Tensor Buffer to Distributed Memory Hierarchy: A Survey of KV Cache Management for LLM Serving
Jie Li, Tongyang Wang, Yong Chen · arXiv [2607.02574](https://arxiv.org/abs/2607.02574) (June/July 2026)
- **Four-axis taxonomy:**
  - **A Locality:** local · direct remote · shared store · shared memory
  - **B Lifetime:** per-request · per-session · cross-session · opportunistic · durable
  - **C Ownership:** per-worker · coordinator · distributed · shared memory
  - **D Substrate:** the memory tier or transfer path that holds the KV cache
- **Five archetypes:** local-paged (vLLM, Sarathi-Serve) · disaggregated-pipeline (DistServe, Splitwise) · shared-store (LMCache, Preble) · memory-pool (TraCT) · hybrid-tier (Mooncake, ShadowKV).
- **Seven missing measurements:** MG1 remote-access patterns · MG2 metadata-path costs · MG3 completion/sync overhead · MG4 reuse-distance and lifetime distributions · MG5 prefetchability slack · **MG6 tail-latency attribution** · MG7 public traces.
- **Multi-tenant isolation:** a prefix-cache hit is observably faster, so a shared prefix cache can leak information across tenants.

### Related 2026 systems papers on multi-tenant fairness (non-survey)
- **Token Latency Fairness / FairInference**: Bali, Ponnapalli, Wang, Crooks, Shenker, Zaharia · arXiv [2609.18112](https://arxiv.org/abs/2609.18112). A δ-token fairness guarantee: a well-behaved client's token arrives within d + δ, where d is its isolated latency.
- **Towards Fair Resource Sharing in Agentic LLM Serving**: Lee et al. · arXiv [2611.23558](https://arxiv.org/abs/2611.23558). Defines agent-level fairness as slowdown relative to standalone execution, measured across many LLM calls.
- **DriftSched**: Palaniappan · arXiv [2606.02982](https://arxiv.org/abs/2606.02982). QoS-aware multi-tenant scheduling on L4 GPUs with online recalibration of token-budget estimates.
- **VTC** (Fairness in Serving LLMs): Sheng et al., OSDI 2024. The baseline used by LLMVisor.
