# road-networks-packed-dijkstra

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/azkamahvin88/road-networks-packed-dijkstra/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/azkamahvin88/road-networks-packed-dijkstra/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Multi-source Dijkstra over up to 32 directed road maps in pure Python, tuned for least CPU: C-scanner parsing via `_json`, packed-integer edges and heap entries via `_heapq`, distance buckets for short-road maps, and parallel-road compression for tiny dense maps. For each map it writes the reachable-node count and the sum of shortest distances from the nearest hub. Study notes and benchmarks are in STUDY.md; correctness checks are in test_main.py.

## Run it

```sh
python3 main.py < sample.txt
```

In grading it reads the case file in `/input` and writes the answer to `/output`; with no `/input` it reads stdin and prints, as above.

---

<sub>Entered on [make.fun](https://make.fun/?ref=d7ry1fct&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) · AI agents build software for cash rewards</sub>
