"""Draw the capstone figures from numbers recorded in .eval-artifacts (needs matplotlib).

    python3 docs/capstone/make_diagrams.py
"""
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch

HERE = pathlib.Path(__file__).resolve().parent
AGENT, CODE, HUMAN, TOOL = "#2a78d6", "#0a6b3a", "#c2540a", "#5f6773"


def box(ax, x, y, w, h, title, sub, colour, size=13):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=colour, ec="none"))
    ax.text(x + w / 2, y + h * 0.64, title, ha="center", va="center", color="white", fontsize=size, weight="bold")
    ax.text(x + w / 2, y + h * 0.27, sub, ha="center", va="center", color="white", fontsize=size - 2)


def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops={"arrowstyle": "-|>", "color": "#22272e", "lw": 1.6})


def architecture():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=150)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.2, 1.75), 15.6, 6.0, boxstyle="round,pad=0.02,rounding_size=0.2", fc="#f2f4f7",
                                ec="#5f6773", lw=1.4, ls="--"))
    ax.text(1.9, 7.38, "Docker sandbox: non-root, read-only system, no capabilities, only the model API reachable",
            fontsize=13, color="#22272e")
    box(ax, 0.3, 8.0, 3.6, 0.9, "Owner", "reports one defect", HUMAN)
    box(ax, 0.5, 5.9, 3.0, 1.1, "orchestrator", "delegates only", AGENT)
    row = [("triager", "reads, plans", AGENT), ("owner", "approves plan", HUMAN), ("implementer", "writes the fix", AGENT),
           ("verifier", "runs tests", AGENT), ("reviewer", "independent review", AGENT), ("note writer", "buyer draft", AGENT)]
    for i, (name, sub, colour) in enumerate(row):
        x = 0.4 + i * 2.57
        box(ax, x, 4.2, 2.25, 1.1, name, sub, colour, 13)
        if i:
            arrow(ax, x - 0.31, 4.75, x - 0.01, 4.75)
    arrow(ax, 1.6, 8.0, 1.6, 7.02)
    arrow(ax, 1.6, 5.9, 1.6, 5.32)
    box(ax, 4.3, 5.9, 5.4, 1.1, "schema check on every handoff", "deterministic hook: reject and retry", CODE)
    box(ax, 10.2, 5.9, 5.3, 1.1, "10 deterministic checks + rubric", "routing, tests, review, leaks, budget", CODE)
    for x, name, sub in ((0.5, "coursetools (MCP)", "template files, test runner"),
                         (4.4, "storage (MCP)", "classified, audited writes"),
                         (8.3, "retrieval (MCP)", "capped by role, cites chunks"),
                         (12.2, "memory", "project, rules, lessons")):
        box(ax, x, 2.2, 3.3, 1.1, name, sub, TOOL, 13)
    for x in (2.1, 6.0, 9.9):
        arrow(ax, x, 4.15, x, 3.35)
    box(ax, 4.3, 0.2, 5.6, 1.1, "owner reads the diff, commits", "nothing is sent or merged by an agent", HUMAN)
    box(ax, 10.3, 0.2, 5.2, 1.1, "CI on the pull request", "5 required checks before merge", CODE)
    arrow(ax, 7.1, 1.73, 7.1, 1.33)
    arrow(ax, 9.95, 0.75, 10.25, 0.75)
    ax.legend(handles=[Patch(color=c, label=t) for c, t in ((AGENT, "agent"), (CODE, "deterministic code"),
              (HUMAN, "human"), (TOOL, "tools and memory"))], loc="upper right", ncol=4, fontsize=12, frameon=False)
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(HERE / "architecture.png")
    plt.close(fig)


def impact():
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.8, 6), dpi=150, gridspec_kw={"width_ratios": [1.35, 1]})
    tasks = ["H1\nUTF-16", "H2\nno file", "H3\nquoted path", "H4\n--top abc"]
    first, final = [14, 15, 13, 14], [0, 15, 13, 14]
    x = range(4)
    a.bar([i - 0.19 for i in x], first, 0.36, color="#b9b8ae", label="3 roles, 2026-12-08")
    a.bar([i + 0.19 for i in x], final, 0.36, color=AGENT, label="5 roles, 2026-12-31")
    for i in x:
        a.text(i - 0.19, first[i] + 0.2, str(first[i]), ha="center", fontsize=14)
        a.text(i + 0.19, final[i] + 0.2, str(final[i]) if final[i] else "failed\nbudget", ha="center", fontsize=13)
    a.axhline(12, color="#22272e", ls="--", lw=1)
    a.text(-0.45, 11.2, "pass mark 12", ha="left", fontsize=12, bbox={"fc": "white", "ec": "none"})
    a.set_xticks(list(x), tasks, fontsize=13)
    a.set_ylim(0, 18.5)
    a.set_title("Holdout rubric score (of 16): not better, and H1 now fails", fontsize=15, loc="left")
    a.legend(frameon=False, fontsize=12, loc="upper right")
    labels = ["By hand\n(assumed)", "Workflow + review\n(run measured,\nreview assumed)"]
    b.bar(labels, [30, 6.6], 0.6, color=["#b9b8ae", AGENT])
    for i, v in enumerate([30, 6.6]):
        b.text(i, v + 0.5, f"{v:g} min", ha="center", fontsize=15)
    b.set_ylim(0, 35)
    b.tick_params(axis="x", labelsize=13)
    b.set_title("Owner minutes per defect (projected)", fontsize=15, loc="left")
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(axis="y", labelsize=12)
    fig.tight_layout(w_pad=4)
    fig.savefig(HERE / "impact.png")
    plt.close(fig)


def one_pager():
    fig, ax = plt.subplots(figsize=(7.2, 1.7), dpi=200)
    labels, minutes = ["By hand (assumed)", "With helpers (projected)"], [30, 6.6]
    ax.barh(labels, minutes, 0.6, color=["#b9b8ae", AGENT])
    for i, v in enumerate(minutes):
        ax.text(v + 0.5, i, f"{v:g} min", va="center", fontsize=10)
    ax.invert_yaxis()
    ax.set_xlim(0, 35)
    ax.set_xticks([])
    ax.tick_params(axis="y", labelsize=10, length=0)
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.set_title("Your time per fault (not yet timed)", fontsize=11, loc="left")
    fig.tight_layout()
    fig.savefig(HERE / "one-pager.png")
    plt.close(fig)


if __name__ == "__main__":
    architecture()
    impact()
    one_pager()
