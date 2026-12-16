# Changes made to your work for the final report

From Ayoub (lead), 16 December 2026. Read the part for you, then the section of the report
about your algorithms, so you can explain every change at the defense.
The final report is `report/main.pdf` (29 pages: 27 for the body and the references, 2 for the appendix).

## For everyone

- **Numbers.** Every number in the report comes from the final campaign (`results/final_*.csv`,
  run once on Ayoub's machine on 15 December). The script `scripts/make_tables.py` computes it, and
  the text uses `\R{key}` instead of the number (the values are in `report/tables/numbers.tex`).
  Never type a number in the report: change the script and run it again.
- **Questions.** All the questions of the assignment are answered in one new section,
  `report/sections/results.tex` (Section 9 of the PDF). Each answer gives a table or a figure and
  the reason. Your answers from your own files were moved there and completed with the numbers.
- **Order of the sections:** introduction, problem definition, exhaustive search, Top-Down DP,
  Bottom-Up DP, complexity, greedy, experimental setup, results and discussion, conclusion,
  contributions, references, appendix.
- **Contributions.** Check the table in Section 11 and tell Ayoub if something about you is wrong.
- **Names in `git shortlog`:** "manar" and "manarall" are both Manar, "cheraitia" is Naima,
  "The Foxxx" is Foxxx, "Ayoub Meziani" (GitHub website) and "Ayoub-Meziani" are both Ayoub.

## Manar: exhaustive search

Files: `report/sections/exhaustive.tex`, `src/exhaustive/*.cpp`.

- Your `exhaustive.tex` was taken into `main` as commit `9e28926`, with you as the author. Your pull
  request #9 was closed without merging, because its content was already on `main`; `bfs.cpp` on
  `main` keeps the comments.
- **New subsection "Principle and Data Structures"** (replaces "Algorithmic Design"). It explains how
  each algorithm stores the tree: the 64-bit mask, the 32-byte frames of iterative DFS, the single
  array of 24-byte nodes in BFS. Why: the defense asks about data structures.
- **Correction:** the old text said all three algorithms check memory with `lim.too_big()`. In the
  code only iterative DFS and BFS do; recursive DFS does not allocate anything.
- **BFS pseudocode:** the loop now runs `i = 1..n` with `bit = 1 << (i-1)`, so `w_i` is the same item
  as in your two DFS algorithms (items numbered from 1). Before, it ran `i = 0..n-1` with `w_i`.
- **The five questions** moved to Section 9.1 of the PDF, with the campaign numbers instead of
  `[TBD]`. Your theory (same value but different subset on ties, registers against memory, `24·2^n`
  bytes for BFS, the formula for the largest `n`) is used there.
- **Correction:** "a straight line of slope `log_2 e`" was wrong. `2^n` is a straight line on a
  logarithmic time axis; its slope is `log10(2) ≈ 0.30` per item on a base-10 axis (1 on a base-2
  axis), not `log_2 e`. The text now just says "a straight line on the logarithmic axis".
- An invisible character (UTF-8 byte order mark) at the start of the file was removed.
- **Code:** your algorithms were not changed. On 15 December (commit `1f9b296`) the comments of
  `bfs.cpp` were put back after a version without comments.
- **What to study (Section 9.1):** iterative DFS is 2.5 to 3 times slower than recursive DFS (same
  `Θ(2^n)`, but it writes frames to memory for every node); at `n = 30` it finished only 36 of 100
  instances, because each run needs almost the whole 10 s and the laptop slowed down during the run
  (the first runs finished, the later ones did not); BFS gives MEMOUT at `n = 30` because
  `24 · 2^30` bytes is 24 GB, more than the 1 GB budget.

## Naima: Top-Down dynamic programming

Files: `report/sections/dp.tex`, `report/sections/complexity.tex`, `report/sections/dp_discussion.tex`,
`src/dp/dp_topdown.cpp`, `scripts/m3_tables.py`.

- **`dp.tex`:** the "Validation" subsection (with `XX`) was removed; it is now question 1 of
  Section 9.2, with the real numbers. The rest of your section is unchanged.
- **`complexity.tex`:** your Top-Down analysis, the "reachable states" paragraph and the
  "pseudo-polynomial" subsection are kept. Changes:
  - one table for all eight algorithms instead of four rows, and new subsections for exhaustive
    search, Bottom-Up DP and greedy;
  - one precision: the memo table is allocated and filled with `UNVISITED` before the recursion,
    so the time is `Θ(nW)` even when few states are reachable;
  - the example "n = 1000 and W = 10^6 would need about 8 GB" was replaced by the largest capacity
    of our sample (computed by the script);
  - "Theory versus Measurements" and "Exhaustive Search versus Dynamic Programming" moved to the
    results section (Sections 9.2 and 9.3).
- **`dp_discussion.tex`** was deleted. Your six answers are in Section 9.2 with the numbers. The
  answer to question 2 (advantages and limits of memoization and tabulation) keeps your arguments,
  with measured numbers added.
- On 15 December (commit `9d54091`) the numbers measured on your machine were removed from the DP
  text and tables: all timings must come from the single campaign.
- **`m3_tables.py`** was not changed but is no longer used: `make_tables.py` makes all the tables.
  The placeholder table `dp_tables.tex` was deleted.
- **Code:** `dp_topdown.cpp` was not changed.
- **What to study (Section 9.2):** the measured memory of Top-Down equals `8n(W+1)` bytes on every
  run, and every MEMOUT is a table larger than 1 GB (first failures at `n = 650`); Bottom-Up was
  faster on 92% of the instances (about 10 ns per cell for Top-Down against about 1 ns); in
  `multiple_optima` all items are identical, so few states are reachable and Top-Down is fast there.

## Foxxx: template, graphs and greedy discussion

Files: `report/main.tex`, `scripts/plots.py`, `report/figures/*`, `report/sections/greedy.tex`.

- **`main.tex`** (your template): new order of the sections, `\input{tables/numbers}` for the
  numbers, real bibliography (`report/refs.bib`, built with bibtex), 11pt instead of 12pt (to stay
  under 30 pages), and an appendix with the long tables.
- **`plots.py`** was rewritten (commits `b393566` and `d08c13f`) so the four graphs answer the
  assignment:
  1. exhaustive: OK count where not all runs are OK (iterative DFS 36/100 at `n = 30`), crosses for
     sizes with no OK run (BFS MEMOUT at `n = 30`, everything fails at `n = 50`), `2^n` guide line;
  2. DP: only the instances solved by both DPs, log-log axes, failures listed below the graph,
     points joined only where both DPs solved at least half of the instances;
  3. exhaustive against DP: the same 100 instances at `n = 10, 20, 30`, an algorithm drawn only if
     it solved all of them;
  4. greedy: page 1 time against `n`; page 2 the gap `(ratio − rule)/ratio` per size and per family.

  It reads only `results/final_*.csv`, and running it again gives identical PDFs.
- **`greedy.tex`:** the ```` ```latex ```` fences at the top and bottom were removed (LaTeX printed
  them as text). Your discussion of the seven questions moved to Section 9.4 with numbers from the
  script:
  - "6,526 instances" (value rule optimal) is confirmed; "4,551" (weight rule) too;
  - the averages "92.23%" and "91.43%" (ratio of the mean values) were replaced by the mean gap per
    instance (7.8% and 8.6%), which is what the graph shows;
  - "the chosen column is empty, so we cannot check the items" is now answered: the full CSV (kept on
    Ayoub's machine, 200 MB) shows identical items and fractions on 1513 instances (10.1%);
  - the mean times over all sizes were replaced by the times at `n = 10 000` and the slopes of the
    curves.
- **What to study (Section 9.4 and the proof in Section 7.4):** why only the ratio rule is optimal
  (exchange argument), the two counterexamples, and why all three rules cost `O(n log n)`.

## What Ayoub added

`make_tables.py` and all the generated tables; the sections introduction, problem definition,
Bottom-Up DP, experimental setup, results and discussion, conclusion and contributions; the complexity
table; `refs.bib`; the final editing of all sections.
