"""
Generate every figure used in the Medium article and the slide deck.

All numbers are transcribed from the surveys cited in papers/selected_papers.md
(table / section references are given next to each dataset below). Diagrams are
my own drawings of the taxonomies described in those surveys.

Run:  python scripts/make_figures.py      -> writes PNGs into figures/
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = Path(__file__).resolve().parent.parent / "figures"
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- style
SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#8a8984"
GRID = "#e4e3df"
# categorical palette, fixed order (validated reference palette)
C = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
TINT = {  # light tints of the same hues for diagram boxes
    0: "#dbe8f8", 1: "#fbe1d6", 2: "#d3f0e5", 3: "#fbecc9",
    4: "#f9e2eb", 5: "#d1ead1", 6: "#e1ddf7", 7: "#f8dada",
}

plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "font.family": "DejaVu Sans", "font.size": 11,
    "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.titlecolor": INK, "axes.titleweight": "bold", "axes.titlesize": 14,
    "axes.spines.top": False, "axes.spines.right": False,
})


def save(fig, name, source):
    fig.text(0.01, 0.01, f"Source: {source}  |  Figure: P. Shrivastava", fontsize=8, color=MUTED, ha="left")
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    print("wrote", name)


def box(ax, x, y, w, h, text, fc, ec=None, fs=10, bold=False, color=INK, r=0.02):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.006,rounding_size={r}",
                       fc=fc, ec=ec or fc, lw=1.4)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=color, weight="bold" if bold else "normal", wrap=True, linespacing=1.3)


def arrow(ax, x1, y1, x2, y2, color=INK2, lw=1.6, style="-|>"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=14,
                                 color=color, lw=lw, shrinkA=2, shrinkB=2))


def canvas(w=12, h=6.5):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    return fig, ax


def style_axes(ax, xgrid=True):
    ax.grid(axis="x" if xgrid else "y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


# ====================================================================== 01
def fig_stack_map():
    fig, ax = canvas(13, 7)
    ax.text(0.5, 0.96, "The 2026 agent stack, as seen through ten recent surveys", ha="center",
            fontsize=16, weight="bold", color=INK)
    lanes = [
        ("BUILD", 0, [("Harness design\nGuo et al. · 2606.20683", 0), ("Memory & persistent state\nDing et al. · 2606.30306\nLuo et al. · 2605.06716", 0),
                      ("Agentic skills / tools\nBadhe et al. · 2608.29596", 0), ("Reasoning SFT\nYu et al. · 2610.37681", 0)]),
        ("EVALUATE", 2, [("Agent-as-a-Judge\nYou et al. · 2611.18067", 2), ("Benchmark compression\nLing et al. · 2610.18248", 2)]),
        ("SHIP & OPERATE", 3, [("Edge / on-device deployment\nMaliakkal et al. · 2611.09075", 3), ("SE lifecycle for agents\nGe et al. · 2611.23260", 3)]),
        ("GOVERN", 7, [("Specify · verify · enforce\nDantas et al. · 2608.14590", 7), ("Safety of self-evolving agents\nChen et al. · 2610.00093", 7)]),
    ]
    y = 0.80
    for name, ci, items in lanes:
        ax.text(0.02, y - 0.06, name, fontsize=12, weight="bold", color=C[ci], va="center")
        n = len(items); w = 0.77 / 4 - 0.012
        for i, (t, _) in enumerate(items):
            box(ax, 0.22 + i * (w + 0.012), y - 0.13, w, 0.15, t, TINT[ci], fs=9.2)
        y -= 0.20
    save(fig, "fig01_agent_stack_map.png", "arXiv IDs shown in boxes")


# ====================================================================== 02
def fig_paradigms():
    fig, ax = canvas(13, 5.2)
    ax.text(0.5, 0.94, "Four paradigms of agent engineering: the bottleneck keeps moving", ha="center",
            fontsize=15, weight="bold", color=INK)
    phases = [
        ("Phase 1\nPrompt engineering", "How do I ask?\nfew-shot, CoT, self-consistency,\nToT, ReAct", 0),
        ("Phase 2\nWorkflows &\ncontext engineering", "What does the model see?\nRAG, memory, tool specs,\ncompression,\nprogressive disclosure", 2),
        ("Phase 3\nHarness engineering", "How does the run stay on track?\nsandbox, checkpoints, verifiers,\nrecovery, sub-agents", 3),
        ("Phase 4\nAgent-native training", "What gets learned in weights?\nagentic RL, co-evolution of\nmodel + harness", 6),
    ]
    w = 0.215
    for i, (title, body, ci) in enumerate(phases):
        x = 0.03 + i * (w + 0.027)
        box(ax, x, 0.55, w, 0.22, title, C[ci], fs=11.5, bold=True, color="white")
        box(ax, x, 0.13, w, 0.38, body, TINT[ci], fs=10)
        if i < 3:
            arrow(ax, x + w + 0.002, 0.66, x + w + 0.025, 0.66)
    ax.text(0.5, 0.04, "The phases coexist today; each one appeared because its predecessor hit a wall (Guo et al., 2026, §4).",
            ha="center", fontsize=10, color=INK2, style="italic")
    save(fig, "fig02_four_paradigms.png", "Guo et al., arXiv 2606.20683, Fig. 5 / §4")


# ====================================================================== 03
def fig_harness():
    fig, ax = canvas(12, 7)
    ax.text(0.5, 0.95, "Agent = foundation model + execution harness", ha="center", fontsize=16, weight="bold")
    box(ax, 0.38, 0.42, 0.24, 0.16, "Foundation model\n(cognitive engine)", C[0], fs=12, bold=True, color="white")
    comps = [
        ("Observation\ninterface", "what the model perceives", 0.05, 0.72),
        ("Context\nmanager", "what enters the window, when", 0.38, 0.75),
        ("Control\nloop", "who acts next, when to stop", 0.71, 0.72),
        ("Action\ninterface", "tools, shell, browser, MCP", 0.71, 0.12),
        ("State & artifact\nstore", "checkpoints, plans, diffs, logs", 0.38, 0.09),
        ("Verification &\ngovernance", "tests, judges, policies, HITL", 0.05, 0.12),
    ]
    for t, sub, x, y in comps:
        box(ax, x, y, 0.24, 0.13, "", TINT[3])
        ax.text(x + 0.12, y + 0.085, t.replace("\n", " "), ha="center", va="center", fontsize=11, weight="bold", color=INK)
        ax.text(x + 0.12, y + 0.035, sub, ha="center", va="center", fontsize=9, color=INK2)
        arrow(ax, x + 0.12, y + (0 if y > 0.5 else 0.13), 0.5, 0.58 if y > 0.5 else 0.42, color=MUTED, lw=1.0, style="<|-|>")
    ax.text(0.97, 0.5, "Environment\n(repo, web,\nOS, APIs)", ha="right", va="center", fontsize=11, color=C[2], weight="bold")
    save(fig, "fig03_harness_anatomy.png", "Guo et al., arXiv 2606.20683, Fig. 3 / §5")


# ====================================================================== 04
def fig_terminal_bench():
    # Guo et al. 2606.20683 §7.4 – same model, different harness, Terminal-Bench 2.0
    rows = [
        ("GPT-5", 33.9, "Mini-SWE-Agent", 49.6, "Codex CLI"),
        ("GPT-5.3-Codex", 64.7, "Terminus 2", 78.4, "SageAgent"),
        ("Claude Opus 4.6", 58.0, "Claude Code", 76.4, "Meta-Harness"),
        ("Gemini 3.1 Pro", 59.4, "Gemini CLI", 80.2, "TongAgents"),
    ]
    fig, ax = plt.subplots(figsize=(11, 4.8))
    for i, (m, lo, lo_h, hi, hi_h) in enumerate(rows):
        ax.plot([lo, hi], [i, i], color=GRID, lw=6, solid_capstyle="round", zorder=1)
        ax.scatter([lo], [i], s=110, color=C[1], zorder=3, edgecolor=SURFACE, linewidth=2)
        ax.scatter([hi], [i], s=110, color=C[0], zorder=3, edgecolor=SURFACE, linewidth=2)
        ax.text(lo - 1.2, i, f"{lo:.1f}%  {lo_h}", ha="right", va="center", fontsize=9.5, color=INK2)
        ax.text(hi + 1.2, i, f"{hi:.1f}%  {hi_h}", ha="left", va="center", fontsize=9.5, color=INK2)
        ax.text((lo + hi) / 2, i + 0.28, f"+{hi - lo:.1f} pts", ha="center", fontsize=9.5, color=INK, weight="bold")
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.set_xlim(10, 105); ax.set_ylim(-0.6, len(rows) - 0.3)
    ax.set_xlabel("Terminal-Bench 2.0 accuracy (%)")
    ax.set_title("Same model, different harness: Terminal-Bench 2.0 spread", loc="left")
    ax.scatter([], [], color=C[1], label="weakest observed harness"); ax.scatter([], [], color=C[0], label="strongest observed harness")
    ax.legend(frameon=False, loc="lower right", fontsize=9)
    style_axes(ax)
    save(fig, "fig04_terminal_bench_spread.png", "Guo et al., arXiv 2606.20683, §7.4 (official TB 2.0 leaderboard)")


# ====================================================================== 05
def fig_webarena():
    # Guo et al. 2606.20683 Table IX – model-only vs best harness on WebArena
    rows = [("GPT-3.5", 8.9, 29.1), ("GPT-4", 14.9, 33.0), ("GPT-4 Turbo", 16.5, 45.7),
            ("GPT-4o", 13.1, 54.6), ("R1-Distill-Llama-8B", 8.5, 43.6),
            ("Llama-3.2-1B", 2.4, 24.1), ("Llama-3.1-8B", 5.6, 48.5)]
    rows.sort(key=lambda r: r[2] - r[1])
    fig, ax = plt.subplots(figsize=(11, 5.2))
    for i, (m, lo, hi) in enumerate(rows):
        ax.plot([lo, hi], [i, i], color=GRID, lw=6, solid_capstyle="round", zorder=1)
        ax.scatter([lo], [i], s=100, color=MUTED, zorder=3, edgecolor=SURFACE, linewidth=2)
        ax.scatter([hi], [i], s=100, color=C[2], zorder=3, edgecolor=SURFACE, linewidth=2)
        ax.text(hi + 1, i, f"{hi:.1f}%  (+{hi - lo:.1f})", va="center", fontsize=9.5, color=INK2)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.set_xlim(0, 70)
    ax.set_xlabel("WebArena task success (%)")
    ax.set_title("WebArena: what a harness adds on top of the bare model", loc="left")
    ax.scatter([], [], color=MUTED, label="model only"); ax.scatter([], [], color=C[2], label="best reported harness")
    ax.legend(frameon=False, loc="lower right", fontsize=9)
    style_axes(ax)
    save(fig, "fig05_webarena_spans.png", "Guo et al., arXiv 2606.20683, Table IX")


# ====================================================================== 06
def fig_swebench():
    # Guo et al. 2606.20683 Table VII
    left = [("SWE-agent", 33.6), ("SWE-agent + tools", 49.0), ("Agentless", 50.8),
            ("AutoCodeRover", 51.8), ("OpenHands + CodeAct 2.1", 53.0), ("PatchPilot", 53.6)]
    right = [("SWE-agent + tools", 73.2), ("mini-SWE-agent\n(~100 lines)", 76.8),
             ("OpenHands + CodeAct 2.1", 77.6), ("Vendor scaffold", 80.9)]
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), gridspec_kw={"width_ratios": [6, 4]})
    for ax, data, title, col in [(axes[0], left, "Claude 3.5 Sonnet: six scaffolds", C[0]),
                                 (axes[1], right, "Claude Opus 4 / 4.5: minimal ≈ maximal", C[6])]:
        names = [d[0] for d in data]; vals = [d[1] for d in data]
        bars = ax.barh(range(len(vals)), vals, color=col, height=0.6)
        for i, v in enumerate(vals):
            ax.text(v + 0.8, i, f"{v:.1f}%", va="center", fontsize=10, color=INK)
        ax.set_yticks(range(len(vals)), names)
        ax.set_xlim(0, 95); ax.set_title(title, loc="left", fontsize=12.5)
        ax.set_xlabel("SWE-bench Verified resolved (%)")
        style_axes(ax)
    fig.suptitle("SWE-bench Verified: the scaffold is worth up to 20 points on a fixed model",
                 x=0.01, ha="left", fontsize=15, weight="bold", y=1.03)
    fig.tight_layout()
    save(fig, "fig06_swebench_scaffolds.png", "Guo et al., arXiv 2606.20683, Table VII")


# ====================================================================== 07
def fig_memory_evolution():
    fig, ax = canvas(13, 6.2)
    ax.text(0.5, 0.95, "Agent memory evolves: Storage → Reflection → Experience", ha="center", fontsize=16, weight="bold")
    stages = [
        ("STORAGE", "keep the trajectory\n(1 entry = 1 trace)", ["Linear (FIFO window,\nlong context)", "Vector (semantic +\nrecency/importance)", "Structured (tables,\nhierarchies, graphs)"], 0),
        ("REFLECTION", "refine one trajectory\n(critique → memory unit)", ["Introspection\n(self-critique)", "Environment\n(outcome-grounded)", "Coordination\n(multi-agent consensus)"], 3),
        ("EXPERIENCE", "abstract across many\ntrajectories (rules, skills)", ["Explicit (NL rules,\nskill libraries)", "Implicit (fine-tune\ninto weights)", "Hybrid (cache, then\ninternalize)"], 2),
    ]
    w = 0.29
    for i, (name, desc, subs, ci) in enumerate(stages):
        x = 0.03 + i * (w + 0.035)
        box(ax, x, 0.68, w, 0.17, f"{name}\n{desc}", C[ci], fs=10.5, bold=True, color="white")
        for j, s in enumerate(subs):
            box(ax, x, 0.47 - j * 0.16, w, 0.13, s, TINT[ci], fs=9.8)
        if i < 2:
            arrow(ax, x + w + 0.003, 0.765, x + w + 0.032, 0.765)
    ax.text(0.5, 0.025, "Frontier of the Experience stage: active exploration + cross-trajectory abstraction (Luo et al., 2026, §5)",
            ha="center", fontsize=10, color=INK2, style="italic")
    save(fig, "fig07_memory_evolution.png", "Luo et al., arXiv 2605.06716, §2.2 & §4")


# ====================================================================== 08
def fig_memory_skew():
    # Ding et al. 2606.30306 §1.1 – lifecycle-stage coverage in a 435-work corpus
    stages = [("retrieve", 269), ("write", 200), ("audit", 88), ("forget", 66), ("rollback", 27)]
    fig, ax = plt.subplots(figsize=(10, 4.4))
    cols = [C[0], C[0], C[7], C[7], C[7]]
    ax.bar([s[0] for s in stages], [s[1] for s in stages], color=cols, width=0.6)
    for i, (_, v) in enumerate(stages):
        ax.text(i, v + 5, f"{v}", ha="center", fontsize=11, color=INK, weight="bold")
    ax.set_ylabel("works (of 435) covering the stage")
    ax.set_title("Persistent-state research: lots of remembering, little un-remembering", loc="left")
    ax.text(3.0, 230, "governance end of the lifecycle", color=C[7], fontsize=10, ha="center")
    ax.text(0.5, 290, "accumulation end", color=C[0], fontsize=10, ha="center")
    ax.set_ylim(0, 320)
    style_axes(ax, xgrid=False)
    save(fig, "fig08_memory_lifecycle_skew.png", "Ding et al., arXiv 2606.30306, §1.1 / Table 3")


# ====================================================================== 09
def fig_skills():
    fig, ax = canvas(13, 6.6)
    ax.text(0.5, 0.95, "Agentic skills: a nine-stage lifecycle", ha="center", fontsize=16, weight="bold")
    stages = ["1 Discovery", "2 Authoring &\nrepresentation", "3 Storage /\nmemory", "4 Retrieval &\nrouting",
              "5 Composition &\norchestration", "6 Execution\n& repair", "7 Lifelong\nadaptation",
              "8 Evaluation", "9 Security &\ngovernance"]
    w = 0.095
    for i, s in enumerate(stages):
        x = 0.025 + i * (w + 0.013)
        ci = 7 if i == 8 else (2 if i == 7 else 0)
        box(ax, x, 0.62, w, 0.17, s, TINT[ci], fs=8.2, bold=True)
        if i < 8:
            arrow(ax, x + w, 0.705, x + w + 0.013, 0.705, lw=1.2)
    ax.text(0.5, 0.50, "A skill  s = (A, I, C, T, π, E)", ha="center", fontsize=14, weight="bold", color=INK)
    parts = [("A", "activation\ncondition"), ("I", "instructions\n(SKILL.md / SOP)"), ("C", "constraints &\npreconditions"),
             ("T", "tools it may\ncall"), ("π", "execution\npolicy"), ("E", "expected\neffects")]
    for i, (k, v) in enumerate(parts):
        x = 0.07 + i * 0.145
        box(ax, x, 0.17, 0.12, 0.22, f"{k}\n{v}", TINT[3], fs=9.5)
    ax.text(0.5, 0.06, "Skills = persistent + late-bound + composable + editable without retraining — but only partially verifiable before use.",
            ha="center", fontsize=10, color=INK2, style="italic")
    save(fig, "fig09_skill_lifecycle.png", "Badhe et al., arXiv 2608.29596, §1.2 & §3")


# ====================================================================== 10
def fig_judges():
    # You et al. 2611.18067 Table 3 – overall scores
    judges = [  # name, agentic?, RewardBench, RM-Bench, JudgeBench
        ("TIR-Judge-8B", True, 89.1, 83.7, 66.7),
        ("Agentic RM", True, 87.6, 64.9, 51.9),
        ("Multi-Agent Verif.", True, 82.9, 66.9, 44.8),
        ("VerifiAgent", True, 68.9, 60.4, 45.5),
        ("Themis-7B", True, 52.0, 50.2, 51.1),
        ("Think-RM-7B", False, 86.0, 73.9, 64.6),
        ("RRM-7B", False, 82.2, 70.4, 67.0),
        ("RM-R1-7B", False, 80.1, 72.4, 67.7),
    ]
    benches = ["RewardBench", "RM-Bench", "JudgeBench"]
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 5.0))
    for b, ax in enumerate(axes):
        order = sorted(judges, key=lambda j: j[2 + b])
        for i, j in enumerate(order):
            col = C[1] if j[1] else C[0]
            ax.barh(i, j[2 + b], color=col, height=0.62)
            ax.text(j[2 + b] + 0.8, i, f"{j[2 + b]:.1f}", va="center", fontsize=9, color=INK)
        ax.set_yticks(range(len(order)), [j[0] for j in order], fontsize=9)
        ax.tick_params(axis="y", labelleft=True)
        ax.set_xlim(0, 100); ax.set_title(benches[b], loc="left", fontsize=12)
        style_axes(ax)
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=C[1], label="agentic judge"), Patch(color=C[0], label="non-agentic reasoning reward model")],
               frameon=False, loc="upper right", ncol=2, fontsize=10, bbox_to_anchor=(1.0, 1.04))
    fig.suptitle("Agent-as-a-Judge: no uniform agentic advantage on fixed-pair judge benchmarks",
                 x=0.01, ha="left", fontsize=15, weight="bold", y=1.04)
    fig.tight_layout()
    save(fig, "fig10_judge_comparison.png", "You et al., arXiv 2611.18067, Table 3 (overall %)")


# ====================================================================== 11
def fig_judge_vs_llm():
    fig, ax = canvas(12, 5.6)
    ax.text(0.5, 0.95, "LLM-as-a-Judge vs Agent-as-a-Judge", ha="center", fontsize=16, weight="bold")
    # left
    box(ax, 0.04, 0.62, 0.17, 0.15, "evaluand +\nrubric (fixed)", TINT[0], fs=10)
    arrow(ax, 0.21, 0.695, 0.26, 0.695)
    box(ax, 0.26, 0.62, 0.17, 0.15, "LLM judge\n(one pass)", C[0], fs=10.5, bold=True, color="white")
    arrow(ax, 0.43, 0.695, 0.47, 0.695)
    ax.text(0.475, 0.695, "score", va="center", fontsize=10.5, color=INK)
    ax.text(0.24, 0.50, "Closed world: can only read what it is given", ha="center", fontsize=9.5, color=INK2, style="italic")
    # right
    box(ax, 0.55, 0.62, 0.15, 0.15, "evaluand", TINT[1], fs=10)
    arrow(ax, 0.70, 0.695, 0.74, 0.695)
    box(ax, 0.74, 0.58, 0.2, 0.23, "Agentic judge\nplan → check →\nupdate evidence", C[1], fs=10.5, bold=True, color="white")
    tools = [("tools: run code,\nsearch, inspect env", 0.60), ("memory of\nfindings", 0.76), ("sub-judges:\ncritic, verifier", 0.92)]
    for t, x in tools:
        box(ax, x - 0.07, 0.18, 0.14, 0.15, t, TINT[1], fs=8.8)
        arrow(ax, x, 0.33, 0.84, 0.58, color=MUTED, lw=1.0, style="<|-|>")
    ax.text(0.96, 0.86, "verdict + evidence", ha="right", fontsize=10.5, color=INK)
    ax.text(0.75, 0.05, "Four mechanisms: multi-agent collaboration · tool integration · memory · planning",
            ha="center", fontsize=9.5, color=INK2, style="italic")
    save(fig, "fig11_llm_vs_agent_judge.png", "You et al., arXiv 2611.18067, Fig. 1 & §3")


# ====================================================================== 12
def fig_compression():
    fig, ax = canvas(13, 6.2)
    ax.text(0.5, 0.95, "Benchmark compression: evaluating less without learning less (119 papers)", ha="center", fontsize=15, weight="bold")
    box(ax, 0.38, 0.75, 0.24, 0.1, "Benchmark compression", C[6], fs=12, bold=True, color="white")
    fams = [
        (0.03, "Single-benchmark\n(static subset)", ["Content-based\n(items only)", "Historical-response\n(IRT, anchors,\ntinyBenchmarks)", "Target-conditioned\n(cheap probes)"]),
        (0.28, "Cross-benchmark\n(static)", ["predict suite scores\nfrom a few benchmarks"]),
        (0.53, "Adaptive evaluation\n(dynamic)", ["Adaptive item\nselection (CAT)", "Sequential decision\n& early stopping"]),
        (0.78, "Analysis &\nfoundations", ["why redundant?\nhow many items?\nwhat must stay fixed?"]),
    ]
    for x, t, subs in fams:
        box(ax, x, 0.53, 0.2, 0.13, t, TINT[6], fs=10, bold=True)
        arrow(ax, 0.5, 0.75, x + 0.1, 0.66, color=MUTED, lw=1.0)
        for j, s in enumerate(subs):
            box(ax, x + 0.01, 0.35 - j * 0.16, 0.18, 0.13, s, "#f0efec", fs=9)
    save(fig, "fig12_benchmark_compression_taxonomy.png", "Ling et al., arXiv 2610.18248, Fig. 3 / §2–5")


# ====================================================================== 13
def fig_verifier_tax():
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    # left: verifier tax
    ax = axes[0]
    vals = [("unsafe actions\nblocked (action level)", 94, C[0]), ("tasks completed safely\nAND correctly (SSR)", 5, C[7])]
    for i, (n, v, c) in enumerate(vals):
        ax.bar(i, v, color=c, width=0.55)
        ax.text(i, v + 2, ("≈" if i == 0 else "<") + f"{v}%", ha="center", fontsize=13, weight="bold", color=INK)
    ax.set_xticks([0, 1], [v[0] for v in vals]); ax.set_ylim(0, 110); ax.set_ylabel("%")
    ax.set_title("The verifier tax (τ-Bench, one study)", loc="left", fontsize=12.5)
    style_axes(ax, xgrid=False)
    # right: translation bottleneck
    ax = axes[1]
    ax.barh([0], [34.2], color=GRID, height=0.45)
    ax.barh([0], [24.8], color=C[3], height=0.45)
    ax.text(35.5, 0, "24.8 – 34.2% semantically correct", va="center", fontsize=11, color=INK)
    ax.barh([1], [65.37], color=C[2], height=0.45)
    ax.text(66.5, 1, "−65.37% unsafe actions", va="center", fontsize=11, color=INK)
    ax.set_yticks([0, 1], ["NL → PDDL spec\ntranslation", "runtime monitor\n(household agent)"])
    ax.set_xlim(0, 120); ax.set_xlabel("%")
    ax.set_title("Specification is the bottleneck; monitoring is most mature", loc="left", fontsize=12.5)
    style_axes(ax)
    fig.suptitle("Safety evidence for LLM agents is thin — and blocking actions is not the same as safe tasks",
                 x=0.01, ha="left", fontsize=14.5, weight="bold", y=1.04)
    fig.tight_layout()
    save(fig, "fig13_safety_evidence.png", "Dantas et al., arXiv 2608.14590, abstract & §6.3 (GRADE: mostly Very Low)")


# ====================================================================== 14
def fig_saver():
    fig, ax = canvas(13, 5.6)
    ax.text(0.5, 0.97, "SAVER: safety of self-evolving agents is about state transitions", ha="center", fontsize=15, weight="bold")
    items = [("S", "Substrate", "where reusable influence lives:\ncontext, memory, RAG, tools,\nskills, workflows, weights", 0),
             ("A", "Adaptation", "the operation that\nchanges it: write, merge,\ngeneralize, fine-tune", 6),
             ("V", "Violation", "which safety attribute\nbreaks: integrity, privacy,\nauthority, scope …", 7),
             ("E", "Exposure", "where / to whom the\nfailure becomes visible", 1),
             ("R", "Response", "contain, repair, or\nrevoke the state", 2)]
    w = 0.17
    for i, (k, name, d, ci) in enumerate(items):
        x = 0.03 + i * (w + 0.025)
        box(ax, x, 0.55, w, 0.2, f"{k}\n{name}", C[ci], fs=12, bold=True, color="white")
        box(ax, x, 0.17, w, 0.32, d, TINT[ci], fs=9.4)
        if i < 4:
            arrow(ax, x + w, 0.65, x + w + 0.025, 0.65)
    ax.annotate("", xy=(0.12, 0.76), xytext=(0.90, 0.76),
                arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.2, ls="--", connectionstyle="arc3,rad=0.15"))
    ax.text(0.5, 0.06, "\"Once experience becomes reusable state, past events become future causes.\"",
            ha="center", fontsize=10, color=INK2, style="italic")
    save(fig, "fig14_saver_framework.png", "Chen et al., arXiv 2610.00093, §2.4")


# ====================================================================== 15
def fig_reasoning_sft():
    fig, ax = canvas(13, 6.2)
    ax.text(0.5, 0.95, "Reasoning SFT: what the 2026 evidence says", ha="center", fontsize=16, weight="bold")
    cols = [
        ("METHODS: data-centric", ["problem sourcing", "CoT trajectory synthesis", "trajectory verification", "filtering & curation"], 0),
        ("METHODS: algorithm-centric", ["token-level optimization", "sample-level optimization", "distribution regularization", "integration with RL"], 6),
        ("ANALYSES: key findings", ["< 1K curated examples often enough\n(s1, LIMO)", "CoT length: inverted-U", "structure > surface correctness", "early SFT ckpt → better RL init"], 2),
    ]
    w = 0.29
    for i, (t, subs, ci) in enumerate(cols):
        x = 0.03 + i * (w + 0.03)
        box(ax, x, 0.74, w, 0.11, t, C[ci], fs=11, bold=True, color="white")
        for j, s in enumerate(subs):
            box(ax, x, 0.58 - j * 0.15, w, 0.12, s, TINT[ci], fs=9.8)
    save(fig, "fig15_reasoning_sft.png", "Yu et al., arXiv 2610.37681, Fig. 1 & §4")


# ====================================================================== 16
def fig_edge():
    # Maliakkal et al. 2611.09075 Table I
    classes = ["< 2 GB\n(ESP32, RPi Zero)", "2–4 GB\n(budget phones)", "4–8 GB\n(mid-range phones)", "> 8 GB\n(Jetson, high-end)"]
    mem = [(0.5, 1.5), (1.5, 3.5), (3.5, 7), (7, 15)]
    model = ["TinyLlama 1.1B", "Phi-2 2.7B", "Mistral 7B", "Llama 13B"]
    quant = ["INT4 / INT2", "INT4", "INT4 / INT8", "INT8 / INT16"]
    prune = ["70–90%", "50–70%", "20–50%", "0–20%"]
    fig, ax = plt.subplots(figsize=(12, 4.8))
    for i, (lo, hi) in enumerate(mem):
        ax.barh(i, hi - lo, left=lo, color=C[2], height=0.5)
        ax.text(hi + 0.3, i, f"{model[i]}  ·  {quant[i]}  ·  prune {prune[i]}", va="center", fontsize=10, color=INK)
    ax.set_yticks(range(4), classes)
    ax.set_xlim(0, 30); ax.set_xlabel("model memory footprint (GB)")
    ax.set_title("Edge LLM sizing guide: device class → model, precision, sparsity", loc="left")
    ax.invert_yaxis()
    style_axes(ax)
    save(fig, "fig16_edge_device_classes.png", "Maliakkal et al., arXiv 2611.09075, Table I")


# ====================================================================== 17
def fig_se_lifecycle():
    # Ge et al. 2611.23260 – stage coverage across 355 papers (non-exclusive)
    stages = [("Testing &\nAssurance", 215), ("Architecture\n& Design", 127), ("Implementation\n& Integration", 76),
              ("Maintenance\n& Evolution", 49), ("Requirements\nEngineering", 26)]
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.6), gridspec_kw={"width_ratios": [6, 4]})
    ax = axes[0]
    ax.bar([s[0] for s in stages], [s[1] for s in stages], color=C[0], width=0.6)
    for i, (_, v) in enumerate(stages):
        ax.text(i, v + 4, str(v), ha="center", fontsize=11, weight="bold")
    ax.set_ylabel("papers (of 355)"); ax.set_ylim(0, 245)
    ax.set_title("Where agent-engineering research sits", loc="left", fontsize=12.5)
    style_axes(ax, xgrid=False)
    ax = axes[1]
    ev = [("lab / benchmark\n(E2)", 464, C[3]), ("real engineering\nwork (E3/E4)", 37, C[7])]
    for i, (n, v, c) in enumerate(ev):
        ax.bar(i, v, color=c, width=0.55)
        ax.text(i, v + 8, str(v), ha="center", fontsize=11, weight="bold")
    ax.set_xticks([0, 1], [e[0] for e in ev]); ax.set_ylim(0, 520)
    ax.set_title("How the 517 evaluated contributions were tested", loc="left", fontsize=12.5)
    style_axes(ax, xgrid=False)
    fig.suptitle("Engineering LLM agents as software: coverage is lopsided and evidence is mostly lab-grade",
                 x=0.01, ha="left", fontsize=14.5, weight="bold", y=1.04)
    fig.tight_layout()
    save(fig, "fig17_se_lifecycle_coverage.png", "Ge et al., arXiv 2611.23260, §3 & Table 12")


# ====================================================================== 18
def fig_my_take():
    fig, ax = canvas(13, 5.5)
    ax.text(0.5, 0.94, "My two cents: the practitioner's checklist distilled from all ten surveys", ha="center", fontsize=15, weight="bold")
    tips = [
        ("Report the harness", "a score without model + harness +\nbudget + timeout is not reproducible", 0),
        ("Measure task-level safety", "SSR, not % actions blocked;\nadd integrity checks + safe replanning", 7),
        ("Govern memory like a DB", "provenance, authority, forget,\nrollback — not just retrieval", 3),
        ("Treat skills as supply chain", "sign, scan, sandbox; least-privilege\ntools; audit description vs code", 1),
        ("Evaluate cheaply, then deeply", "compressed suites for CI; agentic\njudges where evidence must be fetched", 6),
        ("Small, sharp SFT data", "curate < 1K hard, diverse traces;\nearly checkpoint before RL", 2),
    ]
    for i, (t, d, ci) in enumerate(tips):
        r, c = divmod(i, 3)
        x = 0.03 + c * 0.32; y = 0.50 - r * 0.38
        box(ax, x, y, 0.30, 0.32, "", TINT[ci])
        ax.text(x + 0.15, y + 0.23, t, ha="center", fontsize=12, weight="bold", color=INK)
        ax.text(x + 0.15, y + 0.10, d, ha="center", fontsize=9.8, color=INK2, linespacing=1.35)
    save(fig, "fig18_practitioner_checklist.png", "author's synthesis")


if __name__ == "__main__":
    for f in [fig_stack_map, fig_paradigms, fig_harness, fig_terminal_bench, fig_webarena, fig_swebench,
              fig_memory_evolution, fig_memory_skew, fig_skills, fig_judges, fig_judge_vs_llm, fig_compression,
              fig_verifier_tax, fig_saver, fig_reasoning_sft, fig_edge, fig_se_lifecycle, fig_my_take]:
        f()
