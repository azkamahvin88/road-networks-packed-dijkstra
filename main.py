"""Fastest multi-source shortest paths over up to 32 directed road maps.

Reads the single case file in /input, writes one "count sum" line per map
to the matching file in /output.  With no /input (local sample check) it
reads standard input and prints instead.

Speed choices, all standard library:
  * Parse every integer at once with the C JSON scanner (_json) after
    turning spaces/newlines into commas; importing json/heapq themselves
    would cost far more than their C cores (_json/_heapq).
  * Roads are packed into one int per edge, (head << 20) | weight, in
    per-node adjacency lists; self-loops are dropped while building.
  * One Dijkstra run per map seeded with every hub at distance 0, heap
    entries packed as (distance << 13) | node, stale entries skipped,
    count and distance sum accumulated as nodes settle, stopping as
    soon as every node has settled.
  * Very dense tiny maps (far more roads than node pairs) first keep
    only the shortest road between each ordered pair.
  * Maps whose roads are all short (weight <= 64) and which have at
    least two roads per node settle through distance buckets instead:
    a dict from distance to the nodes first reached at that distance,
    with a small heap over the distinct distances only.  Local timing
    put this ahead of the packed heap on grid-like and zero/short-road
    maps, while the heap stays ahead on chains and long roads, so the
    choice is made per map from its largest road weight.
"""

from os import listdir

try:
    from _heapq import heappop, heappush
except ImportError:  # pragma: no cover - _heapq ships with CPython
    from heapq import heappop, heappush

try:
    from _json import make_scanner
except ImportError:  # pragma: no cover
    make_scanner = None

_INF = 1 << 62
_SEPARATORS = bytes.maketrans(b" \n", b",,")


class _ScanContext:
    """The attributes _json.make_scanner reads, mirroring JSONDecoder."""

    object_hook = None
    object_pairs_hook = None
    parse_int = int
    parse_float = float
    parse_constant = float
    strict = True
    memo = {}


_scan = make_scanner(_ScanContext()) if make_scanner is not None else None


def _parse(data):
    if _scan is not None:
        text = "[" + data.translate(_SEPARATORS).rstrip(b",").decode() + "]"
        return _scan(text, 0)[0]
    return list(map(int, data.split()))


def solve(data):
    nums = _parse(data)
    pos = 1
    lines = []
    push = heappush
    pop = heappop
    for _ in range(nums[0]):
        n, m, s = nums[pos], nums[pos + 1], nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + s]
        pos += s
        seg = nums[pos:pos + 3 * m]
        pos += 3 * m

        adj = [[] for _ in range(n)]
        triples = iter(seg)
        if m > 12 * n * n:
            # Dense tiny map: parallel roads dominate, keep the shortest
            # road for each ordered pair before running Dijkstra.
            best = {}
            for u, v, w in zip(triples, triples, triples):
                if u == v:
                    continue
                key = (u << 13) | v
                old = best.get(key)
                if old is None or w < old:
                    best[key] = w
            for key, w in best.items():
                adj[key >> 13].append(((key & 8191) << 20) | w)
            max_w = max(best.values(), default=0)
        else:
            for u, v, w in zip(triples, triples, triples):
                if u != v:
                    adj[u].append((v << 20) | w)
            max_w = max(seg[2::3], default=0)

        dist = [_INF] * n
        for hub in hubs:
            dist[hub] = 0
        count = 0
        total = 0
        if max_w <= 64 and m >= 2 * n:
            buckets = {0: list(hubs)}
            bucket_get = buckets.get
            distances = [0]
            while distances:
                d = pop(distances)
                bucket = buckets.pop(d, None)
                if bucket is None:
                    continue
                for u in bucket:
                    if dist[u] != d:
                        continue
                    count += 1
                    total += d
                    if count == n:
                        break
                    for edge in adj[u]:
                        v = edge >> 20
                        nd = d + (edge & 1048575)
                        if nd < dist[v]:
                            dist[v] = nd
                            waiting = bucket_get(nd)
                            if waiting is None:
                                buckets[nd] = [v]
                                push(distances, nd)
                            else:
                                waiting.append(v)
                if count == n:
                    break
        else:
            heap = []
            for hub in hubs:
                push(heap, hub)
            while heap:
                key = pop(heap)
                d = key >> 13
                u = key & 8191
                if d != dist[u]:
                    continue
                count += 1
                total += d
                if count == n:
                    break
                for edge in adj[u]:
                    v = edge >> 20
                    nd = d + (edge & 1048575)
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        lines.append(f"{count} {total}")
    return "\n".join(lines) + "\n"


def main():
    try:
        name = listdir("/input")[0]
    except (OSError, IndexError):
        from sys import stdin, stdout

        stdout.write(solve(stdin.buffer.read()))
        return
    with open("/input/" + name, "rb") as handle:
        answer = solve(handle.read())
    stem = name[:-3] if name.endswith(".in") else name
    with open("/output/" + stem + ".out", "w", encoding="utf-8") as handle:
        handle.write(answer)


main()
