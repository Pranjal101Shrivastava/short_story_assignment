# Video script — "The Harness Is the Product" (target 15–16 minutes)

Record with the deck in `slides/short_story_deck.pdf` (or the .pptx in presenter view). Each section below is one slide; the narration is identical to the speaker notes in the .pptx. Read it at a natural pace (~130 words/min), pause on each chart for 3–5 seconds, and point at the numbers you mention.

## Slide 1 — Title
*~50 s*

Hi everyone, I'm Pranjal Shrivastava. My short story is called "The Harness Is the Product." Over the next fifteen minutes I'll walk through ten survey papers posted to arXiv between May and November 2026. Together they cover how we build, evaluate, ship and govern LLM agents. I'm not going into the math. I'll focus on the taxonomy each survey proposes, the techniques that sit on top of its leaderboards and ablation tables, and my own take on what a practitioner should do differently after reading it.

## Slide 2 — Ten surveys, one map of the 2026 agent stack
*~55 s*

Here's the map. I grouped the ten surveys into four stages of an agent's life. Build covers the harness, memory, skills and the reasoning model itself. Evaluate covers judging agents and making evaluation cheaper. Ship and operate covers running on edge devices and treating agents as software products. Govern covers formal safety and the new risks of agents that learn from experience. One thesis runs through all of them. In 2026 the foundation model is necessary but not sufficient. The runtime around the model decides how much of its capability turns into reliable, affordable and auditable work.

## Slide 3 — How the papers were selected
*~56 s*

A quick word on method. I searched arXiv titles for surveys on agents, memory, evaluation, reasoning, tools, safety, prompting, on-device deployment and LLMOps, sorted by newest. I cross-checked against the curated survey list in the awesome generative AI guide. From roughly sixty candidates I kept ten based on four criteria: lifecycle coverage, real evidence such as leaderboard numbers or ablations, author groups with a track record, and at least one finding that would change how I build something. All ten are from the last six months, and the arXiv IDs are on the slide so you can find them.

## Slide 4 — Agent engineering moved through four paradigms
*~54 s*

The anchor paper is "From Question Answering to Task Completion," from Guo and colleagues, including Yunhe Wang's group. They describe agent engineering as four paradigms. Prompt engineering fixed how we ask. Workflows and context engineering fixed what the model sees, so context became a runtime object built from retrieval, memory and tool specs. But that's feed-forward and can't notice drift. Harness engineering closed the loop with sandboxes, checkpoints, verifiers and recovery. Phase four, agent-native training, pushes some of those behaviours into the weights through agentic RL, and the model and harness co-evolve. All four coexist today.

## Slide 5 — Anatomy of an execution harness
*~53 s*

The survey breaks a harness into six coupled responsibilities. The observation interface decides what the model perceives. The context manager decides what enters the window and when. The control loop decides who acts next and when to stop. The action interface exposes tools, the shell, the browser or MCP servers. The state and artifact store keeps checkpoints and plans. Verification and governance runs tests, judges and policies. On the right are the four design principles they distil. My favourite is mechanical enforcement: if a constraint matters, enforce it in code, not in the prompt.

## Slide 6 — Same model, different harness: up to 21 points apart
*~52 s*

This is the evidence that convinced me. On Terminal-Bench 2.0, the authors take the official leaderboard and line up the same model under different harnesses. Gemini 3.1 Pro goes from 59.4 to 80.2 percent. Claude Opus 4.6 goes from 58 to 76.4. The median spread across twenty models is 13.6 points. There's a cost side too. The best Opus harness uses about ten times more input context per trial than a simple one, but it times out far less often. So accuracy, tokens and timeouts all belong in the result you report.

## Slide 7 — WebArena: the harness adds up to 43 points
*~43 s*

WebArena tells the same story more dramatically. GPT-4o alone solves 13 percent of tasks. Inside the WebOperator harness it solves 54.6 percent. Llama 3.1 8B goes from under 6 percent to 48.5 percent. These are complete systems, not controlled ablations, so the paper is careful about how it phrases this. Still, the gaps are far too large to be noise. Observation design, search, workflow memory and stopping rules are doing real work.

## Slide 8 — SWE-bench: interface design beats feature count
*~46 s*

And on SWE-bench Verified, with Claude 3.5 Sonnet, the scaffold alone moves you from 33.6 to 53.6 percent. That's twenty points. The surprising part is on the right. With Opus 4.5, mini-SWE-agent, about a hundred lines of Python, reaches 76.8 percent, almost level with the full OpenHands sandbox at 77.6. My two cents for this whole section: never compare models outside your own harness. Leaderboards rank model-and-harness pairs, and a simple, well-designed interface often beats a complex one.

## Slide 9 — Memory evolves from storage to experience
*~48 s*

Next, memory. Luo and colleagues give a clean three-stage taxonomy. Storage keeps raw trajectories in linear, vector or structured form. Reflection refines a single trajectory into a better memory unit, using self-critique, environment outcomes or multi-agent consensus. Reflexion is the classic example. Experience is the frontier. It abstracts across many trajectories into general rules or skills, either explicitly as text, implicitly in the weights, or both. The authors connect this to minimum description length: compress many similar traces into a few rules.

## Slide 10 — Persistent state: lots of remembering, little un-remembering
*~52 s*

The Always-On Agents survey adds the governance view. Once a memory can authorize a future action, such as a stored credential or a standing commitment, it's no longer just memory. It's persistent state. They score state on six axes, from authority to actionability. Then they coded 435 papers. Retrieval and writing dominate. Audit, forgetting and especially rollback barely show up: only 27 works offer rollback, and none measures recovery after corruption. My take is to govern agent memory like a database, with an owner, provenance, a deletion path and an undo path.

## Slide 11 — From tools to skills: reusable procedures with a lifecycle
*~56 s*

Tool use grew up into skills: packaged procedures, like a SKILL.md file plus scripts, that the agent loads only when needed. Badhe and colleagues formalise a skill as a six-tuple and describe a nine-stage lifecycle from discovery to governance. The evidence is mixed in a useful way. Curated skills help a lot when force-loaded. Retrieval from huge open registries degrades performance. Composition gets brittle as graphs get deeper. In capture-the-flag tasks, skills gave no significant gain at all, because the shell already gives rich feedback. And skills are a supply chain, with real attacks. Treat a skills marketplace like npm.

## Slide 12 — Reasoning SFT: small, sharp data and early checkpoints
*~54 s*

The agent's brain still has to reason. The survey from Ran He's group on reasoning SFT splits methods into data-centric and algorithm-centric, and then collects the analyses, which play the role of ablations here. Fewer than a thousand curated hard examples are often enough. Chain-of-thought length has an inverted-U relationship with accuracy. Breaking a trace's structure hurts more than corrupting its content. A stronger teacher isn't always better. And early SFT checkpoints are often better starting points for RL. My favourite detail: some reported gains over plain SFT-then-RL turned out to come from framework bugs.

## Slide 13 — From LLM-as-a-Judge to Agent-as-a-Judge
*~41 s*

Now evaluation. LLM-as-a-Judge works in a closed world: it can only read what you paste in. But when you evaluate an agent, the deciding evidence is often outside the transcript. Did the file change? Do the tests pass? The Agent-as-a-Judge survey from Wenjie Li's group organises active judges around four mechanisms: multi-agent collaboration, tool integration, memory, and planning. Code execution and search are the most common tools.

## Slide 14 — Judge leaderboard: no uniform agentic advantage
*~48 s*

What I liked most is that the authors re-ran missing entries themselves. On RewardBench and RM-Bench, the tool-integrated TIR-Judge leads. On JudgeBench, plain reasoning reward models like RM-R1 and RRM match or beat it, and most agentic judges trail. Their conclusion, which I agree with, is that fixed response-pair benchmarks don't reward fetching evidence, so we need benchmarks that check agent trajectories against environment state. In practice, use agentic judges where evidence has to be fetched, and cheap calibrated judges everywhere else.

## Slide 15 — Benchmark compression: evaluate less, learn the same
*~49 s*

Evaluation is expensive, especially when each item is a long agent rollout. Liang Lin's group surveys 119 papers on benchmark compression: estimating full scores and rankings from a subset. Static methods pick items from content, from past model responses using item response theory, or from cheap probes. Adaptive methods pick the next most informative item and stop early. For an LLMOps pipeline, I'd run a compressed smoke suite on every change and the full suite on release candidates, with the harness frozen across both.

## Slide 16 — On-device: sizing LLMs to edge hardware
*~52 s*

Shipping. The practitioner's survey on edge deployment groups the challenges into memory, heterogeneous hardware, model size and energy. It covers fine-tuning with LoRA and QLoRA, and inference with quantization, pruning, distillation and faster decoding. Its most useful artifact is this sizing guide: from microcontrollers with under two gigabytes running TinyLlama at four or even two bits, up to Jetson-class devices running 13-billion-parameter models. My caveat is to measure your own accuracy-versus-bit-width curve. And I think the edge is becoming a router: a small local model escalates hard steps to the cloud.

## Slide 17 — Agents are software: the lifecycle evidence is lopsided
*~51 s*

The software engineering survey, with Zhi Jin, Yang Liu and Zhenyu Chen among the authors, maps 355 papers onto the classic lifecycle. Testing and assurance dominates. Requirements engineering is rare. And of 517 evaluated contributions, only 37 were tested in real engineering work or longitudinal deployments. Everything else is lab benchmarks. My advice for any agent project: write a requirements document for the agent. Say what it may do, what it must never do, who approves what, and how success is checked. Many model failures are really specification failures.

## Slide 18 — Safety: specification is the bottleneck, and blocking is not enough
*~56 s*

Governance. Lucas Cordeiro and co-authors ran a PRISMA systematic review with GRADE certainty ratings, which is rare in our field. Three findings. First, specification is the bottleneck: only about a quarter to a third of natural-language-to-PDDL translations are semantically correct. Second, runtime monitoring is the most mature defence, cutting unsafe actions by about 65 percent in one study. Third, the verifier tax. On tau-bench, blocking 94 percent of unsafe actions still left fewer than 5 percent of tasks completed both safely and correctly, because blocked agents looked for other unsafe routes. Seven of nine claims are rated very low certainty.

## Slide 19 — Self-evolving agents: past events become future causes
*~49 s*

Finally, agents that learn. Shouling Ji's group proposes SAVER. A substrate, such as memory, a skill, a workflow or the weights, undergoes an adaptation. That may cause a violation, which shows up at some exposure surface and needs a response. The key insight is that a harmless piece of text becomes dangerous when it's promoted into long-term memory or training data, because its persistence, authority and scope grow. As with the memory survey, the weak spot is revocation: actually undoing what the agent learned.

## Slide 20 — My two cents: a practitioner's checklist
*~48 s*

Putting it together, here's my checklist. Report the harness with every score. Measure task-level safety, not blocked actions. Govern memory like a database, with provenance and rollback. Treat skills as a software supply chain. Evaluate cheaply on every change and deeply before release. And for reasoning, curate small, sharp training data. If I could give a team one piece of advice, it would be to spend the next sprint on the harness and its evaluation. That's where the cheapest double-digit gains still are.

## Slide 21 — Four lessons to take home
*~38 s*

To wrap up. The system, not the model, is the unit of analysis. State is where risk accumulates. Evaluation has to get cheaper and more active at the same time. And safety has to be measured at the task level. The full Medium article, these slides, the figure code and per-paper notes are in my GitHub repository. Thank you for watching.

---
Total narration: 1824 words ≈ 14.0 min of speech at 130 wpm, plus ~10 s per slide for transitions and pauses on charts ≈ 17.5 min. If the recording runs short of 15 minutes, expand on the "My two cents" points or walk through the figures in more detail.
