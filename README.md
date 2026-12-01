# Carnival Cue: Smart Target Pocket Billiards

A carnival billiards booth that adapts to each player. One pocket lights up green as the target; sink a ball there before time runs out. Three AI features run on a single ESP32: a heuristic target picker, a fuzzy-logic difficulty engine, and a k-Nearest Neighbors skill rating. Players register and follow their score on a web page served by the ESP32 itself, with no internet, cloud, or camera.

Intelligent Systems project — BSCS 4-1, Cavite State University – Bacoor City Campus.

![System architecture](docs/architecture.png)

## How the game works

- 6 pockets, each with a ball-detection button, a green LED and a red LED.
- The **green** pocket is the target: **+10** for the right pocket, **−5** for a wrong one.
- If the white cue ball goes in, that round is over and its points are lost.
- Finishing a round early gives a time bonus of +1 point per second left.

| Round | Balls needed | Time limit |
|---|---|---|
| 1 | 3 | 1:30 (warm-up) |
| 2 | 6 | 1:40 |
| 3 | 6 | 1:40 → 1:00, depending on the player's difficulty |

At the end, the player gets a skill rating (Beginner / Regular / Pro) and can make the Top 10 leaderboard, which is saved in flash memory.

## The three AI features

### 1. Smart Target Picker (heuristic search)
Every empty pocket gets a score, and the highest score becomes the next target:

```
score = 3 × misses + turns waited + random(0–2) − 10 (if it was the last target)
```

Pockets the player keeps missing come back more often, no pocket is ignored for long, and the pattern can't be memorized.

### 2. Adaptive Difficulty (fuzzy logic)
After each round, the player's **accuracy** and **seconds per ball** go through 9 fuzzy rules:

| | Slow | Normal | Fast |
|---|---|---|---|
| **Low accuracy** | −20 | −10 | −5 |
| **Medium accuracy** | −5 | 0 | +5 |
| **High accuracy** | 0 | +10 | +20 |

Rules are combined with AND = min and a weighted average (Sugeno-style). Difficulty starts at 50 and stays within 0–100. It sets:
- time per target: `20 s − 0.12 s × difficulty` (20 s → 8 s)
- Round 3 time: `100 s − 0.4 s × difficulty` (1:40 → 1:00)

### 3. Player Skill Rating (k-Nearest Neighbors)
Whole-game accuracy, seconds per ball and final difficulty are scaled to 0–1 and compared with 12 labeled reference games (4 per tier). The 3 nearest games vote on the tier (k = 3).

> The 12 reference games were designed by the team, not recorded from real players. Replacing them with recorded games is planned future work.

## Repository contents

```
CarnivalCueWeb/
  CarnivalCueWeb.ino   Near-empty sketch file (see note below)
  Game.cpp             All firmware: game logic, the 3 AI features, web server, embedded web page
evaluation/
  metrics.py           Python ports of the 3 AI features + offline evaluation
  arch.py              Draws the architecture diagram
  results/             Charts and metrics.json produced by metrics.py
docs/
  architecture.png
```

**Why is the `.ino` almost empty?** The Arduino IDE scans `.ino` files to auto-generate function prototypes, and that scanner misreads the JavaScript inside the embedded web page as C++. Keeping all code in `Game.cpp` avoids this. Arduino still compiles and links `Game.cpp` as part of the sketch.

## Hardware and wiring

| Part | ESP32 pins |
|---|---|
| Green LEDs (pockets 1–6) | 4, 5, 13, 14, 2, 12 |
| Red LEDs (pockets 1–6) | 18, 19, 23, 25, 26, 27 |
| Pocket buttons (pockets 1–6) | 32, 15, 34, 35, 36, 39 |
| Buzzer | 33 |

Buttons connect to GND when pressed. Pins 32 and 15 use the internal pull-up; **pins 34, 35, 36 and 39 have no internal pull-up and need a 10 kΩ external pull-up resistor to 3.3 V**.

## Build and upload

1. Install the **esp32** core by Espressif in Arduino IDE (Boards Manager). Tested with 2.0.17.
2. Open `CarnivalCueWeb/CarnivalCueWeb.ino`. `Game.cpp` opens in a second tab.
3. **Tools → Board → ESP32 Dev Module**, choose the COM port, then **Upload**.
4. Connect your phone or laptop to Wi-Fi **CarnivalCue** (password `carnival123`) and open **http://192.168.4.1**.

To join an existing hotspot instead, set `USE_OWN_WIFI = false` and fill in `HOTSPOT_SSID` / `HOTSPOT_PASS` in `Game.cpp`. The IP address is printed in the Serial Monitor (115200 baud).

Change `ADMIN_PIN` (used to delete leaderboard entries) before showing it in public.

## Offline evaluation

```bash
pip install numpy matplotlib
python evaluation/metrics.py
```

| Feature | Metric | Result |
|---|---|---|
| Smart Target Picker | Immediate repeats when another pocket is open (2,000 simulated games) | 0.02% |
| Adaptive Difficulty | Inputs where no rule fires / output range | 0 of 12,221 grid points; −20 to +20 |
| Skill Rating (kNN) | Leave-one-out on reference games / 300 synthetic test games | 100% / 98.0% (macro F1 0.98) |

All test games are synthetic. Results on real players still need to be measured.

## Team

| Name | Role |
|---|---|
| [Full Name] | [Role] |
| [Full Name] | IoT Hardware & Sensor Lead |
| [Full Name] | [Role] |
| [Full Name] | [Role] |

Instructor: Ms. Mikaela Arciaga
