# Who Pays for the Batch? LLMVisor and the Missing Accounting Layer of Multi-Tenant LLM Serving

*A practitioner's walk through LLMVisor (arXiv 2608.08382), the 2026 surveys around it, and a small simulation of my own. Architecture and metrics, light on math, plenty of charts, and some opinions.*

**Pranjal Shrivastava** · San José State University · November 2026

![Where LLMVisor sits in a multi-tenant inference engine](../figures/fig01_serving_workflow.png)

---

## The problem nobody bills you for

Every time you call a hosted LLM endpoint, your prompt almost certainly shares a GPU with strangers. Modern engines such as vLLM use *continuous batching*. At every step the scheduler packs requests from many users into one batch, because a GPU working on one request at a time sits mostly idle. The paper quotes a striking number from earlier work: GPT-J 6B on an A100 uses only about **0.4% of the GPU's streaming multiprocessors** at batch size 1.

Co-batching fixes utilization but creates a quieter problem: **once requests share a batch, nobody can say exactly how much of the GPU each one used.** That matters for:

- **Fairness and quotas.** If tenant A reserved 30% of a GPU, how do you know they got it, and not more?
- **Admission control.** Should the scheduler accept this 30K-token prompt now, or will it blow everyone else's latency target?
- **Billing.** Is "price per token" a fair proxy for the GPU time a request actually burned?

Operating systems solved the equivalent problem for CPUs long ago with virtual machines, cgroups, containers and burstable cloud instances. GPUs have hardware partitioning (NVIDIA MIG), but it is rigid and a poor fit for LLM memory footprints. The authors of **LLMVisor** argue that what is missing is a *software* primitive: **a real-time, per-request latency attribution model** that is accurate enough to trust and cheap enough to run inside the scheduler loop.

> **Paper:** *LLMVisor: A Real-Time Latency Attribution Model for Multi-Tenant LLM Serving*. Shuowei Jin, Xueshen Liu (equal contribution), Jiaxin Shan, Le Xu, Tieying Zhang, Liguang Xie, Z. Morley Mao. University of Michigan and ByteDance. ML for Systems Workshop at NeurIPS 2025; arXiv:2608.08382 (August 2026).

The team combines Morley Mao's systems group at Michigan with ByteDance infrastructure engineers, some of whom also built the open-source AIBrix serving stack. That combination shows in the paper: it is short, practical, and written by people who run inference at scale.

---

## Why attributing GPU time is genuinely hard

The paper lists five reasons. I find them the clearest summary of why LLM serving is not "just another web service":

1. **Requests are coupled.** In a batch, costs are shared, so you can't time each request on its own.
2. **Two very different phases.** *Prefill* (reading the prompt) is compute-bound. *Decode* (generating one token at a time) is memory-bound.
3. **Costs are nonlinear.** Self-attention grows quadratically with prompt length. Decode cost depends on how much KV cache must be read and on the batch size.
4. **Hardware and layout matter.** Throughput shifts with model architecture, tensor-parallel degree and GPU generation.
5. **Time budget.** The scheduler runs every few milliseconds, so any attribution has to finish in **microseconds**.

The roofline model makes the phase split concrete. Plot each workload by its arithmetic intensity, meaning FLOPs per byte moved. Decode with a small batch sits far down the memory-bandwidth slope. Prefill of a long prompt sits on the flat compute ceiling.

![Roofline intuition](../figures/fig02_roofline.png)

*Illustration only: I computed these points for a Llama-3.1-8B-like model on H100-like specs. They are not measurements from the paper.*

---

## A taxonomy of approaches

The related-work section of the paper sorts existing approaches to "how long will this take, and whose fault is it?" into a small taxonomy. Here is how I'd summarize it:

![Four approaches to attribution](../figures/fig03_attribution_approaches.png)

- **Black-box ML predictors** (random forests and the like) can be accurate, but they predict a batch *total*. They can't split it into per-request shares, and they take milliseconds to run.
- **Analytical roofline models** divide FLOPs and bytes by hardware peaks. They are interpretable and fast, but often inaccurate, because real GPUs rarely run at peak and throughput varies over time. They also give no per-request split.
- **Token-count proxies**, best known from the **Virtual Token Counter (VTC)** fair-share scheduler (OSDI '24), charge each request in proportion to its tokens. They are cheap and additive, but they ignore context length and batching, so their tail errors are poor.
- **LLMVisor** sits in the middle. It borrows the roofline's physical intuition for its *features*, then *fits* the coefficients from data like an ML model, while staying linear so attribution remains additive and fast.

---

## The LLMVisor architecture

### Three design requirements

The model must be:
1. **Accurate**: predict end-to-end batch latency, including the tails.
2. **Attribution-faithful**: split that latency into non-negative per-request shares that add back up to the total. Per-tenant usage is then simply the sum of that tenant's request shares.
3. **Efficient**: negligible overhead, so it can run at every engine step.

### Four physical costs, one linear form

For each request *i* in the current step, LLMVisor tracks:
- **pᵢ**: tokens to process this step. That is the whole prompt during prefill and 1 during decode.
- **cᵢ**: cached context tokens that must be attended to. This is 0 in prefill and the prompt-so-far in decode.
- **|B|**: the batch size.

The batch latency is then modeled as:

![The LLMVisor model](../figures/fig04_llmvisor_model.png)

Each term stands for a physical cost:
- **β**: fixed per-step costs, chiefly streaming the model weights.
- **Σ pᵢ**: MLP and projection compute.
- **Σ cᵢ**: KV-cache memory traffic.
- **Σ pᵢ²**: quadratic self-attention.
- **Batch-size term**: utilization gains from batching.

As the token count grows, the feed-forward network moves from memory-bound to compute-bound. LLMVisor therefore fits **two coefficient sets per phase**, one for each regime, for **four sets in total**. The coefficients come from **ordinary least squares** on short warm-up profiling runs. There is no deep model and no per-hardware hand-tuning of peak rates.

### Why linearity is the whole trick

Because the equation is a sum of per-request terms, each request's share can be read off in **closed form**: its own *p*, *c*, *p²* contributions plus its portion of the shared terms. Here is what that looks like for one mixed prefill step:

![Additive attribution of one prefill step](../figures/fig05_additive_attribution.png)

*Coefficients from my toy model (see below), not the paper's.* A 14K-token document request takes about two-thirds of the step's latency, and an orange slice of that comes from quadratic attention. A pure token counter would never charge for it.

The authors report that this runs at **microsecond scale**, more than **100× faster** than ML predictors such as random forests. They also say a lightweight prototype runs inside vLLM's scheduling path with negligible overhead.

---

## Evaluation setup

| Item | Setting |
|---|---|
| Engine | vLLM v0.7.3, using its internal profiler for per-step ground truth |
| Hardware | 4× H100 SXM 80 GB (tensor parallel 1/2/4 → H1/H2/H4); 8× A100 SXM 80 GB (TP 1/2 → A1/A2) |
| Models | Llama 3.1-8B, Qwen 2.5-14B, Qwen 2.5-32B |
| Workloads | 128–2,048 concurrent requests; total tokens swept from 4,096 up to 90% of KV-cache capacity; high-variance length mix |
| Metrics | R² of predicted vs measured step latency; relative error at p90 and p99 |
| Baseline | VTC-style linear token-count model (no batch size, no context length) |

I like the metric choice. R² rewards getting the *trend* right. A scheduler gets hurt by the *tail*, the one step in a hundred where the estimate is badly off. Reporting p90 and p99 relative error makes that visible.

---

## Results: the "leaderboard"

### Prefill (Table 1)

![Prefill results](../figures/fig06_prefill_results.png)

Both methods track prefill latency well. VTC's R² is above 0.995 in most configurations, because prefill is dominated by roughly linear MLP compute. The difference shows up in the tails. Leaving out two outlier cells (VTC on Qwen-14B/H2 and LLMVisor on Llama-8B/H1), mean relative error falls from **0.05 → 0.02 at p90** and **0.30 → 0.09 at p99**. That is about **2.5×** and **3.3×** better. The extra ingredient is the **p² term**, which captures quadratic self-attention on long prompts.

To be fair to the baseline: on Llama-8B/H1, LLMVisor's own p99 error (0.92) is worse than VTC's (0.79). That cell is a real weak spot and worth remembering.

### Decode (Table 2)

![Decode results](../figures/fig07_decode_results.png)

Decode is where token counting falls apart. In a decode step every request contributes exactly one token, so a token counter literally can't see how much context each one must read. Averaged over the nine configurations:

- **p90 error:** 0.21 (VTC) → **0.06** (LLMVisor), **3.5×** better
- **p99 error:** 0.44 (VTC) → **0.10** (LLMVisor), **4.4×** better

![Decode R²](../figures/fig08_decode_r2.png)

On Llama-8B with two H100s, VTC's R² drops to **0.778**. It misses even the overall trend. LLMVisor stays above **0.97 R²** in every configuration.

![Headline improvements](../figures/fig09_headline.png)

---

## My own experiment: re-creating the idea in a simulator

The paper is a short workshop paper, and two things I wanted were missing: **an ablation** (which term actually matters?) and a **billing view** (does better prediction change who pays?). I don't have a rack of H100s, so I wrote a small **synthetic roofline simulator**. It models a Llama-3.1-8B-like model on an H100-like GPU, with quadratic attention, KV-cache reads, an efficiency curve for small batches, per-step overhead and 3% random jitter. I then fit an LLMVisor-style model and a token-count baseline on a 70/30 train/test split.

> ⚠️ Everything in this section is **synthetic**. It shows the *mechanism* and does not reproduce the paper's numbers. The code is in `scripts/llmvisor_toy_experiment.py`.

**Predicted vs actual.** The scatter shows the familiar pattern. Token counting does fine on average and fans out badly in the tail: long-prompt prefill batches (top right of the left panel) and large-context decode batches.

![Synthetic predicted-vs-true](../figures/fig10_toy_scatter.png)

**Ablation.** I removed one term at a time:

![Synthetic ablation](../figures/fig11_toy_ablation.png)

- In **prefill**, dropping the **p² attention term** pushes p99 error from 0.08 to 0.31. Plain token counting reaches 0.80.
- In **decode**, the **context (KV-traffic) term** does the heavy lifting. Without it p99 error rises from 0.08 to 0.20, about the same as token counting.
- The **two-segment split** and the **batch-size term** made almost no difference *in my simulator*. My efficiency curve is smooth, and real GPUs have sharper regime changes, so I read this as "check on real hardware" rather than "unnecessary."

**Speed.** On my laptop CPU, computing all 256 per-request shares for a decode batch took about **5 µs**. A 100-tree random forest took about **1.3 ms** just to predict the batch total, roughly 275× slower and too slow for a step-level scheduler. That agrees with the paper's ">100×" claim.

![Synthetic runtime](../figures/fig12_toy_runtime.png)

**Billing.** Finally, I mixed a chat tenant (short prompts) and a long-document tenant (8K–32K-token prompts) into 400 prefill batches. I compared each accounting method against a *marginal-cost reference*: how much each request adds to the step time, which you can only compute inside a simulator.

![Synthetic tenant billing](../figures/fig13_toy_tenant_billing.png)

Token counting charges the long-document tenant **85.0%** of the GPU time. The reference says **87.1%**, and the LLMVisor-style model says **86.5%**. Two percentage points sounds small, but across a large shared fleet it is a steady cross-subsidy from short-prompt users to long-prompt users. It is exactly the kind of thing a fair-share scheduler is supposed to prevent.

---

## The bigger picture: what recent surveys add

LLMVisor is a single short paper, so I read it alongside two **July 2026 surveys** on KV-cache management and a cluster of 2026 work on multi-tenant fairness.

### KV cache is now the main object in LLM serving

![KV cache taxonomies](../figures/fig14_kv_cache_taxonomies.png)

- **Jiang, Yang, Zhang and Liu**, *Towards Efficient LLM Serving: A Survey on System-Aware KV Cache Optimization* (arXiv 2607.08057). They organize the field into three *behaviors*:
  - **Temporal:** KV-centric scheduling, pipelining and overlap, disaggregated prefill/decode, offloading.
  - **Spatial:** placement and migration across GPU, CPU and SSD tiers.
  - **Structural:** quantization, low-rank approximation, eviction, reuse.

  Two of their observations bear directly on LLMVisor. Temporal methods affect latency most directly, *"however, tail latency reporting is sparse."* And every family of methods trades away some quality.
- **Li, Wang and Chen**, *From Tensor Buffer to Distributed Memory Hierarchy: A Survey of KV Cache Management for LLM Serving* (arXiv 2607.02574). They classify 30+ systems on four axes: **locality, lifetime, ownership, substrate**. That yields **five archetypes**: local-paged (vLLM), disaggregated-pipeline (DistServe), shared-store (LMCache), memory-pool and hybrid-tier (Mooncake). Their audit lists seven measurements the community is missing. One of them is literally **"tail-latency attribution"**, the gap LLMVisor targets. They also warn that a shared prefix cache in multi-tenant serving can leak information through timing, because a cache hit is visibly faster.

The structural branch has its own "leaderboard". Here is the compression level reported by KV-cache quantization methods catalogued in the first survey:

![KV quantization leaderboard](../figures/fig15_kv_quant_leaderboard.png)

This matters for LLMVisor. Its **Σ cᵢ** term assumes that reading a cached token costs a fixed amount of memory traffic. Once KV entries are stored at 2 bits, offloaded to the CPU, or fetched from another node, that cost per token changes. An attribution model for 2027-era serving stacks will need features for *where* and *how* the KV cache is stored.

### Fairness is moving from throughput to latency to agents

![Fairness landscape](../figures/fig16_fairness_landscape.png)

- **VTC (OSDI '24)** made weighted token counts the standard fairness currency.
- **DriftSched** (June 2026) re-estimates token budgets from runtime behavior when admission-time estimates turn out wrong.
- **FairInference**, from *Token Latency Fairness* by Bali, Ponnapalli, Wang, Crooks, Shenker and Zaharia (September 2026), promises **δ-token fairness**. A well-behaved client's token arrives at most δ later than it would on a dedicated GPU.
- *Towards Fair Resource Sharing in Agentic LLM Serving* (November 2026) argues that request-level fairness isn't enough for agents. Delays pile up across the many LLM calls in one agent task.

All of these need an accurate, cheap answer to "what did this request cost?" In this landscape LLMVisor looks less like a scheduler and more like a **measurement layer** the others could share.

---

## My two cents

![Two cents](../figures/fig17_two_cents.png)

**What I like**
- **Physics-informed features.** Every coefficient means something: weight streaming, MLP FLOPs, KV bytes, attention, batching. When the model is wrong, you can tell *which* cost it misjudged. A random forest can't tell you that.
- **Additivity is the right design constraint.** Quotas, admission control, billing and what-if planning all come from one equation.
- **It respects the scheduler's time budget.** Microseconds per step means it can run at every decode iteration.
- **The tail metrics are honest.** p90 and p99 relative error is what an SLO-driven operator cares about.

**What I'd want in a follow-up**
- **End-to-end results.** The paper measures prediction error, not scheduling outcomes. Does LLMVisor-based admission actually improve SLO attainment or fairness compared with VTC?
- **Modern engine features.** Chunked prefill (prefill and decode in the same step), prefix caching (context that is shared, so whose cost is it?), speculative decoding, MoE routing and disaggregated KV all strain the four-feature form.
- **Unstated details.** How is the fixed cost β split among requests? How is the boundary between the two regimes chosen? An ablation like the one I sketched above would make the design choices convincing.
- **Accuracy against ML predictors.** The paper compares speed with ML predictors but compares accuracy only with VTC.
- **Drift.** A vLLM upgrade, a driver change or new kernels will move the coefficients. How often does it need re-profiling, and can it recalibrate online?
- **Security.** If attribution shares are visible to tenants, could they leak information about co-tenants, much like the prefix-cache timing channel flagged in the KV survey?

Still, as a building block, I find it compelling. **Fair multi-tenant LLM serving needs a meter before it needs a policy**, and LLMVisor is a credible first version of that meter.

---

## Takeaways

1. **Co-batching makes LLM serving efficient and opaque at the same time.** Per-request attribution gives back visibility without giving up throughput.
2. **Token counts are a decent average and a poor tail estimate.** They miss quadratic attention in prefill and KV traffic in decode. LLMVisor cuts tail error by **2.5–4.4×**.
3. **A small, interpretable linear model is enough** when its features follow the hardware's real costs, and it is fast enough to run on every step.
4. **The KV cache is where serving systems are heading.** Quantized, tiered and disaggregated KV caches will be the next test for any attribution model.

---

## References

1. S. Jin, X. Liu, J. Shan, L. Xu, T. Zhang, L. Xie, Z. M. Mao. *LLMVisor: A Real-Time Latency Attribution Model for Multi-Tenant LLM Serving.* arXiv:2608.08382, 2026 (ML for Systems Workshop, NeurIPS 2025).
2. J. Jiang, P. Yang, R. Zhang, F. Liu. *Towards Efficient Large Language Model Serving: A Survey on System-Aware KV Cache Optimization.* arXiv:2607.08057, 2026.
3. J. Li, T. Wang, Y. Chen. *From Tensor Buffer to Distributed Memory Hierarchy: A Survey of KV Cache Management for LLM Serving.* arXiv:2607.02574, 2026.
4. Y. Sheng, S. Cao, D. Li, B. Zhu, Z. Li, D. Zhuo, J. E. Gonzalez, I. Stoica. *Fairness in Serving Large Language Models (VTC).* OSDI 2024.
5. D. Bali, S. Ponnapalli, Y. Wang, N. Crooks, S. Shenker, M. Zaharia. *Token Latency Fairness: Performance Isolation for Multi-Tenant LLM Serving.* arXiv:2609.18112, 2026.
6. S. Lee et al. *Towards Fair Resource Sharing in Agentic LLM Serving.* arXiv:2611.23558, 2026.
7. K. Palaniappan. *DriftSched: Adaptive QoS-Aware Scheduling under Runtime Token Drift for Multi-Tenant GPU Inference.* arXiv:2606.02982, 2026.
8. W. Kwon et al. *Efficient Memory Management for Large Language Model Serving with PagedAttention (vLLM).* SOSP 2023.
9. Z. Yuan et al. *LLM Inference Unveiled: Survey and Roofline Model Insights.* arXiv:2402.16363, 2024.

*All figures are mine. Figures 6–9 re-plot numbers from LLMVisor's Tables 1–2. Figures 14–15 summarize the cited surveys. Figures 2, 5 and 10–13 come from my own synthetic simulator and are labeled as such.*

*Code, figures and slides: github.com/Pranjal101Shrivastava/short_story_assignment*
