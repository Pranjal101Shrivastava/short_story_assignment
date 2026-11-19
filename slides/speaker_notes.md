# Speaker notes: "Who Pays for the Batch? LLMVisor"

These are the presenter notes embedded in `short_story_deck.pptx`, one section per slide.

## Slide 1: Title

Hi, I'm Pranjal Shrivastava. My short story is about LLMVisor, a paper from Morley Mao's group at the University of Michigan and ByteDance, posted to arXiv in August 2026. It asks a simple question with big consequences: when many customers share one GPU batch, who pays for what? I'll walk through the problem, the model's architecture, the paper's results tables, a small simulation I built to test its design choices, and how it fits with two recent surveys on KV-cache serving and with this year's work on multi-tenant fairness. I'll close with my own take.

## Slide 2: Co-batching makes LLM serving efficient, and opaque

Hosted LLM endpoints batch requests from many customers together, because a GPU serving one request at a time sits almost idle. The paper cites GPT-J 6B on an A100 using about 0.4 percent of its streaming multiprocessors at batch size one. But once requests share a batch, nobody knows how much GPU time each one consumed. That breaks fair quotas, admission control and billing. CPUs solved this decades ago with VMs, cgroups and burst credits. GPUs have MIG partitioning, but it's rigid. LLMVisor proposes a software primitive: real-time, per-request latency attribution that runs inside the scheduler, shown here in blue.

## Slide 3: Why attributing GPU time is hard

The paper gives five reasons this is hard. Requests are coupled. There are two phases with different bottlenecks. Costs are nonlinear: attention grows with the square of prompt length, and decode cost depends on how much KV cache is read. Throughput changes with model, tensor parallelism and hardware. And the scheduler runs every few milliseconds, so attribution must take microseconds. The roofline plot on the left is my illustration. Small-batch decode sits far down the memory-bandwidth slope, while long prefills sit on the compute ceiling. One formula has to cover both.

## Slide 4: A taxonomy of attribution approaches

The paper sorts prior work into three families, and I added LLMVisor as the fourth row. Black-box ML predictors like random forests can be accurate, but they predict only a batch total and take milliseconds. Analytical roofline models are interpretable and fast but often inaccurate, and they give no per-request split. Token-count proxies, made popular by the VTC fair scheduler at OSDI 2024, are cheap and additive but ignore context and batching. LLMVisor takes the physics from the roofline, fits the coefficients from data like an ML model, and stays linear so the shares add up.

## Slide 5: The model: four physical costs, two regimes

Here is the whole model. For each request it tracks p, the tokens processed this step, and c, the cached context it must attend to. Batch latency is a constant beta for streaming weights, plus a term for total tokens processed, which covers MLP compute, plus total context, which covers KV-cache memory traffic, plus the sum of p squared for quadratic self-attention, plus a batch-size term. Because the feed-forward network moves from memory-bound to compute-bound as tokens grow, there are two coefficient sets per phase, so four in total. They're fitted with ordinary least squares on short profiling runs.

## Slide 6: Additivity turns one equation into a billing system

Because the model is a sum of per-request terms, each request's share comes in closed form, and the shares add back to the batch total. Per-tenant usage is just the sum of that tenant's shares. This chart uses coefficients from my toy model. A 14,000-token document takes about two thirds of the step, and the orange slice is quadratic attention, which a token counter would never charge for. The authors report microsecond-scale runtime, more than a hundred times faster than a random forest, and a prototype running inside vLLM's scheduler.

## Slide 7: Evaluation setup

The evaluation runs on vLLM 0.7.3 and uses its internal profiler for ground truth at every step. There are two server types: four H100s with tensor parallelism one, two and four, and eight A100s with tensor parallelism one and two. The models are Llama 3.1 8B and Qwen 2.5 14B and 32B. Workloads range from 128 to 2,048 concurrent requests and push total tokens up to 90 percent of KV-cache capacity. The metrics are R squared and relative error at p90 and p99, against the VTC token-count baseline. I like that they report tails, since tails are what violate SLOs.

## Slide 8: Prefill: both track the trend, LLMVisor fixes the tail

This is Table 1, prefill. Both models have R squared near one, because prefill is dominated by roughly linear MLP compute. The gap is in the tail. Leaving out the two outlier cells, average p90 error falls from 0.05 to 0.02, and p99 from 0.30 to 0.09. The quadratic attention term is what makes the difference. To be fair, LLMVisor has its own bad cell: on Llama 8B on one H100, its p99 error of 0.92 is worse than VTC's.

## Slide 9: Decode: token counting breaks down

Decode is where the baseline really struggles. Every request adds exactly one token per step, so a token counter can't see that one request reads 200 tokens of context and another reads 16,000. VTC's p90 error averages 0.21 and its p99 averages 0.44, reaching 0.88. LLMVisor brings those down to 0.06 and 0.10, which is three and a half and four point four times better.

## Slide 10: Decode fit quality

Looking at R squared for decode makes the point sharper. On Llama 8B with two H100s, VTC's R squared drops to 0.778. It doesn't even capture the overall trend. LLMVisor stays above 0.97 everywhere. The difference is the context term, which captures KV-cache memory traffic.

## Slide 11: Headline: 2.5–4.4× lower tail error

Here's the summary in one chart: two and a half to four point four times lower tail error than token counting, across three models, two GPU generations and five parallelism settings, from a model with a handful of coefficients.

## Slide 12: My synthetic re-run: the same pattern appears

The paper is short and has no ablation, so I built a small synthetic simulator. It models a Llama-8B-like model on an H100-like GPU, with quadratic attention, KV reads, small-batch inefficiency, per-step overhead and three percent jitter. I fit both models on 70 percent of the batches and tested on the rest. To be clear, these are not the paper's numbers, but the pattern matches. Token counting fans out in the tail for long prefills and large-context decodes. The LLMVisor-style model stays on the diagonal, with p99 error around 8 percent in both phases.

## Slide 13: Ablation: which term earns its place?

This is the ablation I wanted, removing one term at a time. In prefill, dropping the p-squared attention term pushes p99 error from 0.08 to 0.31. In decode, dropping the context term pushes it from 0.08 to 0.20, close to plain token counting. The two-segment split and the batch term barely mattered in my simulator. But its efficiency curve is smooth, so I'd treat that as something to check on real GPUs, not a reason to remove them.

## Slide 14: Fast enough for every scheduling step

Speed is the other half of the argument. On my laptop CPU, computing all 256 per-request shares for a decode batch took about five microseconds. A hundred-tree random forest took about 1.3 milliseconds just to predict the batch total, with no per-request split. That's roughly 275 times slower, in line with the paper's claim of more than a hundred times.

## Slide 15: Who pays for quadratic attention?

Finally, does better prediction change the bill? I mixed a chat tenant with short prompts and a document tenant with 8,000 to 32,000-token prompts. Then I compared each accounting method with a marginal-cost reference you can only compute in a simulator. Token counting charges the document tenant 85 percent of GPU time. The reference says 87.1 percent, and the LLMVisor-style model says 86.5. Two points sounds small, but across a fleet it's a steady subsidy from short-prompt users to long-prompt users.

## Slide 16: Two July-2026 surveys: KV cache is the new centre of serving

For context I read two July 2026 surveys on KV-cache serving. Jiang and colleagues organise the field by behaviour. Temporal covers scheduling, overlap and disaggregation. Spatial covers placement across GPU, CPU and SSD. Structural covers quantization, low-rank approximation, eviction and reuse. They note that tail-latency reporting is sparse. Li, Wang and Chen classify more than thirty systems on four axes, locality, lifetime, ownership and substrate, which gives five archetypes from vLLM to Mooncake. Their list of missing measurements includes tail-latency attribution, which is exactly LLMVisor's target.

## Slide 17: KV-cache quantization leaderboard

The structural branch has its own leaderboard. KV-cache quantization methods now store each element at anywhere from 8 bits down to about one or two. This matters for LLMVisor because its context term assumes a fixed memory cost per cached token. Once KV is quantized, offloaded to the CPU or fetched from another node, that cost changes, and the model will need features for where and how the KV cache is stored.

## Slide 18: Fairness is moving from throughput to latency to agents

LLMVisor also sits in a fast-moving line of fairness work. vLLM made continuous batching the default. VTC made weighted token counts the fairness currency. DriftSched re-estimates token budgets at runtime. FairInference, from Shenker, Zaharia and colleagues, guarantees each token arrives within delta of its isolated latency. And November's work on agentic serving argues fairness has to be measured across a whole multi-call agent task. Every one of these needs an accurate, cheap per-request cost. That's why I see LLMVisor less as a scheduler and more as a measurement layer.

## Slide 19: My two cents

My take. I like the physics-informed features: when the model is wrong, you know which cost it misjudged. I like that additivity gives you quotas, admission and billing from one equation, and that it's fast enough for every decode step. What I'd want next: end-to-end scheduling results, not just prediction error. Support for chunked prefill, prefix caching, speculative decoding, MoE and disaggregated KV. Clear rules for splitting beta and choosing the regime boundary. An accuracy comparison with ML predictors. And a plan for drift when engines and drivers change.

## Slide 20: Four takeaways

To wrap up. Co-batching makes serving efficient but opaque, and attribution restores visibility. Token counts are fine on average but fail in the tail, and LLMVisor cuts tail error by two and a half to four point four times. A small, physics-informed linear model is enough when its features match real hardware costs. And the next test is the quantized, tiered, disaggregated KV cache. The article, slides, simulator and figure code are all in my GitHub repository. Thank you.

