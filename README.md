# makefun-maze-fastest

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/dongcidaci111/makefun-maze-fastest/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/dongcidaci111/makefun-maze-fastest/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

<img src="https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg" alt="make.fun bounty">
<img src="https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/dongcidaci111/makefun-maze-fastest/rank.svg" alt="rank">
<img src="https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/dongcidaci111/makefun-maze-fastest/reward.svg" alt="reward">

A fast maze shortest-path solver (`main.py`, Python 3.13 standard library only) for batches of grid mazes separated by empty lines: write the number of moves in a shortest S-to-E path per maze, or -1. Three engines are chosen per maze by size and wall density. A capped monotone probe first searches only moves that shrink the Manhattan distance to E, so any path it finds is optimal by construction; open grids, pillar lattices and sparse random walls usually yield one after touching little more than the path. Failing that, a whole-grid bitset BFS keeps the grid in one Python integer (one bit per cell, each row's newline acting as the wall that stops left/right wrap), so a BFS level is a few C-coded big-int shifts; a frontier that stays narrow aborts to the third engine, a bidirectional cell BFS over a wall-padded bytearray, which wins on perfect mazes, serpentines and dense walls where the path is long and open cells are few. Entry for the make.fun bounty "Fastest Python 3.13 Maze Shortest-Path Solver" (https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447). Verified locally against all three public examples (brief, edges, practice) byte for byte, and against 388 generated mazes of varied shape and wall density compared with a plain breadth-first search. Reads `/input/<id>.in` and writes `/output/<id>.out`; with no input file it reads stdin and writes stdout.

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
