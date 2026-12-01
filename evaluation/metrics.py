import os
"""Faithful Python ports of the three AI features in Game.cpp, used to compute
honest offline metrics and plots for the technical documentation."""
import json, math, random
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results") + os.sep
os.makedirs(OUT, exist_ok=True)

# ---------------- Fuzzy (same membership functions + 9 rules) ----------------
def tri(x, a, b, c):
    if x <= a or x >= c: return 0.0
    return (x - a) / (b - a) if x < b else (c - x) / (c - b)
def left(x, a, b):
    if x <= a: return 1.0
    if x >= b: return 0.0
    return (b - x) / (b - a)
def right(x, a, b):
    if x <= a: return 0.0
    if x >= b: return 1.0
    return (x - a) / (b - a)
RULES = [[-20, -10, -5], [-5, 0, 5], [0, 10, 20]]
def fuzzy_delta(acc, spb):
    A = [left(acc, 40, 60), tri(acc, 40, 65, 90), right(acc, 70, 90)]
    S = [right(spb, 10, 15), tri(spb, 5, 10, 15), left(spb, 5, 10)]
    num = den = 0.0
    for a in range(3):
        for s in range(3):
            w = min(A[a], S[s]); num += w * RULES[a][s]; den += w
    return num / den if den > 0 else 0.0

acc = np.linspace(0, 100, 101); spb = np.linspace(0, 30, 121)
Z = np.array([[fuzzy_delta(a, s) for a in acc] for s in spb])
# coverage: points where no rule fires
dead = sum(1 for s in spb for a in acc
           if max(min(x, y) for x in [left(a,40,60), tri(a,40,65,90), right(a,70,90)]
                  for y in [right(s,10,15), tri(s,5,10,15), left(s,5,10)]) == 0)
# monotonicity in accuracy (should never decrease as accuracy rises)
mono_viol = int(np.sum(np.diff(Z, axis=1) < -1e-9))

fig, ax = plt.subplots(figsize=(8, 5.2), dpi=200)
cf = ax.contourf(acc, spb, Z, levels=np.linspace(-20, 20, 21), cmap="RdYlGn")
cb = fig.colorbar(cf, ax=ax); cb.set_label("Difficulty change per round (points)")
ax.set_xlabel("Round accuracy (%)"); ax.set_ylabel("Seconds per ball")
ax.set_title("Adaptive Difficulty: fuzzy control surface (9 rules)")
ax.invert_yaxis()
fig.tight_layout(); fig.savefig(OUT + "fuzzy_surface.png"); plt.close(fig)

# membership function plot
fig, axs = plt.subplots(1, 2, figsize=(9, 3.2), dpi=200)
xa = np.linspace(0, 100, 401)
axs[0].plot(xa, [left(x,40,60) for x in xa], label="Low")
axs[0].plot(xa, [tri(x,40,65,90) for x in xa], label="Medium")
axs[0].plot(xa, [right(x,70,90) for x in xa], label="High")
axs[0].set_title("Accuracy (%)"); axs[0].legend(); axs[0].set_ylim(0, 1.05)
xs = np.linspace(0, 30, 301)
axs[1].plot(xs, [left(x,5,10) for x in xs], label="Fast")
axs[1].plot(xs, [tri(x,5,10,15) for x in xs], label="Normal")
axs[1].plot(xs, [right(x,10,15) for x in xs], label="Slow")
axs[1].set_title("Speed (seconds per ball)"); axs[1].legend(); axs[1].set_ylim(0, 1.05)
for a in axs: a.set_ylabel("Membership"); a.grid(alpha=.3)
fig.tight_layout(); fig.savefig(OUT + "fuzzy_membership.png"); plt.close(fig)

# ---------------- kNN (same TRAIN set, k=3, normalized Euclidean) ----------------
TRAIN = [(30,20,15,0),(40,16,25,0),(45,18,30,0),(50,14,35,0),
         (60,11,45,1),(65,10,50,1),(70,9,55,1),(75,8,60,1),
         (80,7,70,2),(85,6,75,2),(90,5,80,2),(95,4,90,2)]
def knn(acc, spb, diff, train, k=3):
    s = min(spb, 30)
    d = sorted((math.sqrt(((acc-t[0])/100)**2 + ((s-t[1])/30)**2 + ((diff-t[2])/100)**2), i)
               for i, t in enumerate(train))[:k]
    votes = [0,0,0]
    for _, i in d: votes[train[i][3]] += 1
    winner = train[d[0][1]][3]
    for t in range(3):
        if votes[t] > votes[winner]: winner = t
    return winner
loo_pred = [knn(t[0], t[1], t[2], TRAIN[:i] + TRAIN[i+1:]) for i, t in enumerate(TRAIN)]
loo_true = [t[3] for t in TRAIN]
cm = np.zeros((3,3), int)
for y, p in zip(loo_true, loo_pred): cm[y][p] += 1
loo_acc = float(np.mean(np.array(loo_pred) == np.array(loo_true)))

# noisy synthetic test set around the class prototypes (labels = generating class)
random.seed(42)
cent = {0:(42,17,26), 1:(67,9.5,52), 2:(87,5.5,79)}
test = []
for c,(a,s,d) in cent.items():
    for _ in range(100):
        test.append((min(100,max(0,random.gauss(a,8))), max(1,random.gauss(s,2.5)),
                     min(100,max(0,random.gauss(d,8))), c))
tp = [knn(a,s,d,TRAIN) for a,s,d,_ in test]; tt = [c for *_, c in test]
cm2 = np.zeros((3,3), int)
for y,p in zip(tt,tp): cm2[y][p] += 1
syn_acc = float(np.mean(np.array(tp)==np.array(tt)))
prec = [cm2[i][i]/max(1,cm2[:,i].sum()) for i in range(3)]
rec  = [cm2[i][i]/max(1,cm2[i].sum()) for i in range(3)]
f1 = [2*p*r/(p+r) if p+r else 0 for p,r in zip(prec,rec)]

names = ["Beginner","Regular","Pro"]
fig, ax = plt.subplots(figsize=(4.6, 3.9), dpi=200)
ax.imshow(cm2, cmap="Greens")
for i in range(3):
    for j in range(3):
        ax.text(j, i, cm2[i][j], ha="center", va="center",
                color="white" if cm2[i][j] > 50 else "black", fontsize=13)
ax.set_xticks(range(3), names); ax.set_yticks(range(3), names)
ax.set_xlabel("Predicted tier"); ax.set_ylabel("True tier")
ax.set_title("kNN Skill Rating (k=3)\n300 synthetic test games")
fig.tight_layout(); fig.savefig(OUT + "knn_confusion.png"); plt.close(fig)

# ---------------- Smart Target Picker simulation ----------------
def pick(filled, miss, turns, last):
    best, bs = -1, -1000
    for i in range(6):
        if filled[i]: continue
        s = miss[i]*3 + turns[i] + random.randint(0, 2)
        if i == last: s -= 10
        if s > bs: bs, best = s, i
    for i in range(6): turns[i] += 1
    if best >= 0: turns[best] = 0
    return best
random.seed(7)
repeats = picks = 0; counts = [0]*6; miss_follow = miss_total = 0
for game in range(2000):
    filled=[False]*6; miss=[0]*6; turns=[0]*6; last=-1
    for step in range(12):
        t = pick(filled, miss, turns, last)
        if t < 0: break
        picks += 1; counts[t] += 1
        if t == last: repeats += 1
        last = t
        if random.random() < 0.6: filled[t] = True      # 60% hit
        else:
            miss[t] += 1
        if all(filled): break
uniform = max(counts)/min(counts)

res = dict(
  fuzzy_min=float(Z.min()), fuzzy_max=float(Z.max()), fuzzy_dead_points=dead,
  fuzzy_grid_points=int(Z.size), fuzzy_monotonic_violations=mono_viol,
  ex_bad=fuzzy_delta(35,18), ex_avg=fuzzy_delta(65,10), ex_good=fuzzy_delta(92,4),
  round3_easy_s=(100000-0*400)/1000, round3_hard_s=(100000-100*400)/1000,
  target_easy_s=(20000-0*120)/1000, target_hard_s=(20000-100*120)/1000,
  knn_loo_acc=loo_acc, knn_loo_cm=cm.tolist(),
  knn_syn_acc=syn_acc, knn_syn_cm=cm2.tolist(), knn_prec=prec, knn_rec=rec, knn_f1=f1,
  knn_macro_f1=float(np.mean(f1)),
  target_picks=picks, target_immediate_repeats=repeats, target_counts=counts,
  target_max_min_ratio=uniform)
print(json.dumps(res, indent=1))
json.dump(res, open(OUT+"metrics.json","w"), indent=1)
