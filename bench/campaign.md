# Final timing campaign

All timings in the report come from this single run on one machine (Ayoub's), so they can be compared. Members do not run benchmarks.

Machine: CPU 12th Gen Intel Core i5-1235U (laptop; 10 cores = 2 performance + 8 efficiency, 12 threads) · RAM 15.7 GB · OS Microsoft Windows 11 Pro 64-bit, version 10.0.26300 (build 26300) · `g++ --version`: `g++.exe (MinGW-W64 x86_64-ucrt-posix-seh, built by Brecht Sanders, r3) 16.2.0`

Build: `mingw32-make` (GNU Make 4.4.1) from Git Bash (GNU bash 5.2.37): `-fno-ident -O2 -std=c++17 -Wall -Wextra -Isrc`, linked with `-Wl,--stack,268435456` (256 MB stack); no warnings. Code: `main` at `7ae07ad`.

Checklist before the run: laptop plugged in, other apps closed, Windows power mode "Best performance", sleep set to "Never" while plugged in, PC not used during the run. Top-down DP may use up to 1 GB of RAM.

| Algorithm | Sizes (n) | Instances per size | Reps | Timeout | Memory |
| --- | --- | --- | --- | --- | --- |
| dfs_recursive, dfs_iterative, bfs | 10, 20 | 100 (10 per family) | 3 | 10 s | 1024 MB |
| | 30 | 100 (10 per family) | 1 | 10 s | 1024 MB |
| | 50 | 10 (1 per family) | 1 | 10 s | 1024 MB |
| dp_topdown, dp_bottomup | 10, 20, 30, 50, 75, 100, 150, 250 | 100 (10 per family) | 3 | 10 s | 1024 MB |
| | 400, 650, 1000 | 100 (10 per family) | 1 | 10 s | 1024 MB |
| | 1600, 2500, 4000, 10000 | 50 (5 per family) | 1 | 10 s | 1024 MB |
| greedy_value, greedy_weight, greedy_ratio | all 15 sizes | 1000 | 5 | 10 s | 1024 MB |

The 0/1 algorithms use the same sample: the first k instances of each of the 10 families (`--per-family k`); a smaller k is a subset of the same sample. With `--reps k` the time is the mean of the OK runs; a TIMEOUT or MEMOUT is not repeated, and no time is estimated for it.

Commands run by `bash bench/run_campaign.sh` from the repository root, on 2026-12-15 from 19:27 to 20:09 (42 min). Every runner call exited with code 0:

```
# 1. Exhaustive search -> results/final_exhaustive.csv
bin/runner.exe --algo dfs_recursive,dfs_iterative,bfs --n 10,20 --per-family 10 --reps 3 --out results/final_exhaustive.csv --timeout 10 --mem-mb 1024
bin/runner.exe --algo dfs_recursive,dfs_iterative,bfs --n 30 --per-family 10 --reps 1 --out results/final_exhaustive.csv --timeout 10 --mem-mb 1024
bin/runner.exe --algo dfs_recursive,dfs_iterative,bfs --n 50 --per-family 1 --reps 1 --out results/final_exhaustive.csv --timeout 10 --mem-mb 1024

# 2. Dynamic programming -> results/final_dp.csv
bin/runner.exe --algo dp_topdown,dp_bottomup --n 10,20,30,50,75,100,150,250 --per-family 10 --reps 3 --out results/final_dp.csv --timeout 10 --mem-mb 1024
bin/runner.exe --algo dp_topdown,dp_bottomup --n 400,650,1000 --per-family 10 --reps 1 --out results/final_dp.csv --timeout 10 --mem-mb 1024
bin/runner.exe --algo dp_topdown,dp_bottomup --n 1600,2500,4000,10000 --per-family 5 --reps 1 --out results/final_dp.csv --timeout 10 --mem-mb 1024

# 3. Greedy, all 1000 instances per size -> results/final_greedy.csv
bin/runner.exe --algo greedy --n 10,20,30,50,75,100,150,250,400,650,1000,1600,2500,4000,10000 --reps 5 --out results/final_greedy.csv --timeout 10 --mem-mb 1024
```

Outputs and notes:

- Committed: `results/final_exhaustive.csv` (930 rows), `results/final_dp.csv` (2600 rows) and `results/final_greedy.csv` (45 000 rows). The log `results/campaign.log` stays on Ayoub's machine (`*.log` is ignored).
- The runner's greedy CSV was 200 MB (the `chosen` column lists up to 10 000 items per row), above GitHub's 100 MB file limit. It was renamed `results/final_greedy_full.csv` and kept locally, with the `final_greedy.csv.gz` the script makes (both ignored). The committed `results/final_greedy.csv` has the same rows and columns, with `chosen` left empty.
- In `final_exhaustive.csv` the `agrees` column compares each algorithm with the first 0/1 algorithm that finished OK in the same command (`dp_bottomup` is not run there). Compare with `final_dp.csv` by `instance_id`: the sample is the same.
