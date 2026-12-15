# Build: `make` (Linux / WSL / macOS) or `mingw32-make` (Windows: Git Bash, cmd or PowerShell).
# Output: bin/runner (bin/runner.exe on Windows).
# No shell-specific commands are used, so it works whichever shell make picks.
CXX      ?= g++
CXXFLAGS := -O2 -std=c++17 -Wall -Wextra -Isrc
LDFLAGS  :=
EXE      :=

ifeq ($(OS),Windows_NT)
  # Bigger stack (256 MB) so deep recursion (DFS, Top-Down DP up to n=10000) does not crash.
  LDFLAGS += -Wl,--stack,268435456
  EXE := .exe
endif

RUNNER := bin/runner$(EXE)

SRC := src/common/loader.cpp \
       src/exhaustive/dfs_recursive.cpp src/exhaustive/dfs_iterative.cpp src/exhaustive/bfs.cpp \
       src/dp/dp_topdown.cpp src/dp/dp_bottomup.cpp \
       src/greedy/fractional.cpp \
       bench/dummy.cpp bench/runner.cpp

HDR := $(wildcard src/*.hpp src/common/*.hpp)

# bin/ is kept in git (bin/.gitkeep), so no mkdir is needed.
$(RUNNER): $(SRC) $(HDR)
	$(CXX) $(CXXFLAGS) $(SRC) -o $(RUNNER) $(LDFLAGS)

.PHONY: clean smoke
# One of the two lines fails harmlessly depending on the shell (the leading - ignores it).
clean:
	-rm -f $(RUNNER)
	-del /q bin\runner.exe

# Setup check: must print 5 instances and "dummy OK 5".
smoke: $(RUNNER)
	$(RUNNER) --algo dummy --n 10 --limit 5 --out results/smoke.csv
