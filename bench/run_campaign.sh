#!/usr/bin/env bash
# Final benchmark campaign. Run it once, on Ayoub's machine only, from Git Bash:
#   bash bench/run_campaign.sh
# Every run: --timeout 10 (s) and --mem-mb 1024. Same sample for the 0/1 algorithms: the first
# 10 instances of each of the 10 families (--per-family 10), except where stated.
# The runner appends to its CSV, so earlier final_*.csv files are renamed first.
set -u
cd "$(dirname "$0")/.."                      # repository root (bin/, data/, results/)
export PATH="/c/mingw64/bin:$PATH"           # g++ 16 x86_64 and the DLLs bin/runner.exe needs

LOG=results/campaign.log
LIMITS=(--timeout 10 --mem-mb 1024)
EXH=dfs_recursive,dfs_iterative,bfs
DP=dp_topdown,dp_bottomup
ALL_N=10,20,30,50,75,100,150,250,400,650,1000,1600,2500,4000,10000

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG"; }

# One runner call: log the exact command, the runner output and the duration.
run() {
    log "bin/runner.exe $* ${LIMITS[*]}"
    local t0=$SECONDS
    bin/runner.exe "$@" "${LIMITS[@]}" 2>&1 | tee -a "$LOG"
    log "exit ${PIPESTATUS[0]} after $((SECONDS - t0)) s"
}

[ -f data/knapsack_n0010/items_n0010.csv ] || { echo "data/ not found: run this from the repository" >&2; exit 1; }
mkdir -p results
stamp=$(date +%Y%m%d-%H%M%S)
for f in results/final_exhaustive.csv results/final_dp.csv results/final_greedy.csv results/final_greedy.csv.gz "$LOG"; do
    if [ -e "$f" ]; then mv "$f" "$f.old-$stamp"; fi
done
mingw32-make >> "$LOG" 2>&1 || { log "build failed, see $LOG"; exit 1; }

log "=== campaign start: commit $(git rev-parse --short HEAD), $(g++ --version | head -n 1)"
start=$SECONDS

log "=== 1/3 exhaustive search -> results/final_exhaustive.csv"
run --algo $EXH --n 10,20 --per-family 10 --reps 3 --out results/final_exhaustive.csv
run --algo $EXH --n 30    --per-family 10 --reps 1 --out results/final_exhaustive.csv
run --algo $EXH --n 50    --per-family 1  --reps 1 --out results/final_exhaustive.csv

log "=== 2/3 dynamic programming -> results/final_dp.csv"
run --algo $DP --n 10,20,30,50,75,100,150,250 --per-family 10 --reps 3 --out results/final_dp.csv
run --algo $DP --n 400,650,1000               --per-family 10 --reps 1 --out results/final_dp.csv
run --algo $DP --n 1600,2500,4000,10000       --per-family 5  --reps 1 --out results/final_dp.csv

log "=== 3/3 greedy, all 1000 instances per size -> results/final_greedy.csv"
run --algo greedy --n $ALL_N --reps 5 --out results/final_greedy.csv

# final_greedy.csv is about 200 MB (item lists up to n = 10000), above GitHub's 100 MB file limit.
# After the run it is renamed final_greedy_full.csv and kept locally with this .gz (both ignored);
# the committed final_greedy.csv is a light copy with the chosen column emptied (see bench/campaign.md).
gzip -kf results/final_greedy.csv

log "=== campaign end: $(( (SECONDS - start) / 60 )) min"
ls -l results/final_* | tee -a "$LOG"
