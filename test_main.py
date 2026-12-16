"""Correctness checks: run main.py as a subprocess (stdin fallback path)
and compare against a plain reference Dijkstra on generated maps."""

import heapq
import random
import subprocess
import sys


def reference(maps):
    lines = []
    for n, hubs, edges in maps:
        adj = [[] for _ in range(n)]
        for u, v, w in edges:
            adj[u].append((v, w))
        dist = [None] * n
        heap = []
        for h in hubs:
            dist[h] = 0
            heapq.heappush(heap, (0, h))
        while heap:
            d, u = heapq.heappop(heap)
            if d != dist[u]:
                continue
            for v, w in adj[u]:
                nd = d + w
                if dist[v] is None or nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(heap, (nd, v))
        reached = [d for d in dist if d is not None]
        lines.append(f"{len(reached)} {sum(reached)}")
    return "\n".join(lines) + "\n"


def encode(maps):
    out = [str(len(maps))]
    for n, hubs, edges in maps:
        out.append(f"{n} {len(edges)} {len(hubs)}")
        out.append(" ".join(map(str, hubs)))
        out += [f"{u} {v} {w}" for u, v, w in edges]
    return ("\n".join(out) + "\n").encode()


def run(maps):
    proc = subprocess.run(
        [sys.executable, "-P", "-s", "main.py"],
        input=encode(maps), capture_output=True, check=True,
    )
    return proc.stdout.decode()


def main():
    sample = [(5, [0, 3], [(0, 1, 4), (1, 2, 2), (3, 2, 1),
                            (2, 4, 5), (0, 4, 10), (3, 1, 10)])]
    assert run(sample) == "5 11\n", run(sample)

    edge_maps = [
        (1, [0], []),                                    # single node
        (4, [2], []),                                    # no roads
        (3, [0, 1, 2], [(0, 1, 5), (1, 2, 5)]),         # every node a hub
        (3, [0], [(0, 0, 0), (1, 1, 3), (2, 2, 3)]),    # self-loops only
        (3, [0], [(1, 2, 1)]),                           # hub has no way out
        (4, [0], [(0, 1, 0), (1, 2, 0), (2, 3, 0)]),    # all zero length
        (2, [0], [(0, 1, 9), (0, 1, 3), (0, 1, 7)]),    # parallel roads
        (3, [0], [(0, 1, 1000000), (1, 2, 1000000)]),   # long roads
    ]
    assert run(edge_maps) == reference(edge_maps)

    rng = random.Random(20261216)
    for trial in range(60):
        maps = []
        for _ in range(rng.randint(1, 8)):
            n = rng.choice([1, 2, 5, 20, 60, 300])
            m = rng.randint(0, min(25000, 40 * n))
            hubs = rng.sample(range(n), rng.randint(1, min(10, n)))
            w_hi = rng.choice([0, 5, 64, 1000, 1000000])
            edges = [(rng.randrange(n), rng.randrange(n),
                      rng.randint(0, w_hi)) for _ in range(m)]
            maps.append((n, hubs, edges))
        got, want = run(maps), reference(maps)
        assert got == want, (trial, got, want)
    print("all correctness checks passed")


if __name__ == "__main__":
    main()
