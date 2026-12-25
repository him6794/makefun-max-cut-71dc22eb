import os
import sys

_FLIP_CACHE = {}

def _flips(n):
    f = _FLIP_CACHE.get(n)
    if f is None:
        f = [(i & -i).bit_length() for i in range(1, 1 << (n - 1))]
        _FLIP_CACHE[n] = f
    return f


def solve_one(n, edges):
    # adjacency as parallel lists for speed
    # Adjacency stores 2*w (the Gray-code neighbour update is +/-2w);
    # diff init sums the 2w values and halves once.
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, 2 * w))
        adj[v].append((u, 2 * w))
    if n <= 1:
        return 0
    # vertex 0 fixed in A; enumerate Gray code over vertices 1..n-1
    # diff[v] = W(v,A) - W(v,B). Initially all in A, so diff[v] = total weight of v.
    diff = [0] * n
    for v in range(n):
        s = 0
        for _, tw in adj[v]:
            s += tw
        diff[v] = s // 2
    best = 0
    cut = 0
    in_a = [True] * n  # all in A initially
    # Gray code: step i (1..2^(n-1)-1) flips vertex (ctz(i) + 1)
    for v in _flips(n):
        if in_a[v]:
            # v: A -> B. cut += diff[v]; neighbours diff -= 2w.
            # diff[v] itself is W(v,A)-W(v,B), independent of v's side: unchanged.
            cut += diff[v]
            dv = diff
            for u, tw in adj[v]:
                dv[u] -= tw
            in_a[v] = False
        else:
            # v: B -> A. cut += -diff[v]; neighbours diff += 2w.
            cut -= diff[v]
            dv = diff
            for u, tw in adj[v]:
                dv[u] += tw
            in_a[v] = True
        if cut > best:
            best = cut
    return best


def main():
    inp = os.listdir("/input")
    src = os.path.join("/input", inp[0])
    with open(src, "rb") as f:
        data = f.read().split()
    it = iter(data)
    t = int(next(it))
    out_lines = []
    for _ in range(t):
        n = int(next(it)); m = int(next(it))
        edges = []
        for _ in range(m):
            u = int(next(it)); v = int(next(it)); w = int(next(it))
            edges.append((u, v, w))
        out_lines.append(str(solve_one(n, edges)))
    out = os.path.join("/output", os.path.basename(src)[:-3] + ".out")
    with open(out, "w") as f:
        f.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
