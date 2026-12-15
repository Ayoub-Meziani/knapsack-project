// Owner: Ayoub. Runs algorithms on dataset instances and writes one CSV row per (algorithm, instance).
//
// Examples:
//   bin/runner --algo dummy --n 10 --limit 5
//   bin/runner --algo dfs_recursive,dp_bottomup --n 10,20 --per-family 10 --reps 5
//   bin/runner --algo all01 --n 10 --out results/check_n10.csv
//
// Options (defaults in brackets):
//   --algo        comma list of names, or: all01 (5 x 0/1), greedy (3), all (8)   [dummy]
//   --n           comma list of sizes: 10,20,30,50,75,100,...,10000                [10]
//   --per-family  keep the first k instances of each of the 10 families (0 = all)  [0]
//   --limit       keep at most k instances in total (0 = all)                      [0]
//   --reps        runs per (algorithm, instance); time = average of OK runs        [1]
//   --timeout     seconds per run                                                  [10]
//   --mem-mb      memory budget per run, in MB                                     [2048]
//   --data        dataset folder                                                   [data]
//   --out         CSV file, appended; header written if new                        [results/out.csv]
#include <algorithm>
#include <cstdio>
#include <fstream>
#include <functional>
#include <iomanip>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <vector>

#include "algorithms.hpp"
#include "common/timer.hpp"
#include "common/verify.hpp"

struct Algo {
    std::string name;
    std::function<Result(const Instance&, const Limits&)> fn;
    bool fractional;
};

static const std::vector<Algo> ALL = {
    {"dfs_recursive", dfs_recursive, false}, {"dfs_iterative", dfs_iterative, false},
    {"bfs", bfs, false},                     {"dp_topdown", dp_topdown, false},
    {"dp_bottomup", dp_bottomup, false},     {"greedy_value", greedy_value, true},
    {"greedy_weight", greedy_weight, true},  {"greedy_ratio", greedy_ratio, true},
    {"dummy", dummy, false},
};

static std::vector<std::string> split(const std::string& s, char sep) {
    std::vector<std::string> out;
    std::string x;
    std::stringstream ss(s);
    while (std::getline(ss, x, sep))
        if (!x.empty()) out.push_back(x);
    return out;
}

static std::vector<Algo> pick(const std::string& spec) {
    std::vector<std::string> names;
    for (const auto& s : split(spec, ',')) {
        if (s == "all01") names.insert(names.end(), {"dfs_recursive", "dfs_iterative", "bfs", "dp_topdown", "dp_bottomup"});
        else if (s == "greedy") names.insert(names.end(), {"greedy_value", "greedy_weight", "greedy_ratio"});
        else if (s == "all") names.insert(names.end(), {"dfs_recursive", "dfs_iterative", "bfs", "dp_topdown", "dp_bottomup", "greedy_value", "greedy_weight", "greedy_ratio"});
        else names.push_back(s);
    }
    std::vector<Algo> out;
    for (const auto& nm : names) {
        auto it = std::find_if(ALL.begin(), ALL.end(), [&](const Algo& a) { return a.name == nm; });
        if (it == ALL.end()) { std::cerr << "unknown algorithm: " << nm << "\n"; std::exit(1); }
        out.push_back(*it);
    }
    return out;
}

// Prints a value: whole numbers without decimals (3310), others with 6 decimals (3502.038168).
// Uses streams, not printf("%lld"), which old MinGW runtimes print wrongly.
static std::string num(double x) {
    if (x == (double)(long long)x) return std::to_string((long long)x);
    std::ostringstream o;
    o << std::fixed << std::setprecision(6) << x;
    return o.str();
}

static std::string chosen_str(const Result& r) {
    std::ostringstream o;
    for (size_t k = 0; k < r.chosen.size(); ++k) {
        if (k) o << ';';
        o << r.chosen[k];
        if (!r.fraction.empty()) o << ':' << r.fraction[k];
    }
    return o.str();
}

int main(int argc, char** argv) {
    std::map<std::string, std::string> opt = {
        {"algo", "dummy"}, {"n", "10"}, {"per-family", "0"}, {"limit", "0"}, {"reps", "1"},
        {"timeout", "10"}, {"mem-mb", "2048"}, {"data", "data"}, {"out", "results/out.csv"}};
    for (int i = 1; i + 1 < argc; i += 2) {
        std::string k = argv[i];
        if (k.rfind("--", 0) != 0 || !opt.count(k.substr(2))) { std::cerr << "unknown option " << k << "\n"; return 1; }
        opt[k.substr(2)] = argv[i + 1];
    }
    const auto algos = pick(opt["algo"]);
    const int per_family = std::stoi(opt["per-family"]), limit = std::stoi(opt["limit"]);
    const int reps = std::max(1, std::stoi(opt["reps"]));
    const double timeout = std::stod(opt["timeout"]);
    const long long mem_mb = std::stoll(opt["mem-mb"]);

    bool new_file = true;
    { std::ifstream t(opt["out"]); new_file = !t || t.peek() == std::ifstream::traits_type::eof(); }
    std::ofstream out(opt["out"], std::ios::app);
    if (!out) { std::cerr << "cannot write " << opt["out"] << " (does the folder exist?)\n"; return 1; }
    if (new_file) out << "algorithm,instance_id,family,n,W,value,time_ms,peak_bytes,status,valid,agrees,chosen\n";

    for (const auto& ns : split(opt["n"], ',')) {
        const int n = std::stoi(ns);
        std::vector<Instance> insts;
        try { insts = load_instances(opt["data"], n, per_family, limit); }
        catch (const std::exception& e) { std::cerr << "error: " << e.what() << "\n"; return 1; }
        std::cout << "n=" << n << ": " << insts.size() << " instances\n";

        struct Stat { int ok = 0, timeout = 0, memout = 0, todo = 0, invalid = 0, mismatch = 0; double ms = 0; };
        std::map<std::string, Stat> stats;

        for (const auto& in : insts) {
            std::vector<Result> res(algos.size());
            for (size_t a = 0; a < algos.size(); ++a) {
                double total = 0;
                int done = 0;
                for (int rep = 0; rep < reps; ++rep) {
                    Limits lim = make_limits(timeout, mem_mb);
                    Timer t;
                    Result r = algos[a].fn(in, lim);
                    r.ms = t.ms();
                    if (rep == 0) res[a] = r;
                    if (r.status != "OK") break;  // no point repeating a timeout
                    total += r.ms;
                    ++done;
                }
                if (done) res[a].ms = total / done;
            }
            // Agreement check: every OK 0/1 result must match the reference value
            // (dp_bottomup if it ran OK, otherwise the first OK 0/1 algorithm).
            double ref = -1;
            for (size_t a = 0; a < algos.size(); ++a)
                if (algos[a].name == "dp_bottomup" && res[a].status == "OK") ref = res[a].value;
            for (size_t a = 0; a < algos.size() && ref < 0; ++a)
                if (!algos[a].fractional && algos[a].name != "dummy" && res[a].status == "OK") ref = res[a].value;

            for (size_t a = 0; a < algos.size(); ++a) {
                const Result& r = res[a];
                Stat& s = stats[algos[a].name];
                std::string why = verify(in, r, algos[a].fractional);
                std::string valid = r.status != "OK" ? "-" : (why.empty() ? "yes" : why);
                std::string agrees = "-";
                if (r.status == "OK" && !algos[a].fractional && algos[a].name != "dummy" && ref >= 0) {
                    agrees = r.value == ref ? "yes" : "no";
                    if (agrees == "no") {
                        ++s.mismatch;
                        std::cerr << "MISMATCH " << algos[a].name << " on " << in.id << ": " << r.value << " vs " << ref << "\n";
                    }
                }
                if (!why.empty()) { ++s.invalid; std::cerr << "INVALID " << algos[a].name << " on " << in.id << ": " << why << "\n"; }
                if (r.status == "OK") { ++s.ok; s.ms += r.ms; }
                else if (r.status == "TIMEOUT") ++s.timeout;
                else if (r.status == "MEMOUT") ++s.memout;
                else ++s.todo;

                char ms[32] = "";
                if (r.status == "OK") std::snprintf(ms, sizeof ms, "%.4f", r.ms);  // never estimate a timeout
                out << algos[a].name << ',' << in.id << ',' << in.family << ',' << in.n << ',' << in.W << ','
                    << (r.status == "OK" ? num(r.value) : "") << ',' << ms << ','
                    << (r.status == "OK" ? std::to_string(r.peak_bytes) : "") << ',' << r.status << ','
                    << valid << ',' << agrees << ',' << (r.status == "OK" ? chosen_str(r) : "") << '\n';
            }
        }
        for (const auto& a : algos) {
            const Stat& s = stats[a.name];
            std::printf("  %-14s OK %4d  TIMEOUT %4d  MEMOUT %4d  TODO %4d  invalid %d  mismatch %d  mean %.3f ms\n",
                        a.name.c_str(), s.ok, s.timeout, s.memout, s.todo, s.invalid, s.mismatch,
                        s.ok ? s.ms / s.ok : 0.0);
        }
    }
    std::cout << "rows appended to " << opt["out"] << "\n";
    return 0;
}
