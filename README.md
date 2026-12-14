[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/tanakatsu33/vertex-cover-repo/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/tanakatsu33/vertex-cover-repo/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

# Exact minimum vertex cover

Standalone standard-library Python bitmask branch-and-bound for graphs of up to
40 vertices. Deduplicates edges, removes isolated vertices, reduces leaves,
and branches on a maximum-degree vertex. Greedy cover and independent-set
heuristics initialize the incumbent; matching and clique-partition lower bounds
prune the search. Complete graphs and residual cycle components are solved directly.

Reads the single `/input/*.in` batch and writes matching `/output/*.out`.
The local grader's `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` are also supported.

Run local correctness checks and benchmarks with `python3 test_local.py`.
