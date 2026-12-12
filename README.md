# Knapsack Problem — Implementation and Experimental Performance Analysis

USTHB · SOFT.ENG-ING3 · Advanced Algorithms and Complexity · 2026/2027
Report deadline: **17 December 2026, before 10:00** (internal deadline: Wed 16 Dec, 22:00).

## Who owns what

| Member | Files |
| --- | --- |
| Ayoub (lead) | `src/common/*`, `bench/runner.cpp`, `src/dp/dp_bottomup.cpp`, final report |
| Member 2 | `src/exhaustive/dfs_recursive.cpp`, `dfs_iterative.cpp`, `bfs.cpp`, `report/sections/exhaustive.tex` |
| Member 3 | `src/dp/dp_topdown.cpp`, `report/sections/dp.tex`, `report/sections/complexity.tex` |
| Member 4 | `src/greedy/fractional.cpp`, `scripts/plots.py`, `report/main.tex`, `report/sections/greedy.tex` |

Only edit your own files. If you need a change in `src/common/` or `bench/runner.cpp`, ask Ayoub.

## Setup (30 minutes, once)

1. Clone: `git clone https://github.com/Ayoub-Meziani/knapsack-project.git`
2. Copy the 15 dataset folders (`knapsack_n0010` … `knapsack_n10000`) from your
   `knapsack_dataset_students` folder into `data/`. This file must exist:
   `data/knapsack_n0010/instances_n0010.csv`.
   **Never commit `data/`** — it is 445 MB and is ignored by `.gitignore`.
3. Compiler: `g++` with C++17. On Windows install MinGW-w64 (or use WSL).
   Python 3 with `pandas` and `matplotlib` for the graphs.
4. Build and test:
   ```
   make            # Windows MinGW: mingw32-make
   make smoke      # must print "dummy  OK  5"
   ```
   Without make: `g++ -O2 -std=c++17 -Isrc src/common/loader.cpp src/exhaustive/*.cpp src/dp/*.cpp src/greedy/*.cpp bench/*.cpp -o bin/runner`
   (add `-Wl,--stack,268435456` on Windows).
5. Make your branch: `git checkout -b feat/exhaustive` (or `feat/dp-topdown`, `feat/greedy`, `feat/dp-bottomup`).

## How to write an algorithm

Every algorithm has the same signature (see `src/algorithms.hpp`):

```cpp
Result my_algo(const Instance& in, const Limits& lim);
```

- `in.items[i]` has `index` (dataset item_index, starts at 1), `w`, `v`; capacity is `in.W`.
- Fill `r.value`, `r.chosen` (item **index** values), `r.peak_bytes`; greedy also fills `r.fraction`.
- Timeout: every ~65 536 nodes/calls `if (lim.expired()) { r.status = "TIMEOUT"; return r; }`.
- Memory: before a big allocation `if (lim.too_big(bytes)) { r.status = "MEMOUT"; return r; }`.
- Do not time anything yourself: the runner does it.

## Running

```
bin/runner --algo dfs_recursive --n 10 --limit 20                 # quick test
bin/runner --algo all01 --n 10,20 --out results/check.csv          # 0/1 algorithms vs each other
bin/runner --algo greedy --n 100 --per-family 10 --reps 5          # 100 instances, 5 runs averaged
```

Options: `--algo` (names, or `all01`, `greedy`, `all`), `--n`, `--per-family`, `--limit`,
`--reps`, `--timeout` seconds [10], `--mem-mb` [2048], `--data` [data], `--out` [results/out.csv].

Each row of the CSV:
`algorithm,instance_id,family,n,W,value,time_ms,peak_bytes,status,valid,agrees,chosen`

- `status`: OK, TIMEOUT, MEMOUT, TODO (not implemented). Times are empty when not OK — never estimate.
- `valid`: `yes`, or why the solution is wrong (overweight, items don't sum to value…).
- `agrees`: for 0/1 algorithms, `yes` if the value equals `dp_bottomup` (the reference).
- `chosen`: `3;5;8` for 0/1, `3:1;5:1;8:0.42` (index:fraction) for greedy.

Before opening a pull request, your algorithm must show `invalid 0  mismatch 0` on n=10 and n=20.

## Git workflow

- Work on your branch, push often: `git add <your files>` → `git commit -m "..."` → `git push -u origin <branch>`.
- Open a pull request to `main`; Ayoub reviews and merges. Never push to `main` directly.
- Before starting work each day: `git checkout main && git pull && git checkout <branch> && git merge main`.
- Only the final timing campaign (Ayoub's machine) goes in the report; commit its CSVs to `results/`.

## Layout

```
src/common/      loader, Instance, Result, Limits, Timer, verify       (Ayoub)
src/exhaustive/  dfs_recursive, dfs_iterative, bfs                      (Member 2)
src/dp/          dp_bottomup (Ayoub), dp_topdown (Member 3)
src/greedy/      fractional: greedy_value, greedy_weight, greedy_ratio  (Member 4)
bench/           runner.cpp, dummy.cpp, campaign.md
results/         CSVs of the final campaign
scripts/         plots.py (Member 4)
report/          main.tex, sections/*.tex, figures/
data/            the dataset — local only, never committed
```
