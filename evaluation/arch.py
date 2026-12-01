import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "architecture.png")
fig, ax = plt.subplots(figsize=(13, 7.2), dpi=200)
ax.set_xlim(0, 130); ax.set_ylim(0, 72); ax.axis("off")

COLS = [("1. INPUT", "#DCEBE3"), ("2. PROCESSING", "#F6EBCB"),
        ("3. INFERENCE (AI)", "#F4D9D9"), ("4. ACTION", "#DCE4F2")]
xs = [2, 34, 66, 98]; W = 30
for (title, c), x in zip(COLS, xs):
    ax.add_patch(FancyBboxPatch((x, 2), W, 64, boxstyle="round,pad=0.4", fc=c, ec="#555", lw=1))
    ax.text(x + W/2, 68.5, title, ha="center", va="center", fontsize=13, weight="bold")

def box(x, y, h, text):
    ax.add_patch(FancyBboxPatch((x + 1.5, y), W - 3, h, boxstyle="round,pad=0.3",
                                fc="white", ec="#333", lw=1))
    ax.text(x + W/2, y + h/2, text, ha="center", va="center", fontsize=9.2, wrap=True)

# inputs
box(xs[0], 50, 12, "6 pocket buttons\n(GPIO interrupts,\nball drops)")
box(xs[0], 34, 12, "Web page taps\n(name, START, manual\npocket confirm, scratch)")
box(xs[0], 18, 12, "ESP32 clock (millis)\nround & target timers")
box(xs[0], 4, 11, "Saved leaderboard\n(Preferences / flash)")
# processing
box(xs[1], 50, 12, "Debounce + arming\n(pin must read LOW,\nreleased >= 400 ms)")
box(xs[1], 34, 12, "Hit / wrong / timeout\nevent counting\nper round")
box(xs[1], 18, 12, "Feature extraction:\naccuracy %, seconds\nper ball, difficulty")
box(xs[1], 4, 11, "Normalization\n(each kNN feature\nscaled to 0-1)")
# inference
box(xs[2], 48, 14, "AI 1: Smart Target Picker\nheuristic score =\n3 x misses + turns waited\n+ random(0-2), -10 if repeat")
box(xs[2], 27, 16, "AI 2: Adaptive Difficulty\nfuzzy logic, 3x3 = 9 rules\n(accuracy x speed)\n-> difficulty change\n-20 ... +20")
box(xs[2], 6, 16, "AI 3: Skill Rating\nk-Nearest Neighbors\n(k = 3, 12 labeled\nreference games)\n-> Beginner / Regular / Pro")
# actions
box(xs[3], 50, 12, "Green/red pocket LEDs\n+ buzzer feedback")
box(xs[3], 34, 12, "Next target pocket,\ntarget timer (20 s -> 8 s),\nRound 3 time (1:40 -> 1:00)")
box(xs[3], 18, 12, "Live web dashboard\n(score, timer,\ndifficulty gauge)")
box(xs[3], 4, 11, "Tier badge +\nTop 10 leaderboard")

def arrow(x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=1.3, color="#333"))
for y in [56, 40, 24, 9.5]:
    arrow(xs[0] + W - 1.2, y, xs[1] + 1.2, y)
arrow(xs[1] + W - 1.2, 40, xs[2] + 1.2, 55)
arrow(xs[1] + W - 1.2, 24, xs[2] + 1.2, 35)
arrow(xs[1] + W - 1.2, 9.5, xs[2] + 1.2, 14)
arrow(xs[2] + W - 1.2, 55, xs[3] + 1.2, 56)
arrow(xs[2] + W - 1.2, 55, xs[3] + 1.2, 40)
arrow(xs[2] + W - 1.2, 35, xs[3] + 1.2, 40)
arrow(xs[2] + W - 1.2, 35, xs[3] + 1.2, 24)
arrow(xs[2] + W - 1.2, 14, xs[3] + 1.2, 9.5)
ax.text(65, 0.2, "All four stages run on one ESP32; the web page polls /api/state every 300 ms.",
        ha="center", fontsize=9, style="italic", color="#444")
fig.tight_layout(); fig.savefig(OUT)
