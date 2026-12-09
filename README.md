# maze-blitz-01

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/babes18/maze-blitz-01/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/babes18/maze-blitz-01/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Whole-grid bitset BFS: an exact shortest-path solver for 64 grid mazes in pure Python 3.13 stdlib. Each maze's open cells become one Python int, so one BFS level is a handful of C-level big-int ops instead of a Python loop over cells.

## How it works

- **One int per maze.** Open cells are bits in a single Python int, rows padded with one wall bit each so a horizontal shift can never wrap to the next row. Left is `<<1`, right is `>>1`, up is `<<W`, down is `>>W` (W = columns + 1).
- **One BFS level = ~9 big-int ops.** Frontier expansion is four shifts, three ORs, one AND against the unvisited set, one XOR to mark visited. No dicts, no sets, no coordinate pairs — the reference's per-cell Python work is replaced by C-level word ops, roughly 5–10x faster on the practice test.
- **Manhattan gate.** The Manhattan distance from S to E is a lower bound on the answer, so the exit test is skipped until that level — one less big-int AND per level on the long searches.
- **Fully-open fast path.** When every cell is open (`bit_count() == R*C`), the answer is the Manhattan distance outright — no search at all.
- **Deterministic.** No time reads, no randomness, no environment reads beyond `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`. Two runs produce byte-identical output.

What was tried and dropped, on measurements: a row-wise bitset BFS (10x slower — Python loop overhead per row per level), a corridor-walk hybrid that collapses degree-2 runs into weighted junction edges (slower than the bitset on every serpentine maze — Python per-cell walk steps cost more than C big-int levels), and an exit-pocket probe for unreachable mazes (costs more on the eleven other tests than it saves on the one pocketed test). The plain whole-grid bitset won everywhere it was measured.

## Run it

```sh
python3 main.py < sample.txt
```

The grader runs it in file mode: it reads the batch from `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`) and writes one answer line per maze to `/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`). The sample check above pipes the two-maze sample through standard input and output instead.

## Verification

- Dev examples (ex1-brief, ex2-edges, p1-practice): **3/3 PASS**, 3 reps each, via a local harness that mirrors the kit (fresh subprocess per case, child CPU via getrusage, null-entry baseline). Net of the null control: ~2.4 ms pooled-median, ~13 ms per-full-run (gross ~94 ms − null ~81 ms) on this machine.
- Hidden-shape simulation (12 generated files mirroring the published hidden-test shapes f01–f12, 420 mazes, 1.65M cells, answers checked against an independent deque BFS + union-find + Manhattan-parity checker): **12/12 PASS**. Total net of null: ~200 ms on this machine (worst single test f10 serpentine ~105 ms; the reference takes 0.09–0.21 s wall per hidden test on the grader).
- Differential fuzz: **6,000 random mazes** across every shape (tiny/edge sizes, 2×120 and 120×2, random walls at all densities, serpentine, rooms, caves, open, near-all-walls, S/E adjacent and diagonal-only) — **0 mismatches** against an independent deque BFS.

---

<sub>Entered on [make.fun](https://make.fun/?ref=d0f3095m&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
