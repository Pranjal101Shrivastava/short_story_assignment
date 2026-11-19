/*
 * Builds slides/short_story_deck.pptx and video/video_script.md from one source of truth.
 *   node scripts/build_deck.js
 * Requires: npm install pptxgenjs   (figures must exist: python scripts/make_figures.py)
 */
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const ROOT = path.resolve(__dirname, "..");
const FIG = (f) => path.join(ROOT, "figures", f);
const sizeOf = (f) => {           // read PNG width/height from the IHDR chunk
  const b = fs.readFileSync(FIG(f));
  return [b.readUInt32BE(16), b.readUInt32BE(20)];
};

// ------------------------------------------------------------------ theme
const INK = "14182E", INK2 = "4A4D5C", BG = "FFFFFF", DARK = "14182E";
const ORANGE = "EB6834", TEAL = "1BAF7A", BLUE = "2A78D6", RED = "E34948", VIOLET = "6250D6", AMBER = "EDA100";
const TINTS = { BUILD: "DBE8F8", EVALUATE: "D3F0E5", "SHIP & OPERATE": "FBECC9", GOVERN: "F8DADA", SYNTHESIS: "E1DDF7" };
const SECCOL = { BUILD: BLUE, EVALUATE: TEAL, "SHIP & OPERATE": "B07800", GOVERN: RED, SYNTHESIS: VIOLET };
const HEAD = "Cambria", BODY = "Calibri";

// ------------------------------------------------------------------ content
const S = [
  {
    kind: "title",
    notes: `Hi everyone, I'm Pranjal Shrivastava. My short story is called "The Harness Is the Product." Over the next fifteen minutes I'll walk through ten survey papers posted to arXiv between May and November 2026. Together they cover how we build, evaluate, ship and govern LLM agents. I'm not going into the math. I'll focus on the taxonomy each survey proposes, the techniques that sit on top of its leaderboards and ablation tables, and my own take on what a practitioner should do differently after reading it.`,
  },
  {
    section: "SYNTHESIS", title: "Ten surveys, one map of the 2026 agent stack", img: "fig01_agent_stack_map.png", layout: "split",
    side: [["Build", "harness · memory · skills · reasoning"], ["Evaluate", "agent-as-a-judge · benchmark compression"], ["Ship & operate", "edge deployment · SE lifecycle"], ["Govern", "verification · self-evolving safety"]],
    takeaway: "Thesis: the model is necessary, but the runtime around it decides reliability, cost and auditability",
    notes: `Here's the map. I grouped the ten surveys into four stages of an agent's life. Build covers the harness, memory, skills and the reasoning model itself. Evaluate covers judging agents and making evaluation cheaper. Ship and operate covers running on edge devices and treating agents as software products. Govern covers formal safety and the new risks of agents that learn from experience. One thesis runs through all of them. In 2026 the foundation model is necessary but not sufficient. The runtime around the model decides how much of its capability turns into reliable, affordable and auditable work.`,
  },
  {
    section: "SYNTHESIS", title: "How the papers were selected", layout: "table",
    notes: `A quick word on method. I searched arXiv titles for surveys on agents, memory, evaluation, reasoning, tools, safety, prompting, on-device deployment and LLMOps, sorted by newest. I cross-checked against the curated survey list in the awesome generative AI guide. From roughly sixty candidates I kept ten based on four criteria: lifecycle coverage, real evidence such as leaderboard numbers or ablations, author groups with a track record, and at least one finding that would change how I build something. All ten are from the last six months, and the arXiv IDs are on the slide so you can find them.`,
  },
  {
    section: "BUILD", title: "Agent engineering moved through four paradigms", img: "fig02_four_paradigms.png", layout: "full",
    takeaway: "Each phase appeared because the previous one hit a wall: expression → information → execution → learning",
    notes: `The anchor paper is "From Question Answering to Task Completion," from Guo and colleagues, including Yunhe Wang's group. They describe agent engineering as four paradigms. Prompt engineering fixed how we ask. Workflows and context engineering fixed what the model sees, so context became a runtime object built from retrieval, memory and tool specs. But that's feed-forward and can't notice drift. Harness engineering closed the loop with sandboxes, checkpoints, verifiers and recovery. Phase four, agent-native training, pushes some of those behaviours into the weights through agentic RL, and the model and harness co-evolve. All four coexist today.`,
  },
  {
    section: "BUILD", title: "Anatomy of an execution harness", img: "fig03_harness_anatomy.png", layout: "split",
    side: [["Legibility", "expose the right state at the right level"], ["Mechanical enforcement", "don't rely on prompt obedience"], ["Verification in the loop", "check intermediate outcomes"], ["Explicit artifacts", "plans, diffs, logs you can audit"]],
    notes: `The survey breaks a harness into six coupled responsibilities. The observation interface decides what the model perceives. The context manager decides what enters the window and when. The control loop decides who acts next and when to stop. The action interface exposes tools, the shell, the browser or MCP servers. The state and artifact store keeps checkpoints and plans. Verification and governance runs tests, judges and policies. On the right are the four design principles they distil. My favourite is mechanical enforcement: if a constraint matters, enforce it in code, not in the prompt.`,
  },
  {
    section: "BUILD", title: "Same model, different harness: up to 21 points apart", img: "fig04_terminal_bench_spread.png", layout: "split",
    stats: [["13.6 pts", "median within-model spread across harnesses (20 models)"], ["14 / 20", "models vary by at least 10 points"], ["755K vs 79K", "median input tokens: Meta-Harness vs Terminus 2 (Opus 4.6)"]],
    notes: `This is the evidence that convinced me. On Terminal-Bench 2.0, the authors take the official leaderboard and line up the same model under different harnesses. Gemini 3.1 Pro goes from 59.4 to 80.2 percent. Claude Opus 4.6 goes from 58 to 76.4. The median spread across twenty models is 13.6 points. There's a cost side too. The best Opus harness uses about ten times more input context per trial than a simple one, but it times out far less often. So accuracy, tokens and timeouts all belong in the result you report.`,
  },
  {
    section: "BUILD", title: "WebArena: the harness adds up to 43 points", img: "fig05_webarena_spans.png", layout: "full",
    takeaway: "A small model in a good browser harness (Llama-3.1-8B, 48.5%) beats GPT-4 in a weak one",
    notes: `WebArena tells the same story more dramatically. GPT-4o alone solves 13 percent of tasks. Inside the WebOperator harness it solves 54.6 percent. Llama 3.1 8B goes from under 6 percent to 48.5 percent. These are complete systems, not controlled ablations, so the paper is careful about how it phrases this. Still, the gaps are far too large to be noise. Observation design, search, workflow memory and stopping rules are doing real work.`,
  },
  {
    section: "BUILD", title: "SWE-bench: interface design beats feature count", img: "fig06_swebench_scaffolds.png", layout: "full",
    takeaway: "~100-line mini-SWE-agent: 76.8%  vs  full OpenHands sandbox: 77.6% (Claude Opus 4.5)",
    notes: `And on SWE-bench Verified, with Claude 3.5 Sonnet, the scaffold alone moves you from 33.6 to 53.6 percent. That's twenty points. The surprising part is on the right. With Opus 4.5, mini-SWE-agent, about a hundred lines of Python, reaches 76.8 percent, almost level with the full OpenHands sandbox at 77.6. My two cents for this whole section: never compare models outside your own harness. Leaderboards rank model-and-harness pairs, and a simple, well-designed interface often beats a complex one.`,
  },
  {
    section: "BUILD", title: "Memory evolves from storage to experience", img: "fig07_memory_evolution.png", layout: "full",
    takeaway: "Reflection refines one trajectory; Experience abstracts rules across many and works on unseen tasks",
    notes: `Next, memory. Luo and colleagues give a clean three-stage taxonomy. Storage keeps raw trajectories in linear, vector or structured form. Reflection refines a single trajectory into a better memory unit, using self-critique, environment outcomes or multi-agent consensus. Reflexion is the classic example. Experience is the frontier. It abstracts across many trajectories into general rules or skills, either explicitly as text, implicitly in the weights, or both. The authors connect this to minimum description length: compress many similar traces into a few rules.`,
  },
  {
    section: "BUILD", title: "Persistent state: lots of remembering, little un-remembering", img: "fig08_memory_lifecycle_skew.png", layout: "split",
    side: [["Six state axes", "authority · scope · mutability · provenance · recoverability · actionability"], ["27 / 435", "works offer any rollback mechanism"], ["0", "report recovery success or cost after corruption"]],
    notes: `The Always-On Agents survey adds the governance view. Once a memory can authorize a future action, such as a stored credential or a standing commitment, it's no longer just memory. It's persistent state. They score state on six axes, from authority to actionability. Then they coded 435 papers. Retrieval and writing dominate. Audit, forgetting and especially rollback barely show up: only 27 works offer rollback, and none measures recovery after corruption. My take is to govern agent memory like a database, with an owner, provenance, a deletion path and an undo path.`,
  },
  {
    section: "BUILD", title: "From tools to skills: reusable procedures with a lifecycle", img: "fig09_skill_lifecycle.png", layout: "split",
    side: [["Open-pool retrieval hurts", "~34K real skills: distractors degrade success"], ["Depth is brittle", "TaskBench accuracy decays exponentially with DAG depth"], ["Sometimes no gain", "120+ CTF tasks: p = 0.71"], ["Supply-chain risk", "injection, trojans, .env exfiltration"]],
    notes: `Tool use grew up into skills: packaged procedures, like a SKILL.md file plus scripts, that the agent loads only when needed. Badhe and colleagues formalise a skill as a six-tuple and describe a nine-stage lifecycle from discovery to governance. The evidence is mixed in a useful way. Curated skills help a lot when force-loaded. Retrieval from huge open registries degrades performance. Composition gets brittle as graphs get deeper. In capture-the-flag tasks, skills gave no significant gain at all, because the shell already gives rich feedback. And skills are a supply chain, with real attacks. Treat a skills marketplace like npm.`,
  },
  {
    section: "BUILD", title: "Reasoning SFT: small, sharp data and early checkpoints", img: "fig15_reasoning_sft.png", layout: "full",
    takeaway: "< 1K curated traces often suffice · CoT length is inverted-U · structure matters more than surface correctness",
    notes: `The agent's brain still has to reason. The survey from Ran He's group on reasoning SFT splits methods into data-centric and algorithm-centric, and then collects the analyses, which play the role of ablations here. Fewer than a thousand curated hard examples are often enough. Chain-of-thought length has an inverted-U relationship with accuracy. Breaking a trace's structure hurts more than corrupting its content. A stronger teacher isn't always better. And early SFT checkpoints are often better starting points for RL. My favourite detail: some reported gains over plain SFT-then-RL turned out to come from framework bugs.`,
  },
  {
    section: "EVALUATE", title: "From LLM-as-a-Judge to Agent-as-a-Judge", img: "fig11_llm_vs_agent_judge.png", layout: "full",
    takeaway: "Passive judges live in a closed world; agentic judges plan, fetch evidence, and update before deciding",
    notes: `Now evaluation. LLM-as-a-Judge works in a closed world: it can only read what you paste in. But when you evaluate an agent, the deciding evidence is often outside the transcript. Did the file change? Do the tests pass? The Agent-as-a-Judge survey from Wenjie Li's group organises active judges around four mechanisms: multi-agent collaboration, tool integration, memory, and planning. Code execution and search are the most common tools.`,
  },
  {
    section: "EVALUATE", title: "Judge leaderboard: no uniform agentic advantage", img: "fig10_judge_comparison.png", layout: "full",
    takeaway: "TIR-Judge leads RewardBench and RM-Bench, but plain reasoning RMs tie or win on JudgeBench",
    notes: `What I liked most is that the authors re-ran missing entries themselves. On RewardBench and RM-Bench, the tool-integrated TIR-Judge leads. On JudgeBench, plain reasoning reward models like RM-R1 and RRM match or beat it, and most agentic judges trail. Their conclusion, which I agree with, is that fixed response-pair benchmarks don't reward fetching evidence, so we need benchmarks that check agent trajectories against environment state. In practice, use agentic judges where evidence has to be fetched, and cheap calibrated judges everywhere else.`,
  },
  {
    section: "EVALUATE", title: "Benchmark compression: evaluate less, learn the same", img: "fig12_benchmark_compression_taxonomy.png", layout: "split",
    side: [["No safe ratio", "depends on effect size, variance, error tolerance"], ["Random is strong", "often competitive with clever selectors"], ["Freeze the rest", "same judge, prompts, decoding and harness"], ["Compression ≠ repair", "a cleaned benchmark is a new benchmark"]],
    notes: `Evaluation is expensive, especially when each item is a long agent rollout. Liang Lin's group surveys 119 papers on benchmark compression: estimating full scores and rankings from a subset. Static methods pick items from content, from past model responses using item response theory, or from cheap probes. Adaptive methods pick the next most informative item and stop early. For an LLMOps pipeline, I'd run a compressed smoke suite on every change and the full suite on release candidates, with the harness frozen across both.`,
  },
  {
    section: "SHIP & OPERATE", title: "On-device: sizing LLMs to edge hardware", img: "fig16_edge_device_classes.png", layout: "split",
    side: [["Quantize", "GPTQ · SmoothQuant · AWQ · QAT"], ["Prune", "SparseGPT · Wanda · structured"], ["Distill & adapt", "KD · LoRA (~99% fewer params) · QLoRA"], ["Decode faster", "KV cache · paged attention · speculative (2–4×)"]],
    notes: `Shipping. The practitioner's survey on edge deployment groups the challenges into memory, heterogeneous hardware, model size and energy. It covers fine-tuning with LoRA and QLoRA, and inference with quantization, pruning, distillation and faster decoding. Its most useful artifact is this sizing guide: from microcontrollers with under two gigabytes running TinyLlama at four or even two bits, up to Jetson-class devices running 13-billion-parameter models. My caveat is to measure your own accuracy-versus-bit-width curve. And I think the edge is becoming a router: a small local model escalates hard steps to the cloud.`,
  },
  {
    section: "SHIP & OPERATE", title: "Agents are software: the lifecycle evidence is lopsided", img: "fig17_se_lifecycle_coverage.png", layout: "full",
    takeaway: "Testing appears in 215 papers, requirements in 26 · only 37 of 517 evaluations happen in real engineering work",
    notes: `The software engineering survey, with Zhi Jin, Yang Liu and Zhenyu Chen among the authors, maps 355 papers onto the classic lifecycle. Testing and assurance dominates. Requirements engineering is rare. And of 517 evaluated contributions, only 37 were tested in real engineering work or longitudinal deployments. Everything else is lab benchmarks. My advice for any agent project: write a requirements document for the agent. Say what it may do, what it must never do, who approves what, and how success is checked. Many model failures are really specification failures.`,
  },
  {
    section: "GOVERN", title: "Safety: specification is the bottleneck, and blocking is not enough", img: "fig13_safety_evidence.png", layout: "full",
    takeaway: "Measure safe task success (SSR), add integrity checks, and replan safely instead of hard-blocking",
    notes: `Governance. Lucas Cordeiro and co-authors ran a PRISMA systematic review with GRADE certainty ratings, which is rare in our field. Three findings. First, specification is the bottleneck: only about a quarter to a third of natural-language-to-PDDL translations are semantically correct. Second, runtime monitoring is the most mature defence, cutting unsafe actions by about 65 percent in one study. Third, the verifier tax. On tau-bench, blocking 94 percent of unsafe actions still left fewer than 5 percent of tasks completed both safely and correctly, because blocked agents looked for other unsafe routes. Seven of nine claims are rated very low certainty.`,
  },
  {
    section: "GOVERN", title: "Self-evolving agents: past events become future causes", img: "fig14_saver_framework.png", layout: "full",
    takeaway: "Strongest evidence: admission, retrieval, containment · weakest: revocation of what an agent has learned",
    notes: `Finally, agents that learn. Shouling Ji's group proposes SAVER. A substrate, such as memory, a skill, a workflow or the weights, undergoes an adaptation. That may cause a violation, which shows up at some exposure surface and needs a response. The key insight is that a harmless piece of text becomes dangerous when it's promoted into long-term memory or training data, because its persistence, authority and scope grow. As with the memory survey, the weak spot is revocation: actually undoing what the agent learned.`,
  },
  {
    section: "SYNTHESIS", title: "My two cents: a practitioner's checklist", img: "fig18_practitioner_checklist.png", layout: "full",
    takeaway: "Spend the next sprint on the harness and its evaluation, not on the next model upgrade",
    notes: `Putting it together, here's my checklist. Report the harness with every score. Measure task-level safety, not blocked actions. Govern memory like a database, with provenance and rollback. Treat skills as a software supply chain. Evaluate cheaply on every change and deeply before release. And for reasoning, curate small, sharp training data. If I could give a team one piece of advice, it would be to spend the next sprint on the harness and its evaluation. That's where the cheapest double-digit gains still are.`,
  },
  {
    kind: "closing",
    notes: `To wrap up. The system, not the model, is the unit of analysis. State is where risk accumulates. Evaluation has to get cheaper and more active at the same time. And safety has to be measured at the task level. The full Medium article, these slides, the figure code and per-paper notes are in my GitHub repository. Thank you for watching.`,
  },
];

const PAPERS = [
  ["Harness design", "Guo … Yunhe Wang", "2606.20683"],
  ["Persistent memory & state", "Ding, Nannapaneni, Liu, Zhang", "2606.30306"],
  ["Memory evolution (companion)", "Luo … Jing Ma", "2605.06716"],
  ["Agentic skills", "Badhe, Shah, Tiwari, Kathrotia", "2608.29596"],
  ["Reasoning SFT", "Yu … Jian Liang, Ran He", "2610.37681"],
  ["Agent-as-a-Judge", "You … Wenjie Li", "2611.18067"],
  ["Benchmark compression", "Ling … Liang Lin", "2610.18248"],
  ["Edge deployment", "Maliakkal, Makin, Rath, Jain, Sadhoo", "2611.09075"],
  ["SE lifecycle for agents", "Ge … Yang Liu, Zhi Jin", "2611.23260"],
  ["Specify / verify / enforce", "Dantas, Cordeiro, Nowroozi, Tihanyi", "2608.14590"],
  ["Self-evolving agent safety", "Chen … Shouling Ji", "2610.00093"],
];

// ------------------------------------------------------------------ build
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.author = "Pranjal Shrivastava";
pres.title = "The Harness Is the Product";
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };
const W = 13.333, H = 7.5, M = 0.55;

function fitImage(slide, file, x, y, w, h) {
  const [iw, ih] = sizeOf(file);
  let dw = w, dh = (w * ih) / iw;
  if (dh > h) { dh = h; dw = (h * iw) / ih; }
  slide.addImage({ path: FIG(file), x: x + (w - dw) / 2, y: y + (h - dh) / 2, w: dw, h: dh, altText: file });
}

function header(slide, s, n) {
  slide.background = { color: BG };
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y: 0.32, w: 1.9, h: 0.34, rectRadius: 0.08, fill: { color: TINTS[s.section] }, line: { color: TINTS[s.section] } });
  slide.addText(s.section, { x: M, y: 0.32, w: 1.9, h: 0.34, fontFace: BODY, fontSize: 11, bold: true, color: SECCOL[s.section], align: "center", valign: "middle", margin: 0, isTextBox: true });
  slide.addText(s.title, { x: M, y: 0.72, w: W - 2 * M, h: 0.75, fontFace: HEAD, fontSize: 28, bold: true, color: INK, margin: 0, valign: "middle", isTextBox: true });
  slide.addText(`${n}`, { x: W - M - 0.6, y: H - 0.42, w: 0.6, h: 0.3, fontFace: BODY, fontSize: 10, color: "8A8984", align: "right", margin: 0, isTextBox: true });
  slide.addText("The Harness Is the Product · P. Shrivastava", { x: M, y: H - 0.42, w: 5, h: 0.3, fontFace: BODY, fontSize: 10, color: "8A8984", margin: 0, isTextBox: true });
}

function takeaway(slide, text, sec) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y: 6.33, w: W - 2 * M, h: 0.62, rectRadius: 0.1, fill: { color: TINTS[sec] }, line: { color: TINTS[sec] } });
  slide.addText(text, { x: M + 0.25, y: 6.33, w: W - 2 * M - 0.5, h: 0.62, fontFace: BODY, fontSize: 16, bold: true, color: INK, valign: "middle", margin: 0, isTextBox: true });
}

let n = 0;
for (const s of S) {
  n++;
  const slide = pres.addSlide();
  if (s.kind === "title") {
    slide.background = { color: DARK };
    slide.addText("SHORT STORY · GENERATIVE AI SURVEYS, MAY–NOV 2026", { x: M + 0.2, y: 1.3, w: 11, h: 0.4, fontFace: BODY, fontSize: 14, bold: true, color: ORANGE, charSpacing: 2, margin: 0, isTextBox: true });
    slide.addText("The Harness Is the Product", { x: M + 0.2, y: 1.9, w: 12, h: 1.2, fontFace: HEAD, fontSize: 54, bold: true, color: "FFFFFF", margin: 0, isTextBox: true });
    slide.addText("What ten 2026 surveys teach us about building LLM agents that actually work: harnesses, memory, skills, reasoning, evaluation, edge deployment and safety", { x: M + 0.2, y: 3.15, w: 10.5, h: 1.1, fontFace: BODY, fontSize: 20, color: "CADCFC", margin: 0, isTextBox: true });
    slide.addText([{ text: "Pranjal Shrivastava", options: { bold: true, breakLine: true } }, { text: "San José State University · November 2026" }], { x: M + 0.2, y: 5.3, w: 8, h: 0.9, fontFace: BODY, fontSize: 18, color: "FFFFFF", margin: 0, isTextBox: true });
    const chips = [["BUILD", BLUE], ["EVALUATE", TEAL], ["SHIP", AMBER], ["GOVERN", RED]];
    chips.forEach(([t, c], i) => {
      slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.9 + (i % 2) * 1.95, y: 5.15 + Math.floor(i / 2) * 0.62, w: 1.8, h: 0.48, rectRadius: 0.1, fill: { color: c }, line: { color: c } });
      slide.addText(t, { x: 8.9 + (i % 2) * 1.95, y: 5.15 + Math.floor(i / 2) * 0.62, w: 1.8, h: 0.48, fontFace: BODY, fontSize: 13, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
    });
  } else if (s.kind === "closing") {
    slide.background = { color: DARK };
    slide.addText("Four lessons to take home", { x: M + 0.2, y: 0.7, w: 12, h: 0.9, fontFace: HEAD, fontSize: 40, bold: true, color: "FFFFFF", margin: 0, isTextBox: true });
    const L = [["1", "The system, not the model, is the unit of analysis", "report model + harness + budget + timeout", BLUE],
               ["2", "State is where risk accumulates", "audit, forget and roll back, not just retrieve", AMBER],
               ["3", "Evaluation must get cheaper and more active", "compressed suites + agentic judges, harness frozen", TEAL],
               ["4", "Safety is a task-level metric", "safe success rate, integrity checks, safe replanning", RED]];
    L.forEach(([k, t, d, c], i) => {
      const y = 1.85 + i * 1.05;
      slide.addShape(pres.shapes.OVAL, { x: M + 0.2, y, w: 0.75, h: 0.75, fill: { color: c }, line: { color: c } });
      slide.addText(k, { x: M + 0.2, y, w: 0.75, h: 0.75, fontFace: HEAD, fontSize: 24, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
      slide.addText([{ text: t, options: { bold: true, fontSize: 22, color: "FFFFFF", breakLine: true } }, { text: d, options: { fontSize: 15, color: "CADCFC" } }],
        { x: M + 1.2, y: y - 0.08, w: 11, h: 0.92, fontFace: BODY, margin: 0, valign: "middle", isTextBox: true });
    });
    slide.addText("Article, slides, figure code and paper notes: github.com/Pranjal101Shrivastava/short_story_assignment", { x: M + 0.2, y: 6.45, w: 12, h: 0.45, fontFace: BODY, fontSize: 15, color: ORANGE, margin: 0, isTextBox: true });
  } else if (s.layout === "table") {
    header(slide, s, n);
    const rows = [[{ text: "Topic", options: { bold: true, color: "FFFFFF", fill: { color: INK } } }, { text: "Authors", options: { bold: true, color: "FFFFFF", fill: { color: INK } } }, { text: "arXiv", options: { bold: true, color: "FFFFFF", fill: { color: INK } } }]];
    PAPERS.forEach((p, i) => rows.push(p.map((c) => ({ text: c, options: { fill: { color: i % 2 ? "FFFFFF" : "F2F2F0" } } }))));
    slide.addTable(rows, { x: M, y: 1.6, w: 8.2, colW: [2.7, 3.9, 1.6], fontFace: BODY, fontSize: 12.5, color: INK, rowH: 0.36, border: { type: "solid", pt: 0.5, color: "E4E3DF" }, margin: 0.05 });
    const crit = [["Lifecycle coverage", "build · evaluate · ship · govern"], ["Evidence, not only taxonomy", "leaderboards, ablations, GRADE"], ["Strong author groups", "track record in the sub-field"], ["Practitioner value", "changes how you would build"]];
    slide.addText("Selection criteria", { x: 9.2, y: 1.6, w: 3.6, h: 0.4, fontFace: HEAD, fontSize: 18, bold: true, color: INK, margin: 0, isTextBox: true });
    crit.forEach(([t, d], i) => {
      const y = 2.15 + i * 1.0;
      slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 9.2, y, w: 3.6, h: 0.85, rectRadius: 0.08, fill: { color: TINTS.SYNTHESIS }, line: { color: TINTS.SYNTHESIS } });
      slide.addText([{ text: t, options: { bold: true, fontSize: 14, breakLine: true } }, { text: d, options: { fontSize: 12, color: INK2 } }], { x: 9.35, y, w: 3.35, h: 0.85, fontFace: BODY, color: INK, valign: "middle", margin: 0, isTextBox: true });
    });
    slide.addText("Window: 18 May – 18 Nov 2026 (companion memory survey: 7 May). Search: arXiv title search + awesome-generative-ai-guide survey list.", { x: M, y: 6.05, w: 8.2, h: 0.45, fontFace: BODY, fontSize: 11, color: INK2, margin: 0, isTextBox: true });
  } else if (s.layout === "full") {
    header(slide, s, n);
    fitImage(slide, s.img, M, 1.55, W - 2 * M, s.takeaway ? 4.65 : 5.3);
    if (s.takeaway) takeaway(slide, s.takeaway, s.section);
  } else { // split
    header(slide, s, n);
    const imgW = 8.3;
    fitImage(slide, s.img, M, 1.6, imgW, s.takeaway ? 4.6 : 5.2);
    const x = M + imgW + 0.3, w = W - M - x;
    const items = s.stats || s.side;
    const boxH = Math.min(1.15, (s.takeaway ? 4.55 : 5.1) / items.length - 0.15);
    items.forEach(([t, d], i) => {
      const y = 1.65 + i * (boxH + 0.15);
      slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: boxH, rectRadius: 0.08, fill: { color: TINTS[s.section] }, line: { color: TINTS[s.section] } });
      const big = !!s.stats;
      slide.addText([{ text: t, options: { bold: true, fontSize: big ? 24 : 15, color: big ? SECCOL[s.section] : INK, breakLine: true } }, { text: d, options: { fontSize: 12, color: INK2 } }],
        { x: x + 0.15, y, w: w - 0.3, h: boxH, fontFace: big ? HEAD : BODY, valign: "middle", margin: 0, isTextBox: true });
    });
    if (s.takeaway) takeaway(slide, s.takeaway, s.section);
  }
  slide.addNotes(s.notes);
}

const out = path.join(ROOT, "slides", "short_story_deck.pptx");
pres.writeFile({ fileName: out }).then(() => {
  console.log("wrote", out);
  // ---- video script from the same notes
  let md = "# Video script — \"The Harness Is the Product\" (target 15–16 minutes)\n\n";
  md += "Record with the deck in `slides/short_story_deck.pdf` (or the .pptx in presenter view). Each section below is one slide; the narration is identical to the speaker notes in the .pptx. Read it at a natural pace (~130 words/min), pause on each chart for 3–5 seconds, and point at the numbers you mention.\n\n";
  let total = 0;
  S.forEach((s, i) => {
    const words = s.notes.split(/\s+/).length; total += words;
    const title = s.kind === "title" ? "Title" : s.kind === "closing" ? "Four lessons to take home" : s.title;
    md += `## Slide ${i + 1} — ${title}\n*~${Math.round(words / 130 * 60 + 10)} s*\n\n${s.notes}\n\n`;
  });
  md += `---\nTotal narration: ${total} words ≈ ${(total / 130).toFixed(1)} min of speech at 130 wpm, plus ~10 s per slide for transitions and pauses on charts ≈ ${((total / 130) + S.length * 10 / 60).toFixed(1)} min. If the recording runs short of 15 minutes, expand on the "My two cents" points or walk through the figures in more detail.\n`;
  fs.writeFileSync(path.join(ROOT, "video", "video_script.md"), md);
  console.log("wrote video/video_script.md", total, "words");
});
