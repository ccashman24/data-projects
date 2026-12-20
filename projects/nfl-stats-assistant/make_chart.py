"""Draw figures/score_and_cost.png from the saved runs. Run: uv run python make_chart.py"""

import json
from pathlib import Path

import matplotlib.pyplot as plt

HERE = Path(__file__).parent
RUNS = {"Opus 5.5": "2026-12-19_223650_claude-opus-5-5.json",  # the first run on the new questions
        "Haiku 5.5": "2026-12-19_223548_claude-haiku-5-5.json"}

runs = {name: json.loads((HERE / "results" / f).read_text())["questions"] for name, f in RUNS.items()}
score = {name: sum(q["passed"] for q in qs) for name, qs in runs.items()}
cents = {name: 100 * sum(q["cost"] for q in qs) for name, qs in runs.items()}
print(score, cents, f"Haiku cost {cents['Haiku 5.5'] / cents['Opus 5.5']:.1%} of Opus")

fig, axes = plt.subplots(1, 2, figsize=(9, 3.1), sharey=True)
panels = [(axes[0], score, 10, "Correct answers, out of 10", lambda v: f"{v}"),
          (axes[1], cents, 40, "Cost of all 10 questions", lambda v: f"{v:.0f}¢")]
for ax, values, top, title, label in panels:
    bars = ax.barh(list(values), list(values.values()), height=0.5, color="#257de0")
    ax.bar_label(bars, [label(v) for v in values.values()], padding=6, fontsize=13, fontweight="bold", color="#191919")
    ax.set_xlim(0, top * 1.12)
    ax.set_xticks([])
    ax.set_title(title, loc="left", fontsize=10.5, color="#666666")
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.spines["left"].set_color("#bbbbbb")
    ax.tick_params(length=0, labelsize=11.5)
axes[0].invert_yaxis()
fig.suptitle("The cheaper model scored nearly as well for a fraction of the cost", x=0.012, ha="left", fontweight="bold")
fig.text(0.012, 0.02, "New NFL questions the assistant was never tuned on, one run per model, so a one-question gap could be chance. Data: nflverse.",
         fontsize=8, color="#666666")
fig.tight_layout(rect=(0, 0.06, 1, 0.98), w_pad=3)
(HERE / "figures").mkdir(exist_ok=True)
fig.savefig(HERE / "figures" / "score_and_cost.png", dpi=200)
