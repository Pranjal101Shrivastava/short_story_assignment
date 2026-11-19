# The Harness Is the Product
### What ten 2026 surveys teach us about building LLM agents that actually work

**Short Story Assignment, individual** · Pranjal Shrivastava · San José State University · November 2026

This repository holds my short story on **recent (May – Nov 2026) survey papers in generative AI**: AI and agent engineering, memory, tool use and skills, reasoning, evaluation, on-device deployment, LLMOps/AgentOps, and AI risk and safety. For each survey I summarize the main taxonomy, explain the techniques that sit on top of its leaderboards and ablation studies, and add my own take.

![The 2026 agent stack](figures/fig01_agent_stack_map.png)

---

## 📌 Submission links

| Deliverable | Link |
|---|---|
| GitHub repository (this page) | https://github.com/Pranjal101Shrivastava/short_story_assignment |
| Medium article | _add after publishing_ → `https://medium.com/@<your-handle>/...` |
| SlideShare presentation | _add after uploading_ → `https://www.slideshare.net/...` |
| YouTube video (≥ 15 min) | _add after uploading_ → `https://youtu.be/...` |
| Video file in repo | `video/` (add the recording here) |

> The Medium article, SlideShare upload and YouTube video have to be published from my own accounts, so their links get added here once they're live.

---

## 📂 Repository contents

```
short_story_assignment/
├── README.md                     ← you are here
├── article/
│   ├── medium_article.md         ← the full Medium article (renders on GitHub with figures)
│   └── medium_article.html       ← same article with hosted image URLs, ready to paste/import into Medium
├── slides/
│   ├── short_story_deck.pptx     ← 21-slide deck with full speaker notes (upload to SlideShare)
│   └── short_story_deck.pdf      ← PDF export of the deck
├── video/
│   └── video_script.md           ← slide-by-slide narration for the 15+ minute recording
├── papers/
│   └── selected_papers.md        ← paper list, selection method, per-paper taxonomy & evidence notes
├── figures/                      ← 18 figures (charts + taxonomy diagrams) used in article and slides
└── scripts/
    ├── make_figures.py           ← regenerates every figure from numbers transcribed from the surveys
    └── build_deck.js             ← builds the .pptx and the video script from one source
```

---

## 📚 The surveys

All of these were posted to arXiv in the last six months. Selection method and detailed notes: [`papers/selected_papers.md`](papers/selected_papers.md).

| Stage | Topic | Survey | arXiv |
|---|---|---|---|
| Build | AI engineering / agents | *From Question Answering to Task Completion: A Survey on Agent System and Harness Design* (Guo … Chang Xu, Yunhe Wang) | [2606.20683](https://arxiv.org/abs/2606.20683) |
| Build | Memory | *Always-On Agents: A Survey of Persistent Memory, State, and Governance in LLM Agents* (Ding et al.) | [2606.30306](https://arxiv.org/abs/2606.30306) |
| Build | Memory (companion) | *From Storage to Experience: A Survey on the Evolution of LLM Agent Memory Mechanisms* (Luo … Jing Ma) | [2605.06716](https://arxiv.org/abs/2605.06716) |
| Build | Tool use / skills | *A Systematic Survey of Agentic Skills: Architecture, Lifecycle, and Security* (Badhe et al.) | [2608.29596](https://arxiv.org/abs/2608.29596) |
| Build | Reasoning / LLM development | *Supervised Fine-Tuning for Reasoning Large Language Models: A Survey* (Yu … Jian Liang, Ran He) | [2610.37681](https://arxiv.org/abs/2610.37681) |
| Evaluate | Evaluation | *A Survey on Agent-as-a-Judge* (You … Wenjie Li) | [2611.18067](https://arxiv.org/abs/2611.18067) |
| Evaluate | Evaluation / LLMOps | *Are We Testing Too Much? A Survey of Benchmark Compression for Efficient Evaluation of LLMs* (Ling … Liang Lin) | [2610.18248](https://arxiv.org/abs/2610.18248) |
| Ship | On-device | *LLM Deployment on Resource-Constrained Edge Devices: A Practitioner's Survey* (Maliakkal et al.) | [2611.09075](https://arxiv.org/abs/2611.09075) |
| Operate | AgentOps / SE | *Software Engineering for LLM-Based Agents: A Lifecycle-Oriented Survey* (Ge … Yang Liu, Zhi Jin) | [2611.23260](https://arxiv.org/abs/2611.23260) |
| Govern | Safety | *Toward Safe LLM Agents: A Survey of Specification, Verification, and Enforcement* (Dantas, Cordeiro, Nowroozi, Tihanyi) | [2608.14590](https://arxiv.org/abs/2608.14590) |
| Govern | Safety / AI risk | *Safety in Self-Evolving Agents: A Survey* (Chen … Shouling Ji) | [2610.00093](https://arxiv.org/abs/2610.00093) |

---

## 🧭 The story in one page

**Thesis.** In 2026 the foundation model is necessary but not sufficient. The **execution harness** around it decides how much of the model's capability turns into reliable, cheap, auditable work.

| Survey | Main taxonomy | Leaderboard / ablation highlight | My two cents |
|---|---|---|---|
| Harness design | 4 paradigms (prompt → context → harness → agent-native training). 6 harness components | Same model, different harness: Terminal-Bench 2.0 median spread **13.6 pts**. WebArena GPT-4o **13.1% → 54.6%**. SWE-bench: ~100-line mini-SWE-agent **76.8%** vs OpenHands **77.6%** | Never compare models outside *your* harness. Report harness + budget with every score |
| Memory | Storage → Reflection → Experience. 6 state axes (authority … actionability) | Of 435 works: retrieve 269, write 200, **rollback 27**. None measures recovery | Govern agent memory like a database: provenance, delete, undo |
| Skills | s = (A, I, C, T, π, E). 9-stage lifecycle | Open-pool retrieval degrades. **No gain on CTF (p = 0.71)**. Supply-chain attacks | Skills help most where the environment gives little feedback. Treat marketplaces like npm |
| Reasoning SFT | Data-centric vs algorithm-centric methods. Data / optimization / mechanism analyses | **< 1K** curated examples often enough. CoT length is inverted-U. Early checkpoints are better RL inits | Curate small and sharp. Check your baseline for bugs |
| Agent-as-a-Judge | Multi-agent, tools, memory, planning | Re-run leaderboard: **no uniform agentic advantage** (TIR-Judge leads RB / RM-Bench, ties on JudgeBench) | Use agentic judges where evidence must be fetched |
| Benchmark compression | Single-benchmark / cross-benchmark / adaptive / foundations (119 papers) | No safe ratio. Random sampling is a strong baseline | Compressed suite per commit, full suite per release, harness frozen |
| Edge deployment | Fine-tuning (LoRA / QLoRA) + inference (quantize, prune, distill, decode) | Device-class guide: <2 GB → 1.1B at INT4/2 … >8 GB → 13B at INT8 | Measure your own accuracy-vs-bits curve. The edge becomes a router |
| SE for agents | 5 lifecycle stages (355 papers) | Testing 215 vs Requirements 26. Only **37 / 517** evaluations in real engineering work | Write a requirements doc for your agent |
| Safety (SVE) | Stage × moment × formal grounding (PRISMA, 38 studies, GRADE) | NL→PDDL **24.8–34.2%** correct. **Verifier tax:** 94% of unsafe actions blocked yet **< 5%** safe task success | Measure safe success rate, not "violations blocked" |
| Self-evolving safety | SAVER: Substrate × Adaptation → Violation → Exposure → Response | Weakest evidence is on revocation | Version every learned artifact so you can revoke it |

![Practitioner checklist](figures/fig18_practitioner_checklist.png)

---

## 🖼️ Figures

Every chart was drawn from numbers transcribed from the surveys. Each figure carries its source table or section in its footer. Highlights:

| | |
|---|---|
| ![](figures/fig04_terminal_bench_spread.png) | ![](figures/fig05_webarena_spans.png) |
| ![](figures/fig06_swebench_scaffolds.png) | ![](figures/fig10_judge_comparison.png) |
| ![](figures/fig08_memory_lifecycle_skew.png) | ![](figures/fig13_safety_evidence.png) |

---

## 🔁 Reproducing the figures, deck and script

```bash
pip install matplotlib pillow
python scripts/make_figures.py            # -> figures/*.png

npm install pptxgenjs@3.12.0
node scripts/build_deck.js                # -> slides/short_story_deck.pptx and video/video_script.md
soffice --headless --convert-to pdf --outdir slides slides/short_story_deck.pptx   # -> PDF
```

---

## ✅ Assignment checklist

| Requirement | Where |
|---|---|
| Recent (3–6 months) survey papers from strong authors on interesting GenAI topics | `papers/selected_papers.md` |
| Topics: agents, prompting, reasoning, memory, tool use, AI risk/safety, LLMOps, evaluation, on-device | Table above, one or more survey per topic |
| Summarize the main taxonomy (various approaches) | Article, each section, and `papers/selected_papers.md` |
| Explain important techniques on the survey's leaderboard | Harness (SWE-bench, Terminal-Bench, WebArena), Agent-as-a-Judge (RewardBench / RM-Bench / JudgeBench), safety (τ-Bench, PDDL), skills (SkillsBench, TaskBench, CTF) |
| Focus on architecture, ablations, metrics rather than math | Article, figures 3–17 |
| Original article written from scratch, several pages, many visuals, my own two cents | `article/medium_article.md` (~4,400 words, 18 figures, a "My two cents" box in every section) |
| Slide deck explaining the short story | `slides/short_story_deck.pptx` / `.pdf` (21 slides with speaker notes) |
| Script for a 10–15+ minute video | `video/video_script.md` (~1,800 words ≈ 17 min with pauses) |
| GitHub repo, public, with a proper README | this repository |
| Medium / SlideShare / YouTube links | Submission links table above |

---

*All figures and text in this repository are my own original work, based on the cited surveys. Numbers are quoted from those papers, and any transcription errors are mine.*
