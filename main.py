#!/usr/bin/env python3
"""Fastest maze shortest-path solver (Python 3.13, standard library only).

Each test file holds several mazes separated by one empty line; the answer
for a maze is the number of moves in a shortest S-to-E path, or -1.

Three engines, chosen per maze by size and wall density:

* Monotone probe: a depth-first search using only moves that shrink the
  Manhattan distance to E. Any path it finds has exactly the Manhattan
  length, so it is optimal. Open grids, pillar lattices and sparse random
  walls usually have such a path and it is found after touching little
  more than the path itself. The probe is capped; on failure it costs a
  few milliseconds at most and the next engine takes over.
* Bitset BFS: the whole grid is one Python integer (one bit per cell, the
  newline of each row acting as the wall that stops left/right wrap), so a
  BFS level is a handful of C-coded big-int shifts and masks. This wins
  when the distance is short compared with the grid area. If the frontier
  stays narrow (a winding corridor), it aborts to the cell engine instead
  of paying a whole-grid operation per step of a very long path.
* Bidirectional cell BFS: two frontiers, one from S and one from E,
  expanded alternately level by level over a padded bytearray whose cells
  are marked as they are claimed. This wins on perfect mazes, serpentines
  and dense walls, where the path is long and the open cells are few.

Reads the single file in /input (or $MAKEFUN_INPUT_DIR) and writes
/output/<id>.out (or $MAKEFUN_OUTPUT_DIR); with no input file it reads
stdin and writes stdout.
"""
import os
import sys

# '#' -> '0', '.' -> '1', newline -> '0', 'S' -> '1', 'E' -> '1': the maze
# as a binary string that int(..., 2) turns into the open-cell bitmask.
_BITS = bytes.maketrans(b"#.\nSE", b"01011")


def monotone(m, w, s, e, cap):
    """Manhattan-length path search; returns the distance or None."""
    g = bytearray(m)
    g[s] = 35
    sr, sc = divmod(s, w)
    er, ec = divmod(e, w)
    dr = 1 if er > sr else -1
    dc = 1 if ec > sc else -1
    manh = abs(er - sr) + abs(ec - sc)
    horiz_first = abs(ec - sc) >= abs(er - sr)
    stack = [(s, sr, sc)]
    pops = 0
    while stack:
        x, r, c = stack.pop()
        pops += 1
        if pops > cap:
            return None
        if horiz_first:
            if r != er:
                y = x + dr * w
                if g[y] != 35:
                    if y == e:
                        return manh
                    g[y] = 35
                    stack.append((y, r + dr, c))
            if c != ec:
                y = x + dc
                if g[y] != 35:
                    if y == e:
                        return manh
                    g[y] = 35
                    stack.append((y, r, c + dc))
        else:
            if c != ec:
                y = x + dc
                if g[y] != 35:
                    if y == e:
                        return manh
                    g[y] = 35
                    stack.append((y, r, c + dc))
            if r != er:
                y = x + dr * w
                if g[y] != 35:
                    if y == e:
                        return manh
                    g[y] = 35
                    stack.append((y, r + dr, c))
    return None


def bitset_bfs(m, w, s, e, manh):
    """Whole-grid bitset BFS; None means 'abort, use the cell engine'."""
    n = len(m)
    avail = int(m.translate(_BITS), 2)
    frontier = 1 << (n - 1 - s)
    target = 1 << (n - 1 - e)
    avail ^= frontier
    d = 0
    while frontier:
        d += 1
        frontier = (
            (frontier << 1) | (frontier >> 1)
            | (frontier << w) | (frontier >> w)
        ) & avail
        if frontier & target:
            return d
        avail ^= frontier
        if d & 31 == 0 and d < manh and frontier.bit_count() < 48:
            # A narrow frontier far from E is a winding corridor: the
            # cell engine pays per open cell, not per step of the path.
            return None
    return -1


def cell_bfs(m, w, s, e):
    """Bidirectional BFS over a wall-padded bytearray.

    Marks: 1 = claimed from S, 2 = claimed from E, 46 = open ('.'),
    35 = wall or padding. The two sides expand alternately, one whole
    level at a time; with that discipline, stepping onto a cell the
    other side claimed gives da + db as the exact shortest distance.
    """
    g = bytearray(b"#" * w)
    g += m.replace(b"\n", b"#")
    g += b"#" * (w + 1)
    s += w
    e += w
    g[s] = 1
    g[e] = 2
    fa = [s]
    fb = [e]
    da = db = 0
    while fa and fb:
        da += 1
        nf = []
        ap = nf.append
        for x in fa:
            y = x - 1
            v = g[y]
            if v == 46:
                g[y] = 1
                ap(y)
            elif v == 2:
                return da + db
            y = x + 1
            v = g[y]
            if v == 46:
                g[y] = 1
                ap(y)
            elif v == 2:
                return da + db
            y = x - w
            v = g[y]
            if v == 46:
                g[y] = 1
                ap(y)
            elif v == 2:
                return da + db
            y = x + w
            v = g[y]
            if v == 46:
                g[y] = 1
                ap(y)
            elif v == 2:
                return da + db
        fa = nf
        if not fa:
            break
        db += 1
        nf = []
        ap = nf.append
        for x in fb:
            y = x - 1
            v = g[y]
            if v == 46:
                g[y] = 2
                ap(y)
            elif v == 1:
                return da + db
            y = x + 1
            v = g[y]
            if v == 46:
                g[y] = 2
                ap(y)
            elif v == 1:
                return da + db
            y = x - w
            v = g[y]
            if v == 46:
                g[y] = 2
                ap(y)
            elif v == 1:
                return da + db
            y = x + w
            v = g[y]
            if v == 46:
                g[y] = 2
                ap(y)
            elif v == 1:
                return da + db
        fb = nf
    return -1


def solve(m):
    c = m.find(b"\n")
    if c < 0:
        c = len(m)
    w = c + 1
    s = m.find(b"S")
    e = m.find(b"E")
    walls = m.count(b"#")
    if walls == 0:
        sr, sc = divmod(s, w)
        er, ec = divmod(e, w)
        return abs(er - sr) + abs(ec - sc)
    if len(m) > 4000 and walls * 25 < len(m) * 8:  # wall density < 0.32
        sr, sc = divmod(s, w)
        er, ec = divmod(e, w)
        manh = abs(er - sr) + abs(ec - sc)
        # Denser grids get a shorter probe: a monotone path is less
        # likely there, and the bitset engine is comparatively cheap.
        cap = 8000 if walls * 50 < len(m) * 11 else 2500  # density < 0.22
        ans = monotone(m, w, s, e, cap)
        if ans is not None:
            return ans
        ans = bitset_bfs(m, w, s, e, manh)
        if ans is not None:
            return ans
    return cell_bfs(m, w, s, e)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = []
    try:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    except OSError:
        pass
    if names:
        name = sorted(names)[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
    else:
        name = None
        data = sys.stdin.buffer.read()
    answers = [str(solve(m)) for m in data.strip().split(b"\n\n")]
    text = "\n".join(answers) + "\n"
    if name is not None:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
