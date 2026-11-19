/*
 * Builds slides/short_story_deck.pptx and slides/speaker_notes.md from one source of truth.
 *   npm install pptxgenjs@3.12.0
 *   node scripts/build_deck.js
 * Figures must exist first:  python scripts/llmvisor_toy_experiment.py && python scripts/make_figures.py
 */
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const ROOT = path.resolve(__dirname, "..");
const FIG = (f) => path.join(ROOT, "figures", f);
const sizeOf = (f) => { const b = fs.readFileSync(FIG(f)); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };

// ------------------------------------------------------------------ theme
const INK = "14182E", INK2 = "4A4D5C", BG = "FFFFFF", DARK = "14182E";
const ORANGE = "EB6834", TEAL = "1BAF7A", BLUE = "2A78D6", RED = "E34948", VIOLET = "6250D6", AMBER = "EDA100";
const TINTS = { PROBLEM: "F8DADA", METHOD: "DBE8F8", RESULTS: "D3F0E5", "MY EXPERIMENT": "FBECC9", CONTEXT: "E1DDF7", SYNTHESIS: "F0EFEC" };
const SECCOL = { PROBLEM: RED, METHOD: BLUE, RESULTS: "0F8A5F", "MY EXPERIMENT": "B07800", CONTEXT: VIOLET, SYNTHESIS: INK };
const HEAD = "Cambria", BODY = "Calibri";

// ------------------------------------------------------------------ content
const S = [
  { kind: "title",
    notes: `Hi, I'm Pranjal Shrivastava. My short story is about LLMVisor, a paper from Morley Mao's group at the University of Michigan and ByteDance, posted to arXiv in August 2026. It asks a simple question with big consequences: when many customers share one GPU batch, who pays for what? I'll walk through the problem, the model's architecture, the paper's results tables, a small simulation I built to test its design choices, and how it fits with two recent surveys on KV-cache serving and with this year's work on multi-tenant fairness. I'll close with my own take.` },
  { section: "PROBLEM", title: "Co-batching makes LLM serving efficient, and opaque", img: "fig01_serving_workflow.png", layout: "split",
    stats: [["0.4%", "SM utilisation of GPT-J 6B on an A100 at batch size 1 (cited by the paper)"], ["1 batch", "many tenants: whose GPU time was it?"], ["3 needs", "fair quotas · admission control · billing"]],
    notes: `Hosted LLM endpoints batch requests from many customers together, because a GPU serving one request at a time sits almost idle. The paper cites GPT-J 6B on an A100 using about 0.4 percent of its streaming multiprocessors at batch size one. But once requests share a batch, nobody knows how much GPU time each one consumed. That breaks fair quotas, admission control and billing. CPUs solved this decades ago with VMs, cgroups and burst credits. GPUs have MIG partitioning, but it's rigid. LLMVisor proposes a software primitive: real-time, per-request latency attribution that runs inside the scheduler, shown here in blue.` },
  { section: "PROBLEM", title: "Why attributing GPU time is hard", img: "fig02_roofline.png", layout: "split",
    side: [["Coupled requests", "costs are shared inside a batch"], ["Two phases", "prefill compute-bound, decode memory-bound"], ["Nonlinear", "attention ∝ p², KV reads ∝ context"], ["Hardware-dependent", "model, TP degree, GPU"], ["µs budget", "the scheduler runs every few ms"]],
    notes: `The paper gives five reasons this is hard. Requests are coupled. There are two phases with different bottlenecks. Costs are nonlinear: attention grows with the square of prompt length, and decode cost depends on how much KV cache is read. Throughput changes with model, tensor parallelism and hardware. And the scheduler runs every few milliseconds, so attribution must take microseconds. The roofline plot on the left is my illustration. Small-batch decode sits far down the memory-bandwidth slope, while long prefills sit on the compute ceiling. One formula has to cover both.` },
  { section: "METHOD", title: "A taxonomy of attribution approaches", img: "fig03_attribution_approaches.png", layout: "full",
    takeaway: "LLMVisor = roofline physics for the features + data-fitted coefficients + a linear form for additivity",
    notes: `The paper sorts prior work into three families, and I added LLMVisor as the fourth row. Black-box ML predictors like random forests can be accurate, but they predict only a batch total and take milliseconds. Analytical roofline models are interpretable and fast but often inaccurate, and they give no per-request split. Token-count proxies, made popular by the VTC fair scheduler at OSDI 2024, are cheap and additive but ignore context and batching. LLMVisor takes the physics from the roofline, fits the coefficients from data like an ML model, and stays linear so the shares add up.` },
  { section: "METHOD", title: "The model: four physical costs, two regimes", img: "fig04_llmvisor_model.png", layout: "full",
    takeaway: "Four coefficient sets in total (prefill / decode × memory-bound / compute-bound), fitted by OLS on warm-up runs",
    notes: `Here is the whole model. For each request it tracks p, the tokens processed this step, and c, the cached context it must attend to. Batch latency is a constant beta for streaming weights, plus a term for total tokens processed, which covers MLP compute, plus total context, which covers KV-cache memory traffic, plus the sum of p squared for quadratic self-attention, plus a batch-size term. Because the feed-forward network moves from memory-bound to compute-bound as tokens grow, there are two coefficient sets per phase, so four in total. They're fitted with ordinary least squares on short profiling runs.` },
  { section: "METHOD", title: "Additivity turns one equation into a billing system", img: "fig05_additive_attribution.png", layout: "split",
    side: [["Closed form", "each request's share = its own terms + its part of the shared terms"], ["Sums to the total", "per-tenant usage = Σ of its request shares"], ["µs-scale", ">100× faster than ML predictors (paper)"], ["In the loop", "prototype runs in vLLM's scheduling path"]],
    notes: `Because the model is a sum of per-request terms, each request's share comes in closed form, and the shares add back to the batch total. Per-tenant usage is just the sum of that tenant's shares. This chart uses coefficients from my toy model. A 14,000-token document takes about two thirds of the step, and the orange slice is quadratic attention, which a token counter would never charge for. The authors report microsecond-scale runtime, more than a hundred times faster than a random forest, and a prototype running inside vLLM's scheduler.` },
  { section: "RESULTS", title: "Evaluation setup", layout: "table",
    notes: `The evaluation runs on vLLM 0.7.3 and uses its internal profiler for ground truth at every step. There are two server types: four H100s with tensor parallelism one, two and four, and eight A100s with tensor parallelism one and two. The models are Llama 3.1 8B and Qwen 2.5 14B and 32B. Workloads range from 128 to 2,048 concurrent requests and push total tokens up to 90 percent of KV-cache capacity. The metrics are R squared and relative error at p90 and p99, against the VTC token-count baseline. I like that they report tails, since tails are what violate SLOs.` },
  { section: "RESULTS", title: "Prefill: both track the trend, LLMVisor fixes the tail", img: "fig06_prefill_results.png", layout: "full",
    takeaway: "Excluding two outlier cells: p90 0.05 → 0.02 (2.5×), p99 0.30 → 0.09 (3.3×) · note LLMVisor's own outlier on Llama-8B/H1",
    notes: `This is Table 1, prefill. Both models have R squared near one, because prefill is dominated by roughly linear MLP compute. The gap is in the tail. Leaving out the two outlier cells, average p90 error falls from 0.05 to 0.02, and p99 from 0.30 to 0.09. The quadratic attention term is what makes the difference. To be fair, LLMVisor has its own bad cell: on Llama 8B on one H100, its p99 error of 0.92 is worse than VTC's.` },
  { section: "RESULTS", title: "Decode: token counting breaks down", img: "fig07_decode_results.png", layout: "full",
    takeaway: "Average p90 0.21 → 0.06 (3.5×) and p99 0.44 → 0.10 (4.4×) across nine model × hardware configurations",
    notes: `Decode is where the baseline really struggles. Every request adds exactly one token per step, so a token counter can't see that one request reads 200 tokens of context and another reads 16,000. VTC's p90 error averages 0.21 and its p99 averages 0.44, reaching 0.88. LLMVisor brings those down to 0.06 and 0.10, which is three and a half and four point four times better.` },
  { section: "RESULTS", title: "Decode fit quality", img: "fig08_decode_r2.png", layout: "split",
    stats: [["0.778", "VTC R² on Llama-8B / H2: misses even the trend"], ["> 0.97", "LLMVisor R² in every configuration"], ["Σ cᵢ", "the context term is what decode needed"]],
    notes: `Looking at R squared for decode makes the point sharper. On Llama 8B with two H100s, VTC's R squared drops to 0.778. It doesn't even capture the overall trend. LLMVisor stays above 0.97 everywhere. The difference is the context term, which captures KV-cache memory traffic.` },
  { section: "RESULTS", title: "Headline: 2.5–4.4× lower tail error", img: "fig09_headline.png", layout: "full",
    takeaway: "A five-coefficient linear model beats token counting across 3 models, 2 GPU types and 5 parallelism settings",
    notes: `Here's the summary in one chart: two and a half to four point four times lower tail error than token counting, across three models, two GPU generations and five parallelism settings, from a model with a handful of coefficients.` },
  { section: "MY EXPERIMENT", title: "My synthetic re-run: the same pattern appears", img: "fig10_toy_scatter.png", layout: "full",
    takeaway: "Synthetic roofline simulator (Llama-8B-like on H100-like specs) · 70/30 split · not the paper's data",
    notes: `The paper is short and has no ablation, so I built a small synthetic simulator. It models a Llama-8B-like model on an H100-like GPU, with quadratic attention, KV reads, small-batch inefficiency, per-step overhead and three percent jitter. I fit both models on 70 percent of the batches and tested on the rest. To be clear, these are not the paper's numbers, but the pattern matches. Token counting fans out in the tail for long prefills and large-context decodes. The LLMVisor-style model stays on the diagonal, with p99 error around 8 percent in both phases.` },
  { section: "MY EXPERIMENT", title: "Ablation: which term earns its place?", img: "fig11_toy_ablation.png", layout: "full",
    takeaway: "Prefill needs the p² term (p99 0.08 → 0.31 without it) · decode needs the context term (0.08 → 0.20)",
    notes: `This is the ablation I wanted, removing one term at a time. In prefill, dropping the p-squared attention term pushes p99 error from 0.08 to 0.31. In decode, dropping the context term pushes it from 0.08 to 0.20, close to plain token counting. The two-segment split and the batch term barely mattered in my simulator. But its efficiency curve is smooth, so I'd treat that as something to check on real GPUs, not a reason to remove them.` },
  { section: "MY EXPERIMENT", title: "Fast enough for every scheduling step", img: "fig12_toy_runtime.png", layout: "split",
    stats: [["~5 µs", "all 256 per-request shares"], ["~1.3 ms", "random forest, batch total only"], ["~275×", "speed-up, consistent with the paper's '>100×'"]],
    notes: `Speed is the other half of the argument. On my laptop CPU, computing all 256 per-request shares for a decode batch took about five microseconds. A hundred-tree random forest took about 1.3 milliseconds just to predict the batch total, with no per-request split. That's roughly 275 times slower, in line with the paper's claim of more than a hundred times.` },
  { section: "MY EXPERIMENT", title: "Who pays for quadratic attention?", img: "fig13_toy_tenant_billing.png", layout: "split",
    side: [["Setup", "chat tenant + long-document tenant, 400 mixed prefill batches"], ["Reference", "marginal cost of each request (simulator only)"], ["Result", "token counting under-charges long prompts by ~2 pts; LLMVisor-style lands within 0.6"]],
    notes: `Finally, does better prediction change the bill? I mixed a chat tenant with short prompts and a document tenant with 8,000 to 32,000-token prompts. Then I compared each accounting method with a marginal-cost reference you can only compute in a simulator. Token counting charges the document tenant 85 percent of GPU time. The reference says 87.1 percent, and the LLMVisor-style model says 86.5. Two points sounds small, but across a fleet it's a steady subsidy from short-prompt users to long-prompt users.` },
  { section: "CONTEXT", title: "Two July-2026 surveys: KV cache is the new centre of serving", img: "fig14_kv_cache_taxonomies.png", layout: "full",
    takeaway: "Li et al. list 'tail-latency attribution' among seven missing measurements: exactly LLMVisor's target",
    notes: `For context I read two July 2026 surveys on KV-cache serving. Jiang and colleagues organise the field by behaviour. Temporal covers scheduling, overlap and disaggregation. Spatial covers placement across GPU, CPU and SSD. Structural covers quantization, low-rank approximation, eviction and reuse. They note that tail-latency reporting is sparse. Li, Wang and Chen classify more than thirty systems on four axes, locality, lifetime, ownership and substrate, which gives five archetypes from vLLM to Mooncake. Their list of missing measurements includes tail-latency attribution, which is exactly LLMVisor's target.` },
  { section: "CONTEXT", title: "KV-cache quantization leaderboard", img: "fig15_kv_quant_leaderboard.png", layout: "split",
    side: [["8 → ~1–2 bits", "per KV element across 17 methods"], ["Why it matters here", "LLMVisor's Σcᵢ assumes a fixed byte cost per cached token"], ["Next step", "features for KV precision, tier and remote fetches"]],
    notes: `The structural branch has its own leaderboard. KV-cache quantization methods now store each element at anywhere from 8 bits down to about one or two. This matters for LLMVisor because its context term assumes a fixed memory cost per cached token. Once KV is quantized, offloaded to the CPU or fetched from another node, that cost changes, and the model will need features for where and how the KV cache is stored.` },
  { section: "CONTEXT", title: "Fairness is moving from throughput to latency to agents", img: "fig16_fairness_landscape.png", layout: "full",
    takeaway: "Every fairness or isolation policy needs the same primitive: an accurate, cheap per-request cost",
    notes: `LLMVisor also sits in a fast-moving line of fairness work. vLLM made continuous batching the default. VTC made weighted token counts the fairness currency. DriftSched re-estimates token budgets at runtime. FairInference, from Shenker, Zaharia and colleagues, guarantees each token arrives within delta of its isolated latency. And November's work on agentic serving argues fairness has to be measured across a whole multi-call agent task. Every one of these needs an accurate, cheap per-request cost. That's why I see LLMVisor less as a scheduler and more as a measurement layer.` },
  { section: "SYNTHESIS", title: "My two cents", img: "fig17_two_cents.png", layout: "full",
    takeaway: "Fair multi-tenant serving needs a meter before it needs a policy: LLMVisor is a credible first meter",
    notes: `My take. I like the physics-informed features: when the model is wrong, you know which cost it misjudged. I like that additivity gives you quotas, admission and billing from one equation, and that it's fast enough for every decode step. What I'd want next: end-to-end scheduling results, not just prediction error. Support for chunked prefill, prefix caching, speculative decoding, MoE and disaggregated KV. Clear rules for splitting beta and choosing the regime boundary. An accuracy comparison with ML predictors. And a plan for drift when engines and drivers change.` },
  { kind: "closing",
    notes: `To wrap up. Co-batching makes serving efficient but opaque, and attribution restores visibility. Token counts are fine on average but fail in the tail, and LLMVisor cuts tail error by two and a half to four point four times. A small, physics-informed linear model is enough when its features match real hardware costs. And the next test is the quantized, tiered, disaggregated KV cache. The article, slides, simulator and figure code are all in my GitHub repository. Thank you.` },
];

const SETUP = [
  ["Engine", "vLLM v0.7.3, internal profiler for per-step ground truth"],
  ["Hardware", "4× H100 SXM 80 GB (TP 1/2/4 → H1/H2/H4) · 8× A100 SXM 80 GB (TP 1/2 → A1/A2)"],
  ["Models", "Llama 3.1-8B · Qwen 2.5-14B · Qwen 2.5-32B"],
  ["Workloads", "128–2,048 concurrent requests; total tokens 4,096 → 90% of KV-cache capacity; high-variance lengths"],
  ["Phases", "prefill and decode, modelled separately"],
  ["Metrics", "R² · relative error at p90 and p99"],
  ["Baseline", "VTC-style linear token-count model (OSDI '24): no batch size, no context length"],
];

// ------------------------------------------------------------------ build
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.author = "Pranjal Shrivastava";
pres.title = "Who Pays for the Batch? LLMVisor";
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
  slide.addText("Who Pays for the Batch? · LLMVisor short story · P. Shrivastava", { x: M, y: H - 0.42, w: 7, h: 0.3, fontFace: BODY, fontSize: 10, color: "8A8984", margin: 0, isTextBox: true });
}

function takeaway(slide, text, sec) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y: 6.33, w: W - 2 * M, h: 0.62, rectRadius: 0.1, fill: { color: TINTS[sec] }, line: { color: TINTS[sec] } });
  slide.addText(text, { x: M + 0.25, y: 6.33, w: W - 2 * M - 0.5, h: 0.62, fontFace: BODY, fontSize: 15, bold: true, color: INK, valign: "middle", margin: 0, isTextBox: true });
}

let n = 0;
for (const s of S) {
  n++;
  const slide = pres.addSlide();
  if (s.kind === "title") {
    slide.background = { color: DARK };
    slide.addText("SHORT STORY · LLMOPS / LLM SERVING · arXiv 2608.08382", { x: M + 0.2, y: 1.2, w: 11, h: 0.4, fontFace: BODY, fontSize: 14, bold: true, color: ORANGE, charSpacing: 2, margin: 0, isTextBox: true });
    slide.addText("Who Pays for the Batch?", { x: M + 0.2, y: 1.8, w: 12, h: 1.1, fontFace: HEAD, fontSize: 54, bold: true, color: "FFFFFF", margin: 0, isTextBox: true });
    slide.addText("LLMVisor and the missing accounting layer of multi-tenant LLM serving, with context from 2026 surveys on KV-cache serving and fairness", { x: M + 0.2, y: 2.95, w: 10.8, h: 1.1, fontFace: BODY, fontSize: 20, color: "CADCFC", margin: 0, isTextBox: true });
    slide.addText([{ text: "Pranjal Shrivastava", options: { bold: true, breakLine: true } }, { text: "San José State University · November 2026" }], { x: M + 0.2, y: 5.3, w: 7, h: 0.9, fontFace: BODY, fontSize: 18, color: "FFFFFF", margin: 0, isTextBox: true });
    slide.addText([{ text: "Paper: ", options: { bold: true } }, { text: "Jin, Liu, Shan, Xu, Zhang, Xie, Mao (U. Michigan & ByteDance), ML for Systems @ NeurIPS 2025" }],
      { x: 7.6, y: 5.3, w: 5.2, h: 0.9, fontFace: BODY, fontSize: 13, color: "CADCFC", margin: 0, isTextBox: true });
  } else if (s.kind === "closing") {
    slide.background = { color: DARK };
    slide.addText("Four takeaways", { x: M + 0.2, y: 0.7, w: 12, h: 0.9, fontFace: HEAD, fontSize: 40, bold: true, color: "FFFFFF", margin: 0, isTextBox: true });
    const L = [["1", "Co-batching is efficient but opaque", "per-request attribution restores visibility without losing throughput", BLUE],
               ["2", "Token counts fail in the tail", "LLMVisor cuts p90/p99 error by 2.5–4.4×", ORANGE],
               ["3", "Small, physics-informed models suffice", "five interpretable coefficients, µs per step", TEAL],
               ["4", "The KV cache is the next test", "quantized, tiered, disaggregated KV needs new features", VIOLET]];
    L.forEach(([k, t, d, c], i) => {
      const y = 1.85 + i * 1.05;
      slide.addShape(pres.shapes.OVAL, { x: M + 0.2, y, w: 0.75, h: 0.75, fill: { color: c }, line: { color: c } });
      slide.addText(k, { x: M + 0.2, y, w: 0.75, h: 0.75, fontFace: HEAD, fontSize: 24, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
      slide.addText([{ text: t, options: { bold: true, fontSize: 22, color: "FFFFFF", breakLine: true } }, { text: d, options: { fontSize: 15, color: "CADCFC" } }],
        { x: M + 1.2, y: y - 0.08, w: 11, h: 0.92, fontFace: BODY, margin: 0, valign: "middle", isTextBox: true });
    });
    slide.addText("Article, slides, simulator and figure code: github.com/Pranjal101Shrivastava/short_story_assignment", { x: M + 0.2, y: 6.45, w: 12, h: 0.45, fontFace: BODY, fontSize: 15, color: ORANGE, margin: 0, isTextBox: true });
  } else if (s.layout === "table") {
    header(slide, s, n);
    const rows = SETUP.map(([k, v], i) => [
      { text: k, options: { bold: true, color: "FFFFFF", fill: { color: i % 2 ? "1F7A57" : "0F8A5F" } } },
      { text: v, options: { fill: { color: i % 2 ? "FFFFFF" : "F2F2F0" } } }]);
    slide.addTable(rows, { x: M, y: 1.7, w: W - 2 * M, colW: [2.2, W - 2 * M - 2.2], fontFace: BODY, fontSize: 15, color: INK, rowH: 0.58, border: { type: "solid", pt: 0.5, color: "E4E3DF" }, margin: 0.1, valign: "middle" });
    takeaway(slide, "Tail metrics (p90 / p99) matter more than R² for a scheduler: one bad estimate in 100 steps is what breaks an SLO", "RESULTS");
  } else if (s.layout === "full") {
    header(slide, s, n);
    fitImage(slide, s.img, M, 1.55, W - 2 * M, s.takeaway ? 4.65 : 5.3);
    if (s.takeaway) takeaway(slide, s.takeaway, s.section);
  } else {
    header(slide, s, n);
    const imgW = 8.3;
    fitImage(slide, s.img, M, 1.6, imgW, 5.2);
    const x = M + imgW + 0.3, w = W - M - x;
    const items = s.stats || s.side;
    const boxH = Math.min(1.25, 5.1 / items.length - 0.15);
    items.forEach(([t, d], i) => {
      const y = 1.65 + i * (boxH + 0.15);
      slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: boxH, rectRadius: 0.08, fill: { color: TINTS[s.section] }, line: { color: TINTS[s.section] } });
      const big = !!s.stats;
      slide.addText([{ text: t, options: { bold: true, fontSize: big ? 24 : 15, color: big ? SECCOL[s.section] : INK, breakLine: true } }, { text: d, options: { fontSize: 12, color: INK2 } }],
        { x: x + 0.15, y, w: w - 0.3, h: boxH, fontFace: big ? HEAD : BODY, valign: "middle", margin: 0, isTextBox: true });
    });
  }
  slide.addNotes(s.notes);
}

const out = path.join(ROOT, "slides", "short_story_deck.pptx");
pres.writeFile({ fileName: out }).then(() => {
  console.log("wrote", out);
  let md = "# Speaker notes: \"Who Pays for the Batch? LLMVisor\"\n\nThese are the presenter notes embedded in `short_story_deck.pptx`, one section per slide.\n\n";
  let total = 0;
  S.forEach((s, i) => {
    total += s.notes.split(/\s+/).length;
    const title = s.kind === "title" ? "Title" : s.kind === "closing" ? "Four takeaways" : s.title;
    md += `## Slide ${i + 1}: ${title}\n\n${s.notes}\n\n`;
  });
  fs.writeFileSync(path.join(ROOT, "slides", "speaker_notes.md"), md);
  console.log("wrote slides/speaker_notes.md", total, "words");
});
