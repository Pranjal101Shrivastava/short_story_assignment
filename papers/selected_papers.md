# Selected survey papers (May – November 2026)

**Selection window.** This assignment was prepared on 18 Nov 2026. "Last 3–6 months" therefore means roughly mid-May to mid-November 2026. Ten of the eleven papers fall inside that window. The memory companion (2605.06716, 7 May 2026) is about ten days older, and I kept it because its taxonomy is the clearest one available for agent memory.

**How I found them.** I ran title searches on arXiv for "survey" combined with agents, memory, evaluation, reasoning, tool use, safety, prompting, on-device, LLMOps and context engineering, sorted by newest first. I also checked the curated list in `aishwaryanr/awesome-generative-ai-guide` (research_updates/survey_papers.md) and ran a web search for 2026 agent surveys. From about 60 candidate surveys I shortlisted these using four criteria:

1. **Coverage of the LLM application lifecycle**: build → evaluate → ship/operate → govern. The assignment specifically encourages LLMOps, evaluation and on-device topics.
2. **Evidence, not just taxonomy.** I preferred surveys that consolidate leaderboard numbers or ablation-style findings (harness spreads, judge re-runs, GRADE-rated safety claims).
3. **Author groups with a track record** in the area. Examples: Yunhe Wang / Chang Xu / Kai Han (harness), Wenjie Li (Agent-as-a-Judge), Ran He / Jian Liang (reasoning SFT), Liang Lin (benchmark compression), Lucas Cordeiro (formal verification, safety), Shouling Ji (security), Zhi Jin / Yang Liu / Zhenyu Chen (software engineering).
4. **Interesting to a practitioner**, with at least one finding that changes how you would build something.

| # | Topic | Survey | Authors | arXiv | Lifecycle stage |
|---|---|---|---|---|---|
| 1 | AI engineering / agents | From Question Answering to Task Completion: A Survey on Agent System and Harness Design | Jianyuan Guo, Zhiwei Hao, … Kai Han, Shiqi Wang, Chang Xu, Yunhe Wang | [2606.20683](https://arxiv.org/abs/2606.20683) | Build |
| 2 | Memory | Always-On Agents: A Survey of Persistent Memory, State, and Governance in LLM Agents | Tianyu Ding, Aditya Nannapaneni, Bingfan Liu, Ling Zhang | [2606.30306](https://arxiv.org/abs/2606.30306) | Build / Govern |
| 2b | Memory (companion) | From Storage to Experience: A Survey on the Evolution of LLM Agent Memory Mechanisms | Jinghao Luo, Yuchen Tian, … Ruichao Yang, Jing Ma | [2605.06716](https://arxiv.org/abs/2605.06716) | Build |
| 3 | Tool use / skills | A Systematic Survey of Agentic Skills: Architecture, Lifecycle, and Security | Sanket Badhe, Deep Shah, Priyanka Tiwari, Nehal Kathrotia | [2608.29596](https://arxiv.org/abs/2608.29596) | Build / Govern |
| 4 | Reasoning / LLM development | Supervised Fine-Tuning for Reasoning Large Language Models: A Survey | Yongcan Yu, Kuangpu Guo, Jian Liang, Lingxiao He, Meng Wang, Ran He | [2610.37681](https://arxiv.org/abs/2610.37681) | Build |
| 5 | Evaluation | A Survey on Agent-as-a-Judge | Runyang You, Hongru Cai, Caiqi Zhang, Qiancheng Xu, Meng Liu, Tiezheng Yu, Yongqi Li, Wenjie Li | [2611.18067](https://arxiv.org/abs/2611.18067) | Evaluate |
| 6 | Evaluation / LLMOps | Are We Testing Too Much? A Survey of Benchmark Compression for Efficient Evaluation of LLMs | Guoming Ling, Yupei Lin, … Hefeng Wu, Liang Lin | [2610.18248](https://arxiv.org/abs/2610.18248) | Evaluate |
| 7 | On-device | Large Language Model Deployment on Resource-Constrained Edge Devices: A Practitioner's Survey | Rahul Maliakkal, Yashasvi Makin, Plawan Rath, Rohit Jain, Ankur Sadhoo | [2611.09075](https://arxiv.org/abs/2611.09075) | Ship |
| 8 | AgentOps / SE | Software Engineering for LLM-Based Agents: A Lifecycle-Oriented Survey | Yifei Ge, … Zhenpeng Chen, Chunrong Fang, … Zhenyu Chen, Yang Liu, Zhi Jin | [2611.23260](https://arxiv.org/abs/2611.23260) | Operate |
| 9 | AI risk / safety | Toward Safe LLM Agents: A Survey of Specification, Verification, and Enforcement | Pierre Dantas, Lucas Cordeiro, Ehsan Nowroozi, Norbert Tihanyi | [2608.14590](https://arxiv.org/abs/2608.14590) | Govern |
| 10 | AI risk / safety | Safety in Self-Evolving Agents: A Survey | Jiahao Chen, Zhou Feng, … Tianyu Du, Shouling Ji | [2610.00093](https://arxiv.org/abs/2610.00093) | Govern |

### Further reading (also in the window, not covered in depth)

| Survey | arXiv |
|---|---|
| Self-Improvements in Modern Agentic Systems: A Survey (… Mingchen Zhuge, Jürgen Schmidhuber) | [2607.13104](https://arxiv.org/abs/2607.13104) |
| A Comprehensive Survey of Agent Distillation across Models, Artifacts, and Harnesses (… Chengqi Zhang, Philip S. Yu) | [2609.36630](https://arxiv.org/abs/2609.36630) |
| From Agent Traces to Trust: A Survey of Evidence Tracing and Execution Provenance in LLM Agents | [2606.04990](https://arxiv.org/abs/2606.04990) |
| Agentic Environment Engineering for LLMs: Environment Modeling, Synthesis, Evaluation, and Application (… Kang Liu, Jun Zhao) | [2606.12191](https://arxiv.org/abs/2606.12191) |
| A Comprehensive Survey on Agent Skills: Taxonomy, Techniques, and Applications (… Xuemin Lin) | [2605.07358](https://arxiv.org/abs/2605.07358) |
| Terminal Agents: A Survey of AI Agents in Command-Line Environments | [2608.20485](https://arxiv.org/abs/2608.20485) |
| Toward Secure LLM Agents: Threat Surfaces, Attacks, Defenses, and Evaluation | [2606.10749](https://arxiv.org/abs/2606.10749) |

---

## Per-paper notes: taxonomy, key techniques, leaderboard / ablation evidence

### 1. Agent system and harness design (2606.20683)

- **Core claim:** agent = foundation model + execution harness. Agent quality is a property of the *pair*.
- **Taxonomy 1, four paradigms:** (1) prompt engineering → (2) workflows and context engineering → (3) harness engineering → (4) agent-native training and co-evolution. Inside phase 3: *multi-model harnesses* (who acts), *learnable harnesses* (how runtime policies get optimized: NLAH, Meta-Harness, AHE), and *co-evolution* (when model and harness update together).
- **Taxonomy 2, six harness components:** observation interface, context manager, control loop, action interface, state and artifact store, verification and governance.
- **Design principles:** legibility, mechanical enforcement, verification in the loop, explicit artifacts.
- **Leaderboard evidence:**
  - SWE-bench Verified (Table VII). Claude 3.5 Sonnet: 33.6% (SWE-agent) → 53.6% (PatchPilot). Opus 4/4.5: mini-SWE-agent 76.8% vs OpenHands + CodeAct 77.6% vs vendor 80.9%. A minimal scaffold nearly matches a rich one.
  - Terminal-Bench 2.0 (§7.4). Median within-model spread across harnesses is 13.6 pts over 20 models, and 14/20 vary by at least 10 pts. Gemini 3.1 Pro: 59.4 → 80.2. Opus 4.6: 58.0 → 76.4. GPT-5.3-Codex: 64.7 → 78.4. Resource profile: Meta-Harness uses 755K median input tokens vs 79K for Terminus 2 and cuts timeouts from 18.2% to 7.9%.
  - WebArena (Table IX). GPT-4o: 13.1% bare vs 54.6% with WebOperator. Llama-3.1-8B: 5.6% → 48.5%. Best systems exceed 70% (WebTactix + DeepSeek V3.2: 74.3%).
- **Recommendation:** report model version, harness, tool privileges, retry/timeout policy, environment, tokens and trace metadata with every score. Move toward *value-aware* evaluation that covers success, cost, latency, risk and auditability.

### 2. Always-On Agents (2606.30306) and 2b. From Storage to Experience (2605.06716)

- **Luo et al. taxonomy:** Storage (linear / vector / structured) → Reflection (introspection / environment / coordination) → Experience (explicit / implicit / hybrid). Drivers: long-range consistency, dynamic environments, continual learning. Frontier mechanisms: active exploration and cross-trajectory abstraction (an MDL-style compression of many trajectories into rules).
- **Ding et al. framing:** memory that can authorize future actions is *persistent state*. Six axes: authority, scope, mutability, provenance, recoverability, actionability. Lifecycle: write → validate → organize → retrieve → act → update → forget → audit → rollback.
- **Evidence:** in a coded corpus of 435 works, retrieve appears in 269 and write in 200, while audit appears in 88, forget in 66 and rollback in 27. Authority is the rarest axis (72). No work reports recovery success or cost after corruption. The authors propose the AOEP-v0 evaluation contract.

### 3. Agentic skills (2608.29596)

- **Definition:** s = (A, I, C, T, π, E). Membership tests: encapsulated modularity, late-binding invocation, procedural state transformation.
- **Nine-stage lifecycle:** discovery, authoring/representation, storage, retrieval/routing, composition/orchestration, execution/repair, lifelong adaptation, evaluation, security/governance.
- **Representation trade-off:** natural language (SKILL.md, SOPs) → structured (JSON, DSL, state machines) → executable code → contract-based or formal specs → hybrid. More formal means more verifiable and less flexible.
- **Evaluation dimensions (7):** correctness, lifelong learning, robustness to open-registry noise, composability, token economy, interpretability, safety.
- **Key evidence:** curated skills give large gains when force-loaded (SkillsBench: 87 tasks, 18 model–harness configs), but open-pool retrieval over ~34K real skills degrades sharply. TaskBench accuracy decays exponentially with DAG depth. SKILL.state turns quadratic token growth into linear. *Negative result:* no significant gain from skills on 120+ CTF tasks (p = 0.71), which the authors explain with the environment-feedback bandwidth hypothesis.
- **Threats:** indirect prompt injection in skill docs, backdoors/trojans, credential exfiltration, supply-chain and compositional escalation. Audits cover 49,943 OpenClaw skills, 98,440 registry skills (HarmfulSkillBench) and 1.43M skills (agentic supply chains).

### 4. Reasoning SFT (2610.37681)

- **Methods:** data-centric (problem sourcing, CoT synthesis, trajectory verification, filtering/curation) and algorithm-centric (token-level, sample-level, distribution-level regularization, integration with RL).
- **Analyses:** data (CoT length, distribution/difficulty/diversity, reasoning pattern, quantity), optimization (training dynamics, model capability), mechanism (what SFT teaches, memorization vs generalization, SFT↔RL interaction).
- **Ablation-style findings:** fewer than 1K curated examples are often enough (s1, LIMO). CoT length has an inverted-U relation to accuracy. Disrupting structure hurts more than corrupting content. Convergent, deductive teachers can beat exploratory ones. Multi-epoch training matters for standalone SFT. Early SFT checkpoints initialize RL better. Smaller learning rates balance in-distribution and OOD performance. Some hybrid SFT/RL gains disappeared once framework bugs were fixed.

### 5. Agent-as-a-Judge (2611.18067)

- **Why:** a passive judge can't see environment state or facts outside its context (the "closed world" limit).
- **Four mechanisms:** multi-agent collaboration (sequential / reciprocal / parallel), tool integration (execution and search dominate), memory (a write–manage–read loop), planning (what to check and how to prove it). Control modes: prescribed, input-conditioned planning, observation-driven revision.
- **Leaderboard (Table 3, re-run by the authors):** TIR-Judge-8B scores 89.1 on RewardBench, 83.7 on RM-Bench and 66.7 on JudgeBench. Non-agentic RM-R1-7B scores 67.7 and RRM-7B 67.0 on JudgeBench. **No uniform agentic advantage** on fixed-pair benchmarks, which motivates environment-aware judge benchmarks.
- **Open issues:** cost, reliability, safety, governance.

### 6. Benchmark compression (2610.18248)

- **119 papers.** Taxonomy: static single-benchmark (content-based, historical-response/IRT, target-conditioned), static cross-benchmark, adaptive evaluation (item selection, sequential decision/stopping), and analysis/foundations.
- **Guidance:** no universally safe compression ratio. Random sampling is a strong baseline. Keep judges, prompts, decoding and *harness* fixed. Compression (reproduce the result) is different from repair (change the target).

### 7. Edge deployment (2611.09075)

- **Challenges:** memory, heterogeneous hardware, model size, energy.
- **Fine-tuning:** LoRA (~99% fewer trainable parameters), QLoRA (~75% less memory).
- **Inference:** quantization (PTQ: GPTQ, SmoothQuant, AWQ; QAT), pruning (SparseGPT, Wanda; structured vs unstructured), distillation, KV cache, paged attention, speculative decoding (2–4×).
- **Table I sizing guide:** <2 GB → TinyLlama 1.1B, INT4/2, 70–90% pruning … >8 GB → 13B, INT8/16, 0–20% pruning.

### 8. SE for LLM agents (2611.23260)

- **355 papers** across five lifecycle stages: Testing & Assurance (215), Architecture & Design (127), Implementation & Integration (76), Maintenance & Evolution (49), Requirements (26).
- **Evidence:** of 517 evaluated contributions, 464 are E2 (lab/benchmark/simulation) and 37 are E3/E4 (real engineering work, longitudinal).
- **Practice:** make authority and acceptance criteria inspectable requirements. Tie design decisions (isolation, policy, review, saga-style compensation) to the properties they protect. Re-check accepted behavior when prompts, models or interfaces change.

### 9. Specification, verification, enforcement (2608.14590)

- **PRISMA 2020 review**, 38 studies, GRADE ratings, Fleiss' κ = 0.81 on dual screening.
- **Three-level taxonomy:** pipeline stage (SPEC 21% / VERIF 39% / ENF 26%), verification moment (pre-execution 39%, runtime 21%, post-hoc 16%), formal grounding (temporal logic 34%, heuristic/hybrid 24%, probabilistic: one study).
- **Findings:** NL→PDDL is only 24.8–34.2% semantically correct. Runtime monitoring cut unsafe actions by 65.37% (household agent). Verifier tax: 94% of unsafe actions blocked but SSR below 5% on τ-Bench. LlamaFirewall keeps a 1.75% residual attack success rate. ProbGuard gives 15.84 s of early warning in driving. 7 of 9 claims are rated Very Low certainty.
- **Recommendations:** measure SSR, add integrity constraints, use safe replanning, write compositional specs, treat specs as version-controlled artifacts.

### 10. Safety in self-evolving agents (2610.00093)

- **SAVER:** Substrate × Adaptation → Violation → Exposure → Response.
- **Substrates:** prompt/context, long-term memory, retrieval/knowledge, tools/APIs, skills/procedures, workflows/planners/topologies, external shared artifacts, model/policy weights.
- **Key insight:** legitimate state becomes unsafe when adaptation expands its persistence, authority or scope. The evidence is strongest on admission, retrieval and local containment, and weakest on revocation and repair.
