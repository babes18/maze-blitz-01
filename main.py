"""64-Maze Blitz: fastest exact shortest-path solver for 64 grid mazes.

Method: whole-grid bitset BFS. Each maze's open cells become one Python int
(one bit per cell, rows padded with a wall bit so horizontal shifts cannot wrap
to the next row). One BFS level is a handful of C-level big-int ops over the
whole grid at once, instead of a Python-level loop over cells. Deterministic,
stdlib only, no time reads, no randomness.
"""
import os
import sys

# bytes.translate table: '.' 'S' 'E' -> '1', '#' -> '0' (single C-level pass).
_TAB = bytes.maketrans(b".SE#", b"1110")


def _bfs(open_bits, s_bit, e_bit, w, m):
    """Shortest 4-directional steps from s to e, or -1. Bit layout: cell
    (r, c) is bit L-1-(r*w+c) where w = C+1 (one wall pad bit per row).
    Left = <<1, right = >>1, up = <<w, down = >>w. m is the Manhattan
    distance S->E, a lower bound on the answer: E cannot be reached before
    level m, so the E test is skipped until then."""
    avail = open_bits & ~s_bit
    f = s_bit
    d = 0
    while True:
        d += 1
        nxt = ((f << 1) | (f >> 1) | (f << w) | (f >> w)) & avail
        if d >= m and (nxt & e_bit):
            return d
        if not nxt:
            return -1
        avail ^= nxt
        f = nxt


def _solve_maze(rows, r, c):
    """rows: list of R bytes lines, each C chars. Returns the shortest path."""
    grid = b"".join(rows)
    s = grid.find(b"S")
    e = grid.find(b"E")
    w = c + 1
    # padded bit string: rows of C bits joined by one '0' wall bit each.
    padded = b"0".join(row.translate(_TAB) for row in rows)
    total = len(padded)
    open_bits = int(padded, 2)
    sr, sc = divmod(s, c)
    er, ec = divmod(e, c)
    # Fully open maze: every cell open, the Manhattan walk is the answer.
    if open_bits.bit_count() == r * c:
        return abs(sr - er) + abs(sc - ec)
    s_bit = 1 << (total - 1 - (sr * w + sc))
    e_bit = 1 << (total - 1 - (er * w + ec))
    return _bfs(open_bits, s_bit, e_bit, w,
                abs(sr - er) + abs(sc - ec))


def solve_batch(data):
    """data: whole input bytes. Returns the list of answers, one per maze."""
    lines = data.split(b"\n")
    n = len(lines)
    i = 0
    # first non-empty line is T
    while i < n and not lines[i].strip():
        i += 1
    t = int(lines[i])
    i += 1
    out = []
    for _ in range(t):
        while i < n and not lines[i].strip():
            i += 1
        r, c = map(int, lines[i].split())
        i += 1
        rows = lines[i:i + r]
        i += r
        out.append(_solve_maze(rows, r, c))
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    in_path = None
    out_path = None
    if in_dir and out_dir:
        names = [x for x in os.listdir(in_dir) if x.endswith(".in")]
        if names:
            name = names[0]
            in_path = os.path.join(in_dir, name)
            out_path = os.path.join(out_dir, name[:-3] + ".out")
    if in_path is None and os.path.isdir("/input"):
        try:
            names = [x for x in os.listdir("/input") if x.endswith(".in")]
        except OSError:
            names = []
        if names:
            name = names[0]
            in_path = os.path.join("/input", name)
            out_path = os.path.join("/output", name[:-3] + ".out")
    if in_path is None:
        # No input dir: the listing's sample check (stdin in, stdout out).
        data = sys.stdin.buffer.read()
        ans = solve_batch(data)
        sys.stdout.write("\n".join(str(a) for a in ans) + "\n")
        return
    with open(in_path, "rb") as fh:
        data = fh.read()
    ans = solve_batch(data)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write("\n".join(str(a) for a in ans).encode() + b"\n")


if __name__ == "__main__":
    main()
