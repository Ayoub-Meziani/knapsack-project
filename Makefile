# Build: `make` (Linux / WSL / macOS) or `mingw32-make` (Windows MinGW).
# Output: bin/runner (bin/runner.exe on Windows).
CXX      ?= g++
CXXFLAGS := -O2 -std=c++17 -Wall -Wextra -Isrc
LDFLAGS  :=

ifeq ($(OS),Windows_NT)
  # Bigger stack (256 MB) so deep recursion (DFS, Top-Down DP up to n=10000) does not crash.
  LDFLAGS += -Wl,--stack,268435456
  EXE := .exe
  MKDIR := if not exist bin mkdir bin
  RUN := bin\runner.exe
  RM := if exist bin rmdir /s /q bin
else
  EXE :=
  MKDIR := mkdir -p bin
  RUN := bin/runner
  RM := rm -rf bin
endif

SRC := src/common/loader.cpp \
       src/exhaustive/dfs_recursive.cpp src/exhaustive/dfs_iterative.cpp src/exhaustive/bfs.cpp \
       src/dp/dp_topdown.cpp src/dp/dp_bottomup.cpp \
       src/greedy/fractional.cpp \
       bench/dummy.cpp bench/runner.cpp

HDR := $(wildcard src/*.hpp src/common/*.hpp)

bin/runner$(EXE): $(SRC) $(HDR)
	$(MKDIR)
	$(CXX) $(CXXFLAGS) $(SRC) -o $@ $(LDFLAGS)

.PHONY: clean smoke
clean:
	$(RM)

# Setup check: must print 5 instances and "dummy OK 5".
smoke: bin/runner$(EXE)
	$(RUN) --algo dummy --n 10 --limit 5 --out results/smoke.csv
