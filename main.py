# Futoshiki: bitmask domains, inequality bound propagation, MRV search.
import os
import sys
sys.setrecursionlimit(10000)


def solve_one(n, grid, ineq):
    full = (1 << n) - 1
    dom = [full] * (n * n)
    for r in range(n):
        for c in range(n):
            v = grid[r][c]
            if v:
                dom[r * n + c] = 1 << (v - 1)
    peers = []
    for r in range(n):
        for c in range(n):
            p = [r * n + k for k in range(n) if k != c]
            p += [k * n + c for k in range(n) if k != r]
            peers.append(p)
    less = [[] for _ in range(n * n)]    # cells that must be greater
    greater = [[] for _ in range(n * n)]  # cells that must be smaller
    for r1, c1, r2, c2 in ineq:
        a, b = r1 * n + c1, r2 * n + c2
        less[a].append(b)
        greater[b].append(a)

    def propagate(dom):
        # returns new dom list or None; iterate to fixpoint
        dom = dom[:]
        changed = True
        while changed:
            changed = False
            # singleton elimination in rows/cols
            for i in range(n * n):
                d = dom[i]
                if d == 0:
                    return None
                if d & (d - 1) == 0:
                    for p in peers[i]:
                        if dom[p] & d:
                            if dom[p] == d:
                                return None
                            dom[p] &= ~d
                            if dom[p] == 0:
                                return None
                            changed = True
            # hidden singles per row/col
            for unit_start, step in [(r * n, 1) for r in range(n)] + \
                                    [(c, n) for c in range(n)]:
                cells = [unit_start + k * step for k in range(n)]
                for v in range(n):
                    bit = 1 << v
                    where = [i for i in cells if dom[i] & bit]
                    if not where:
                        return None
                    if len(where) == 1 and dom[where[0]] != bit:
                        dom[where[0]] = bit
                        changed = True
            # inequality bounds: a < b
            for a in range(n * n):
                for b in less[a]:
                    # b must exceed min(a); a must be below max(b)
                    min_a = (dom[a] & -dom[a]).bit_length() - 1
                    max_b = dom[b].bit_length() - 1
                    new_b = dom[b] & (full << (min_a + 1)) & full
                    new_a = dom[a] & ((1 << max_b) - 1)
                    if new_b == 0 or new_a == 0:
                        return None
                    if new_b != dom[b]:
                        dom[b] = new_b
                        changed = True
                    if new_a != dom[a]:
                        dom[a] = new_a
                        changed = True
        return dom

    def search(dom):
        dom = propagate(dom)
        if dom is None:
            return None
        # MRV
        best, best_cnt = -1, 99
        for i, d in enumerate(dom):
            cnt = bin(d).count("1")
            if 1 < cnt < best_cnt:
                best, best_cnt = i, cnt
        if best == -1:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d &= d - 1
            nxt = dom[:]
            nxt[best] = bit
            got = search(nxt)
            if got is not None:
                return got
        return None

    sol = search(dom)
    out = []
    for r in range(n):
        row = [str(sol[r * n + c].bit_length()) for c in range(n)]
        out.append(" ".join(row))
    return out


def main():
    in_dir = "/input"
    names = os.listdir(in_dir) if os.path.isdir(in_dir) else []
    if names:
        with open(os.path.join(in_dir, names[0]), encoding="utf-8") as f:
            data = f.read()
    else:
        data = sys.stdin.read()
    nums = list(map(int, data.split()))
    it = iter(nums)
    t = next(it, 0)
    lines = []
    for _ in range(t):
        n = next(it); k = next(it)
        grid = [[next(it) for _ in range(n)] for _ in range(n)]
        ineq = [(next(it), next(it), next(it), next(it)) for _ in range(k)]
        lines.extend(solve_one(n, grid, ineq))
    text = "\n".join(lines) + ("\n" if lines else "")
    if names:
        os.makedirs("/output", exist_ok=True)
        out_name = names[0].rsplit(".", 1)[0] + ".out"
        with open(os.path.join("/output", out_name), "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
