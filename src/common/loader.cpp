// Owner: Ayoub. Reads instances_nXXXX.csv and items_nXXXX.csv.
#include "common/instance.hpp"

#include <cstdio>
#include <fstream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <unordered_map>

std::string size_folder(int n) {
    char buf[32];
    std::snprintf(buf, sizeof buf, "knapsack_n%04d", n);
    return buf;
}

static std::vector<std::string> split_csv(const std::string& line) {
    std::vector<std::string> out;
    std::string cell;
    std::stringstream ss(line);
    while (std::getline(ss, cell, ',')) {
        if (!cell.empty() && cell.back() == '\r') cell.pop_back();  // Windows line endings
        out.push_back(cell);
    }
    return out;
}

std::vector<Instance> load_instances(const std::string& data_dir, int n,
                                     int per_family, int limit) {
    const std::string folder = data_dir + "/" + size_folder(n);
    const std::string suffix = size_folder(n).substr(9);  // "n0010"
    const std::string inst_path = folder + "/instances_" + suffix + ".csv";
    const std::string item_path = folder + "/items_" + suffix + ".csv";

    std::ifstream fi(inst_path);
    if (!fi) throw std::runtime_error("cannot open " + inst_path +
                                      " (did you copy the dataset into data/?)");

    // 1) instances: instance_id,family,n,replicate,capacity
    std::vector<Instance> result;
    std::unordered_map<std::string, int> pos;  // instance id -> index in result
    std::map<std::string, int> taken_per_family;
    std::string line;
    std::getline(fi, line);  // header
    while (std::getline(fi, line)) {
        if (line.empty() || line == "\r") continue;
        auto c = split_csv(line);
        if (c.size() < 5) continue;
        if (per_family > 0 && taken_per_family[c[1]] >= per_family) continue;
        if (limit > 0 && (int)result.size() >= limit) break;
        Instance in;
        in.id = c[0];
        in.family = c[1];
        in.n = std::stoi(c[2]);
        in.W = std::stoll(c[4]);
        in.items.reserve(in.n);
        taken_per_family[in.family]++;
        pos[in.id] = (int)result.size();
        result.push_back(std::move(in));
    }

    // 2) items: instance_id,item_index,weight,profit (streamed: the n=10000 file has 10M rows)
    std::ifstream ft(item_path);
    if (!ft) throw std::runtime_error("cannot open " + item_path);
    std::getline(ft, line);  // header
    while (std::getline(ft, line)) {
        // fast path: only parse rows whose instance id we kept
        auto comma = line.find(',');
        if (comma == std::string::npos) continue;
        auto it = pos.find(line.substr(0, comma));
        if (it == pos.end()) continue;
        auto c = split_csv(line);
        if (c.size() < 4) continue;
        result[it->second].items.push_back(
            Item{std::stoi(c[1]), std::stoll(c[2]), std::stoll(c[3])});
    }

    for (const auto& in : result)
        if ((int)in.items.size() != in.n)
            throw std::runtime_error("instance " + in.id + " has " +
                                     std::to_string(in.items.size()) + " items, expected " +
                                     std::to_string(in.n));
    return result;
}
