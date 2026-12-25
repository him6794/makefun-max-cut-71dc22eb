import os
import sys

_FLIP_CACHE = {}

def _flips(n):
    f = _FLIP_CACHE.get(n)
    if f is None:
        f = [(i & -i).bit_length() for i in range(1, 1 << (n - 1))]
        _FLIP_CACHE[n] = f
    return f


def _gray(n, edges):
    # Gray-code enumeration over vertices 1..n-1 (vertex 0 fixed in A).
    # Adjacency stores 2*w; diff[v] = W(v,A) - W(v,B), updated +/-2w per flip.
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, 2 * w))
        adj[v].append((u, 2 * w))
    if n <= 1:
        return 0
    diff = [0] * n
    for v in range(n):
        s = 0
        for _, tw in adj[v]:
            s += tw
        diff[v] = s // 2
    best = 0
    cut = 0
    in_a = [True] * n
    _adj = adj
    _diff = diff
    _in = in_a
    for v in _flips(n):
        if _in[v]:
            cut += _diff[v]
            for u, tw in _adj[v]:
                _diff[u] -= tw
            _in[v] = False
        else:
            cut -= _diff[v]
            for u, tw in _adj[v]:
                _diff[u] += tw
            _in[v] = True
        if cut > best:
            best = cut
    return best


def _bb(n, edges, budget=60000):
    # Degree-order branch-and-bound with greedy lower bound.
    # Bound: cut + weight of edges not both assigned. Vertex order[0]
    # (highest degree) is fixed to side 0 to break complement symmetry.
    # Returns (best, completed); completed=False if node budget exceeded.
    if n <= 1:
        return 0, True
    adj = [[] for _ in range(n)]
    total = 0
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
        total += w
    order = sorted(range(n), key=lambda x: -len(adj[x]))
    assigned = [False] * n
    side = [0] * n
    # Greedy lower bound in degree order.
    for v in order:
        g0 = g1 = 0
        for u, w in adj[v]:
            if assigned[u]:
                if side[u]:
                    g0 += w
                else:
                    g1 += w
        side[v] = 0 if g0 >= g1 else 1
        assigned[v] = True
    best = sum(w for u, v, w in edges if side[u] != side[v])
    for i in range(n):
        assigned[i] = False
        side[i] = 0
    nodes = [0]

    def dfs(idx, cut, remaining):
        nonlocal best
        nodes[0] += 1
        if nodes[0] > budget:
            return
        if cut + remaining <= best:
            return
        if idx == n:
            if cut > best:
                best = cut
            return
        v = order[idx]
        g0 = g1 = 0
        rem_dec = 0
        for u, w in adj[v]:
            if assigned[u]:
                rem_dec += w
                if side[u]:
                    g0 += w
                else:
                    g1 += w
        if g0 >= g1:
            trials = ((0, g0), (1, g1))
        else:
            trials = ((1, g1), (0, g0))
        for s, g in trials:
            assigned[v] = True
            side[v] = s
            dfs(idx + 1, cut + g, remaining - rem_dec)
            assigned[v] = False
            if nodes[0] > budget:
                return

    assigned[order[0]] = True
    side[order[0]] = 0
    dfs(1, 0, total)
    return best, nodes[0] <= budget


def solve_one(n, edges):
    if n <= 1:
        return 0
    if len(edges) <= 110:
        best, done = _bb(n, edges)
        if done:
            return best
    return _gray(n, edges)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    inp = os.listdir(in_dir)
    src = os.path.join(in_dir, inp[0])
    with open(src, "rb") as f:
        data = f.read().split()
    it = iter(data)
    t = int(next(it))
    out_lines = []
    for _ in range(t):
        n = int(next(it))
        m = int(next(it))
        edges = []
        for _ in range(m):
            edges.append((int(next(it)), int(next(it)), int(next(it))))
        out_lines.append(str(solve_one(n, edges)))
    out = os.path.join(out_dir, os.path.basename(src)[:-3] + ".out")
    with open(out, "w") as f:
        f.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
