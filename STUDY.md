# Study notes — 32 Road Networks: Fastest Python Shortest Paths

## The brief (from the competition requirements/rules, read 2026-12-16)

- Entrypoint `main.py` at the repo root, run as `python3 -P -s main.py`,
  Python 3.13, standard library only, 1 CPU, 1024 MB, no network.
- Each run reads one case from the only file in `/input` (`<id>.in`) and
  writes answers to `/output/<id>.out`; stdin is empty, stdout unread.
- Input: `T` maps (1..32). Each map: `N M S` (N ≤ 5000, M ≤ 25000,
  1 ≤ S ≤ 10 hubs), a line of hub indices, then M lines `u v w`
  (directed, 0 ≤ w ≤ 10^6, self-loops and parallel roads allowed).
- Output per map: reachable-node count and sum of shortest distances
  from the nearest hub, one line per map, plain decimal, one space.
- Scoring: must pass all 14 hidden tests (0.75 s wall cap each), then
  least CPU time wins. Hidden tests hold roughly 30k–80k roads each
  across categories the rules name: chains with shortcuts, dense maps
  with parallel roads, edge cases, long roads (weights 700k–1M,
  distances past 2^32, sums past 10^13), mixed, one hub, road grids,
  separate parts, sparse, ten hubs, the largest map (5000/25000/10),
  32 maps, two-way roads, zero-length roads (mostly 0, rest 1–5).
- The rules warn that importing a pure-Python stdlib module costs its
  compile time every run: heapq ≈ 0.01 s, re ≈ 0.08 s, json ≈ 0.1 s.
  Local `-X importtime` agreed in kind: `_heapq` ≈ 0.1 ms vs
  `heapq` ≈ 5 ms, `_json` ≈ 0.4 ms vs `json` ≈ 96 ms.
- Entry fee: none (`entry_fee` null in requirements, re-verified).
  Deadline 2026-12-20T01:00:00Z. Repo ≤ 1 MiB, source only.

## Leaderboard study (dev board, titles and CPU only — no code read)

441 entries were already listed; the top dev CPU times were about
81.7 ms, 94.8 ms, 96.4 ms, 99.5 ms, 102.3 ms for the 3 public cases.
Winning titles advertise packed-integer edges/heaps, CSR, Dial
buckets for small weights, and C-speed JSON parsing. That matches the
brief's own hints (flat arrays + packed heap entries beat the plain
heapq reference; one Dijkstra per hub is far too slow).

## Approaches considered

1. Tuple adjacency + tuple heap (reference style).
2. Packed-int adjacency `(head << 20) | weight` + packed heap entries
   `(distance << 13) | node` via `_heapq` directly.
3. CSR: packed edges sorted in C, per-node slices found by bisect.
4. Dial circular buckets for small max weight.
5. Distance-bucket dict (bucket per distinct distance, heap over
   distinct distances only) for small weights.
6. Dense compression: keep only the shortest parallel road per pair.
7. Parsing: `map(int, data.split())` vs JSON C scanner. `json.loads`
   is fast but importing json is not; `_json.make_scanner` gives the
   same C scanner for ~0.4 ms import. A* / bidirectional search do
   not apply (no coordinates, no single target — every node's
   distance from the nearest hub is needed, so one multi-source run
   per map is the right shape; per-hub runs repeat the work S times).

## Local benchmarks (synthetic maps shaped like the hidden categories)

This VM is shared and timings are noisy, so candidates were run
interleaved in shuffled order and compared by minimum/median of many
repetitions; only coarse, repeatable gaps were trusted.

Parsing one ~770 KB case (min): split+map ≈ 32 ms, `json.loads`
≈ 14 ms, `_json` scanner ≈ 14 ms (import excluded; scanner import is
~0.4 ms vs ~96 ms for json).

Adjacency build, 5000 nodes / 25000 roads (min): packed edges with
`adj[u].append` ≈ 6.4 ms, append-method cache ≈ 8.6 ms, index loop
≈ 10.7 ms, CSR list-comp + sort ≈ 13.7 ms. Finding the largest
weight via `max(seg[2::3])` costs ≈ 0.6 ms at this size.

Solver only, packed adjacency (min ms): 

| map shape            | packed heap | tuple heap | bucket dict | Dial |
|----------------------|-------------|------------|-------------|------|
| random 5000/25000    | 14.1        | 14.0       | 16.3        |  –   |
| small weights ≤20    | 10.9        | 13.3       | 7.5         | 8.4  |
| grid 70×70, w 1–20   | 7.4         |  –         | 6.0         | 6.5  |
| zero/short roads     | 4.8         |  –         | 3.3         | 3.6  |
| chain + shortcuts    | 10.5        |  –         | 12.2        |  –   |
| chain, weights ≤32   | 2.2         |  –         | 2.7         | 9.9  |
| dense 300/25000      | 6.4         | 8.6        | 6.5         |  –   |

Dial's empty-bucket scan is a liability on chains (9.9 ms), so the
bucket dict is used for short-road maps instead, gated on
`max weight ≤ 64 and roads ≥ 2 × nodes` so sparse/chain shapes keep
the heap. Dense compression (build + solve, 25000 roads) won at
n=20 (5.4 vs 6.5 ms) and n=40 (6.8 vs 8.6 ms) but lost from n=60 up,
so it is gated on `roads > 12 × nodes²`.

## Chosen design (main.py)

`_json` C-scanner parse (split fallback) → packed-int adjacency,
self-loops dropped, dense-pair compression for tiny dense maps →
per map, bucket-dict Dijkstra for short-road maps, packed-heap
Dijkstra otherwise; both seed all hubs at 0, skip stale entries,
accumulate count/sum at settle time, and stop when all nodes settle.

## Correctness

`test_main.py` checks the public sample (`5 11`), hand-built edge
cases (single node, no roads, all hubs, self-loops only, hub with no
way out, all-zero roads, parallel roads, long roads), and 60 random
batches (up to 8 maps each, weights up to 10^6, dense small maps
included) against a plain reference Dijkstra. All pass. The
`/input` → `/output` file path was also exercised on a copy with the
directories pointed at a scratch folder.
