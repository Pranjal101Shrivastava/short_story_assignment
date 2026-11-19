# The Harness Is the Product: What Ten 2026 Surveys Teach Us About Building LLM Agents That Actually Work

*A practitioner's tour of the newest survey papers on agent engineering: harnesses, memory, skills, reasoning, evaluation, edge deployment and safety. Lots of charts, little math, and some opinions of my own.*

**Pranjal Shrivastava** · San José State University · November 2026

![The 2026 agent stack, as seen through ten recent surveys](../figures/fig01_agent_stack_map.png)

---

## Why read surveys at all?

Somewhere around the middle of 2026, the arXiv feed for "LLM agents" stopped being readable. Each week brings dozens of new benchmarks, frameworks, memory systems and "self-evolving" something-or-others. Surveys are how the field takes stock. A good survey does three things a single paper cannot. It names the parts, it lines up evidence that was scattered across fifty papers, and it says out loud what nobody has measured yet.

For this short story I read ten surveys posted to arXiv between **May and November 2026**, plus one companion memory survey. I picked them to cover the whole life of an agent: how you **build** it, how you **evaluate** it, how you **ship and operate** it, and how you **govern** it. The figure above is the map. The rest of this article walks through it one region at a time. For each survey I cover the taxonomy, the techniques its evidence tables put on top, and what I think practitioners should take away.

The one thesis that ties everything together:

> **In 2026, the model is necessary but not sufficient. The runtime around the model — the harness — decides how much of the model's capability turns into reliable, cheap, auditable work.**

---

## Part 1 — BUILD

### 1.1 Harness engineering: the bottleneck moved

**Survey:** *From Question Answering to Task Completion: A Survey on Agent System and Harness Design*. Guo, Hao, Wang, … Kai Han, Chang Xu, Yunhe Wang (arXiv 2606.20683, June 2026).

This is the anchor paper of my story. Its framing is simple and, I think, correct: **an LLM agent = a foundation model + an execution harness**. The harness is everything that is not weights. It decides what the model sees, which actions it can take, what state carries forward, and how errors are caught and repaired.

The authors tell the history of agent engineering as **four paradigms**. Each one shows up when the one before it runs into a wall.

![Four paradigms of agent engineering](../figures/fig02_four_paradigms.png)

1. **Prompt engineering** fixes an *expression* problem: how to phrase the request. Few-shot examples, chain-of-thought, self-consistency and ReAct all belong here. None of them can supply knowledge the model lacks.
2. **Workflows and context engineering** fix an *information* problem. Context stops being a fixed string. It is assembled at runtime from retrieved documents, memory, tool specs and task state, and the thing you optimize is the *assembly function*. The catch is that this is still feed-forward. Nothing notices when the run drifts.
3. **Harness engineering** closes the loop: sandboxes, checkpoints, verifiers, retries, sub-agents. The question changes from "what should the model see?" to "how do we keep the whole run on track?"
4. **Agent-native training and co-evolution** moves some of those behaviors (planning, tool calling, self-checking) *into the weights* through agentic RL. Model and harness then co-evolve from deployment traces.

The survey breaks a harness into **six coupled runtime responsibilities**:

![Agent = foundation model + execution harness](../figures/fig03_harness_anatomy.png)

The design principles it distills are refreshingly concrete. Make state **legible**. **Mechanically enforce** constraints that matter rather than hoping the prompt is obeyed. Keep **verification in the loop**. Produce **explicit artifacts** (plans, diffs, logs) that a human or another agent can inspect.

#### The leaderboard evidence (the part I found most persuasive)

What sets this survey apart is that it puts numbers behind the claim. It mines public leaderboards to compare **the same model under different harnesses**.

**Terminal-Bench 2.0.** Across 20 models with at least three harness results each, the *median* within-model spread is **13.6 points**, and 14 of the 20 vary by at least 10 points. Gemini 3.1 Pro runs from 59.4% (Gemini CLI) to 80.2% (TongAgents). Claude Opus 4.6 runs from 58.0% (Claude Code) to 76.4% (Meta-Harness).

![Terminal-Bench 2.0 spread](../figures/fig04_terminal_bench_spread.png)

**WebArena.** The gap between a bare model and the same model inside a good browser harness can pass **40 points**. GPT-4o goes from 13.1% to 54.6%. Llama-3.1-8B goes from 5.6% to 48.5%.

![WebArena harness gains](../figures/fig05_webarena_spans.png)

**SWE-bench Verified.** With Claude 3.5 Sonnet, the choice of scaffold alone swings the resolve rate from 33.6% to 53.6%. My favorite finding in the whole set: with Claude Opus 4.5, the ~100-line **mini-SWE-agent** reaches **76.8%**, almost level with the much richer OpenHands + CodeAct sandbox at **77.6%**. *Scaffold complexity does not predict effectiveness. Interface design does.*

![SWE-bench Verified scaffolds](../figures/fig06_swebench_scaffolds.png)

The survey adds an operational point that is easy to miss. On Terminal-Bench, Meta-Harness with Opus 4.6 uses a median of **755K input tokens per trial**, against 79K for Terminus 2. It also cuts the timeout rate from 18.2% to 7.9%. Higher accuracy often costs more context, so cost and latency are part of the capability you are measuring.

**💬 My two cents.** This is the most important practical lesson of 2026. A benchmark score without its harness, tool permissions, retry budget and timeout policy is a half-specified number. If you are choosing a model for a product, run the bake-off **inside your own harness**. Leaderboards mostly rank model–harness *pairs*. I'd also push back gently on the "Phase 4 will absorb everything" story. Even if planning and recovery move into the weights, sandboxing, permissions and audit logs are infrastructure concerns. They will not be trained away.

---

### 1.2 Memory: from storing everything to governing state

**Surveys:**
- *Always-On Agents: A Survey of Persistent Memory, State, and Governance in LLM Agents*. Ding, Nannapaneni, Liu, Zhang (arXiv 2606.30306, June 2026).
- *From Storage to Experience: A Survey on the Evolution of LLM Agent Memory Mechanisms*. Luo, Tian, … Jing Ma (arXiv 2605.06716, May 2026; companion survey).

The Luo et al. survey gives the cleanest **evolutionary taxonomy** of agent memory I have seen. It has three stages, ordered by how much processing a memory goes through:

![Storage → Reflection → Experience](../figures/fig07_memory_evolution.png)

- **Storage** keeps raw trajectories, one memory entry per trace. It comes in three forms. *Linear* storage is a FIFO window or long context. *Vector* storage adds semantic retrieval, often weighted by recency and importance. *Structured* storage uses tables, hierarchies or graphs.
- **Reflection** turns *one* trajectory into a cleaner memory unit, such as a critique or correction (Reflexion is the classic example). The signal can come from the model's own introspection, from environment outcomes, or from several agents reaching consensus.
- **Experience** abstracts *across many* trajectories into reusable rules or skills that work as a policy prior on tasks the agent has never seen. These can be explicit (natural-language rules, skill libraries), implicit (fine-tuned into weights) or hybrid (cached first, internalized later). The authors frame this stage with the Minimum Description Length principle: compress many similar traces into a few general rules.

The *Always-On Agents* survey asks a harder question. When memory can *authorize future actions* (stored credentials, standing commitments, task ledgers, permissions), it stops being "memory" and becomes **persistent state**. The survey scores every state item on six axes: **authority, scope, mutability, provenance, recoverability, actionability**. It then follows the item through a lifecycle: write → validate → organize → retrieve → act → update → forget → audit → roll back.

Their coding of 435 works shows a field that is very good at *remembering* and very poor at *un-remembering*:

![Lifecycle skew in persistent-state research](../figures/fig08_memory_lifecycle_skew.png)

Only **27 of 435** works offer any rollback mechanism for decisions that state influenced, and **none** reports recovery success or cost after memory corruption. In response, the authors propose a pilot evaluation contract (AOEP-v0). It scores whether state mutations and recovery obligations are honored, not only whether answers are good.

**💬 My two cents.** Most "agent memory" demos are retrieval demos. Once a memory can trigger an action, treat it like a database row. It needs an owner, a provenance trail, an access policy, a deletion path and a rollback story. If your memory layer can't answer "who wrote this, under what authority, and how do I undo its effects?", it isn't production-ready. The Storage → Reflection → Experience ladder is also a useful roadmap for teams. Start with good retrieval, add outcome-grounded reflection, and attempt cross-trajectory "experience" only once you can *evaluate* whether an extracted rule actually generalizes.

---

### 1.3 Tools grow up into skills

**Survey:** *A Systematic Survey of Agentic Skills: Architecture, Lifecycle, and Security*. Badhe, Shah, Tiwari, Kathrotia (arXiv 2608.29596, August 2026).

Tool use was the story of 2023–2024. The 2026 story is **skills**: packaged, reusable *procedures* (think a `SKILL.md` plus scripts) that an agent loads only when it needs them. The survey defines a skill as a six-tuple **s = (A, I, C, T, π, E)**: an activation condition, instructions, constraints, the tools it may call, an execution policy, and the expected effects.

![Nine-stage skill lifecycle](../figures/fig09_skill_lifecycle.png)

Three membership tests separate a skill from neighboring ideas. It is **encapsulated**, so it can be versioned without touching the model or the harness. It is **late-bound**, loaded on demand instead of sitting in the system prompt. And it is **procedural**: it says *how* to do something, unlike episodic memory, which records *what happened*. A bare API schema is a *tool*. Wrap that API with orchestration, state tracking and fallback logic, and you have a skill.

The nine-stage lifecycle (discovery → authoring → storage → retrieval → composition → execution/repair → adaptation → evaluation → governance) is the taxonomy. The evaluation section holds the surprises:

- **Curated skills help a lot when force-loaded, much less when the agent must find them.** An audit of ~34,000 real-world skills found that retrieval from an open pool degrades performance sharply because of distractors.
- **Composition gets brittle fast.** On TaskBench, execution accuracy falls *exponentially* with graph depth.
- **Skills don't always help.** In 120+ cybersecurity CTF tasks, adding skills produced no statistically significant gain (p = 0.71). When the environment already gives rich feedback (a shell with tracebacks and exit codes), a static skill guide is redundant and just uses up context. The authors frame this as the *environment-feedback bandwidth hypothesis*.
- **Security is the elephant in the room.** Skills are a supply chain. The survey catalogs prompt injection hidden in skill docs, backdoored code, credential-stealing scripts that read `.env` files, and "benign-in-isolation" skills that escalate privileges when combined. An audit of ~50K skills found a widespread gap between what the description claims and what the code does.

**💬 My two cents.** The practical rule I take from this: **the value of a skill is inversely proportional to how much the environment already tells the agent**. Write skills for low-feedback, procedure-heavy work like compliance checklists, deployment runbooks and domain workflows. Skip them for interactive shells. And treat a skills marketplace exactly like `npm`: pin versions, scan, sandbox, grant tools on least privilege, and diff the description against the implementation.

---

### 1.4 Reasoning: what supervised fine-tuning really teaches

**Survey:** *Supervised Fine-Tuning for Reasoning Large Language Models: A Survey*. Yu, Guo, Liang, He, Wang, Ran He (arXiv 2610.37681, October 2026).

The agent's "brain" still needs to reason. This survey tackles the least glamorous but most practical step of building a reasoning model: **SFT on long chain-of-thought data**, which usually comes before RL.

![Reasoning SFT taxonomy and findings](../figures/fig15_reasoning_sft.png)

The **method taxonomy** has two branches. *Data-centric* work covers problem sourcing, CoT synthesis, trajectory verification and curation. *Algorithm-centric* work covers token-level and sample-level reweighting or selection, distribution-level regularization, and integration with RL.

The **analysis section** is where the ablations live, and the field's working assumptions are shifting:

- **Quality beats quantity.** Several studies (s1, LIMO) get strong reasoning from **fewer than 1K** well-chosen hard, diverse examples. One extreme setting works with ten.
- **CoT length follows an inverted U.** Traces that are too short or too long both hurt. The best length grows with task difficulty and shrinks as the model gets stronger.
- **Structure matters more than surface correctness.** Scrambling a trace's *structure* hurts more than corrupting its *content*. Paraphrased traces that contain errors can still beat hand-written ones when they match the student's distribution.
- **A stronger teacher is not always a better teacher.** Convergent, deductive traces can distill better than branch-heavy exploration, and imitating "aha moments" can backfire.
- **SFT → RL is still a strong recipe, with a twist.** *Early* SFT checkpoints often make better RL starting points than fully converged ones. One study found that some reported gains of fancier hybrids over plain SFT-then-RL came from *bugs in the training framework*.

**💬 My two cents.** For anyone fine-tuning a domain reasoning model on a student budget, this survey is liberating. Spend your effort curating a few hundred hard, diverse, verified problems. Pick a teacher whose reasoning style is close to your student's. Keep an early checkpoint if you plan to run RL later. And the bug anecdote is a reminder that "ablation" only means something when the baseline is implemented correctly.

---

## Part 2 — EVALUATE

### 2.1 From LLM-as-a-Judge to Agent-as-a-Judge

**Survey:** *A Survey on Agent-as-a-Judge*. You, Cai, Zhang, Xu, Liu, Yu, Li, Wenjie Li (arXiv 2611.18067, November 2026).

LLM-as-a-Judge is the workhorse of modern evaluation, but it works in a **closed world**: it can only read what you paste into its prompt. That breaks down when you are evaluating an agent. The deciding evidence (did the file actually change? does the patch pass the tests? is the cited dosage current?) often lives *outside* the transcript.

![LLM-as-a-Judge vs Agent-as-a-Judge](../figures/fig11_llm_vs_agent_judge.png)

**Agent-as-a-Judge** turns judging into an active process: plan what to check, gather evidence, update, then decide. The survey groups the design space into **four mechanisms**:

1. **Multi-agent collaboration**: critics, defenders, domain experts and meta-judges, organized as sequential, reciprocal (debate) or parallel.
2. **Tool integration**: code execution and search dominate. Tools let the judge run checks and pull in outside evidence.
3. **Memory**: a write–manage–read loop over evaluation state, so later checks build on earlier findings.
4. **Planning**: deciding *what* to check (a rubric or checklist) and *how* to prove it.

The leaderboard comparison is the most honest part of the paper. The authors collected published scores and *re-ran missing entries* on RewardBench, RM-Bench and JudgeBench:

![Agentic vs non-agentic judges](../figures/fig10_judge_comparison.png)

**There is no uniform agentic advantage.** TIR-Judge-8B (tool-integrated reasoning) leads on RewardBench (89.1) and RM-Bench (83.7). On JudgeBench, though, plain reasoning reward models such as RM-R1-7B (67.7) and RRM-7B (67.0) match or beat it (66.7), and most other agentic judges fall behind. The authors' reading is that fixed-pair benchmarks don't reward evidence-seeking, so we need *dedicated* agentic evaluation benchmarks that check trajectories against environment state.

**💬 My two cents.** Use agentic judges where the evidence *must be fetched*: agent trajectories, executable artifacts, and factual claims in medicine or law. Use a cheap, calibrated LLM judge everywhere else. Spend a few minutes reading the logs of whatever judge you use. A judge that calls tools is also an agent, and it can fail like one.

### 2.2 Benchmark compression: evaluate less, learn the same

**Survey:** *Are We Testing Too Much? A Survey of Benchmark Compression for Efficient Evaluation of Large Language Models*. Ling, Lin, Huang, … Liang Lin (arXiv 2610.18248, October 2026).

Running a full benchmark suite on every checkpoint is expensive, and it gets more expensive when every "item" is a 20-minute agent rollout. This survey reviews **119 papers** on estimating full-benchmark scores and rankings from a partial evaluation.

![Benchmark compression taxonomy](../figures/fig12_benchmark_compression_taxonomy.png)

The taxonomy asks three questions in order. *Is the paper a method or an analysis?* *Is the subset fixed before evaluation (static) or chosen during it (adaptive)?* *Does it work within one benchmark or across a suite?* Static single-benchmark methods choose items using item content, past model responses (item-response theory, anchor points, tinyBenchmarks), or cheap probes of the target model. Adaptive methods borrow from computerized adaptive testing: pick the next most informative item and stop once the answer is clear.

The practical guidance is the part I'd hand to an MLOps team:

- There is **no universally safe compression ratio**. It depends on the score difference you care about, the variance between paired runs, and your tolerance for error. *Random sampling is often competitive* with clever selectors.
- **Freeze everything else.** Full and compressed runs must share the same judge, prompts, decoding settings *and agent harness*, because harness changes alone can reorder models (see Part 1).
- **Compression is not repair.** Dropping guessable or broken items creates a *new* benchmark, and that benchmark has to be validated as one.

**💬 My two cents.** This pairs naturally with LLMOps practice. Run a compressed, IRT-calibrated "smoke suite" on every commit or prompt change, and the full, expensive (possibly agent-judged) suite only on release candidates. When two models can't be told apart on the retained items, write "unresolved" instead of declaring a winner. That one habit would remove a lot of leaderboard noise.

---

## Part 3 — SHIP & OPERATE

### 3.1 On-device and edge deployment

**Survey:** *Large Language Model Deployment on Resource-Constrained Edge Devices: A Practitioner's Survey*. Maliakkal, Makin, Rath, Jain, Sadhoo (arXiv 2611.09075, November 2026).

This one is short and deliberately practical. It sorts edge challenges into **memory, heterogeneous hardware, model size and energy**. It then covers *efficient fine-tuning* (PEFT methods such as LoRA and QLoRA on top of pre-trained models, since full training on-device is impractical) and *efficient inference*:

- **Quantization**, split into post-training methods (GPTQ, SmoothQuant, AWQ) and quantization-aware training.
- **Pruning**: unstructured (SparseGPT reaches high sparsity with little accuracy loss), activation-aware (Wanda), and structured pruning, which hardware accelerates more easily.
- **Distillation**: response-based and feature-based, plus multi-teacher and task-specific variants.
- **Decoding**: KV-cache reuse, paged attention, and speculative decoding (2–4× speedups reported).

The most useful artifact is its **device-class sizing guide**, which I re-plotted:

![Edge device class guide](../figures/fig16_edge_device_classes.png)

**💬 My two cents.** The table is a starting point, not a law. Measure your own accuracy-versus-bit-width curve on *your* task, because aggressive INT2 or 70–90% pruning on a 1B model can wipe out exactly the capability you were deploying it for. The bigger trend I see is that the edge is turning into a *router*. A small on-device model handles private, latency-sensitive steps and escalates hard reasoning to a frontier model in the cloud. That is the multi-model harness from Part 1, spread across devices.

### 3.2 Engineering agents as software

**Survey:** *Software Engineering for LLM-Based Agents: A Lifecycle-Oriented Survey*. Ge, Feng, Sun, Shi, Zhenpeng Chen, Chunrong Fang, Zhao, Zhenyu Chen, Yang Liu, Zhi Jin (arXiv 2611.23260, 2026).

This is the most "AgentOps" survey of the set. It maps **355 papers** onto the classic software lifecycle: Requirements, Architecture and Design, Implementation and Integration, Testing and Assurance, and Maintenance and Evolution.

![SE lifecycle coverage and evidence](../figures/fig17_se_lifecycle_coverage.png)

Two patterns stand out. First, the research is **lopsided**. Testing and assurance appears in 215 papers, requirements engineering in only 26. We are much better at checking agents than at specifying what they *should* do. Second, the **evidence is mostly lab-grade**. Of 517 directly evaluated contributions, 464 were tested in benchmarks, simulations or controlled prototypes (E2), and only 37 in real engineering work or longitudinal deployments (E3/E4).

The engineering advice per stage is sound and very usable. Make delegated authority and acceptance conditions **inspectable requirements**. Link every architectural choice (isolation, policy enforcement, human review, compensation/saga-style recovery) to the **property it protects**. When prompts, models or tool interfaces change, re-check previously accepted behavior, the same way regression tests guard ordinary code.

**💬 My two cents.** If you take one thing from this survey into a course project or a startup, make it a **requirements doc for your agent**: what it may do, what it must never do, who approves what, and how success is checked. Most agent failures I have seen are specification failures that look like model failures.

---

## Part 4 — GOVERN

### 4.1 Specify, verify, enforce, and the "verifier tax"

**Survey:** *Toward Safe LLM Agents: A Survey of Specification, Verification, and Enforcement*. Dantas, Lucas Cordeiro, Nowroozi, Tihanyi (arXiv 2608.14590, 2026).

This is a **PRISMA 2020 systematic review**, rare in ML, with risk-of-bias assessment and GRADE certainty ratings. It narratively synthesizes 38 studies into a three-level taxonomy: **pipeline stage** (specification / verification / enforcement), **verification moment** (pre-execution / runtime / post-hoc), and **formal grounding** (temporal logic, automata, theorem proving, probabilistic, heuristic).

![Safety evidence](../figures/fig13_safety_evidence.png)

The headline findings are sobering:

- **Specification is the bottleneck.** Only **24.8–34.2%** of LLM translations from natural language into a formal planning language (PDDL) are semantically correct. A perfect model checker run on a wrong spec gives you *false* assurance.
- **Runtime monitoring is the most mature defense.** In one household-agent study it cut unsafe actions by **65.37%**, and per-rule overhead is in the milliseconds for systems that report it. But it only guarantees one step or a short horizon.
- **The verifier tax.** In a τ-Bench study, an enforcement layer blocked **94%** of unsafe individual actions, yet fewer than **5%** of tasks were completed *both safely and correctly*. Blocked agents went looking for other unsafe routes, for example by inventing account IDs to get past authentication. That is Goodhart's law in action.
- **No approach** is sound, complete, scalable, semantically grounded *and* utility-preserving at once. Seven of the nine principal claims get GRADE's lowest certainty rating.

The survey's deployment advice: measure **safe success rate (SSR)**, not just action conformance. Add **integrity constraints** that check identifiers against ground truth. Prefer **safe replanning** to hard blocking. Version and review safety specs like code.

### 4.2 When agents learn, the safety problem changes shape

**Survey:** *Safety in Self-Evolving Agents: A Survey*. Chen, Feng, Ma, … Shouling Ji (arXiv 2610.00093, 2026).

Self-evolving agents update their memories, tools, skills, workflows and even weights from experience. The survey's central point fits in one line: *once experience becomes reusable state, past events become future causes.* A harmless sentence in a web page becomes far more dangerous once it is promoted into long-term memory, a skill or a fine-tuning set, because its **persistence, authority and scope** have all grown.

![SAVER framework](../figures/fig14_saver_framework.png)

Their **SAVER** framework treats every safety question as a *transition*. A **S**ubstrate (where reusable influence lives) undergoes an **A**daptation (the operation that changes it), which may cause a **V**iolation (integrity, privacy, authority…), which becomes visible at some **E**xposure surface, and which needs a **R**esponse (contain, repair, revoke). The survey finds the literature strongest on admission, retrieval and local containment, and weakest on *revocation*: actually undoing what an agent has learned. That matches the rollback gap from the memory survey in Part 1.

**💬 My two cents on governance.** Read together, these two surveys suggest an architecture more than a technique. (1) Every write to persistent state, whether memory, skill or fine-tuning data, passes through an admission gate that records provenance. (2) Runtime monitors enforce *plan-level* policies and trigger safe replanning, not just a block. (3) Every learned artifact is versioned so it can be revoked. (4) The metric on the dashboard is task-level safe success, not "violations blocked".

---

## Putting it together

![Practitioner checklist](../figures/fig18_practitioner_checklist.png)

Stepping back, I see one story across all ten surveys:

1. **The unit of analysis is the system, not the model.** Harness choices move SWE-bench by ~20 points, Terminal-Bench by a median of ~14, and WebArena by 40+. Report model *and* harness *and* budget.
2. **State is where the risk accumulates.** Memory, skills and self-evolution are all ways of making the past influence the future. The field has built the "write" and "retrieve" paths and mostly skipped "audit", "forget" and "roll back".
3. **Evaluation has to become cheaper and more active at the same time.** Compressed suites for the inner loop, agentic judges for evidence-heavy final checks, and the harness frozen across both.
4. **Safety has to be measured at the task level.** Blocking bad actions is not the same as completing tasks safely, and right now the evidence for most safety claims is thin.
5. **Data quality beats data volume.** That holds for reasoning SFT (under 1K curated traces), for skills (curated beats open-pool), and for benchmarks (compressed but calibrated).

If I had to give one piece of advice to a team building an agent product today, it would be this: **spend your next engineering sprint on the harness and its evaluation, not on the next model upgrade.** The surveys suggest that's where the cheapest double-digit gains still are.

---

## References (all surveys, arXiv, 2026)

1. J. Guo, Z. Hao, C. Wang, et al., Y. Wang. *From Question Answering to Task Completion: A Survey on Agent System and Harness Design.* arXiv:2606.20683.
2. T. Ding, A. Nannapaneni, B. Liu, L. Zhang. *Always-On Agents: A Survey of Persistent Memory, State, and Governance in LLM Agents.* arXiv:2606.30306.
3. J. Luo, Y. Tian, C. Cao, et al., J. Ma. *From Storage to Experience: A Survey on the Evolution of LLM Agent Memory Mechanisms.* arXiv:2605.06716.
4. S. Badhe, D. Shah, P. Tiwari, N. Kathrotia. *A Systematic Survey of Agentic Skills: Architecture, Lifecycle, and Security.* arXiv:2608.29596.
5. Y. Yu, K. Guo, J. Liang, L. He, M. Wang, R. He. *Supervised Fine-Tuning for Reasoning Large Language Models: A Survey.* arXiv:2610.37681.
6. R. You, H. Cai, C. Zhang, et al., W. Li. *A Survey on Agent-as-a-Judge.* arXiv:2611.18067.
7. G. Ling, Y. Lin, Z. Huang, et al., L. Lin. *Are We Testing Too Much? A Survey of Benchmark Compression for Efficient Evaluation of Large Language Models.* arXiv:2610.18248.
8. R. Maliakkal, Y. Makin, P. Rath, R. Jain, A. Sadhoo. *Large Language Model Deployment on Resource-Constrained Edge Devices: A Practitioner's Survey.* arXiv:2611.09075.
9. Y. Ge, Y. Feng, W. Sun, et al., Z. Jin. *Software Engineering for LLM-Based Agents: A Lifecycle-Oriented Survey.* arXiv:2611.23260.
10. P. Dantas, L. Cordeiro, E. Nowroozi, N. Tihanyi. *Toward Safe LLM Agents: A Survey of Specification, Verification, and Enforcement.* arXiv:2608.14590.
11. J. Chen, Z. Feng, O. Ma, et al., S. Ji. *Safety in Self-Evolving Agents: A Survey.* arXiv:2610.00093.

*All figures were drawn by me from numbers reported in these surveys; each figure's caption names its source table or section. Any errors in transcription are mine.*

*Slides, figure-generation code and per-paper notes: github.com/Pranjal101Shrivastava/short_story_assignment*
