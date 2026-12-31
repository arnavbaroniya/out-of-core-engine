#pragma once
#include <charconv>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <string>
#include <string_view>
#include <system_error>

enum class Level : uint8_t{
    INFO,
    WARN,
    ERROR,
};

struct Record {
    int64_t timestamp = 0;
    int64_t latency_ms = 0;
    int64_t bytes = 0;
    int32_t status = 0;
    char service[16]{}; // max 15 chars and \0
    uint8_t service_len = 0;
    Level level = Level::INFO;

    std::string_view service_view() const {
        return std::string_view(service, service_len);
    }
};

// inline for no linker errors
inline bool parse_level(std::string_view s, Level& out){
    if (s == "INFO")  { out = Level::INFO;  return true; }
    if (s == "WARN")  { out = Level::WARN;  return true; }
    if (s == "ERROR") { out = Level::ERROR; return true; }
    return false;
}

inline std::string_view level_to_string(Level level){
    switch (level) {
        case Level::INFO: return "INFO";
        case Level::WARN: return "WARN";
        case Level::ERROR: return "ERROR";
    }
    return "UNKNOWN";
}

// parses a pos integer via from_chars
template <typename T>
inline bool parse_int(std::string_view s, T& out) {
    if (s.empty()) return false;

    T val{};
    const char* begin = s.data();
    const char* end = begin + s.size();
    auto [ptr, ec] = std::from_chars(begin, end, val);

    // ptr != end catches trailing shit like "200abc"
    if (ec != std::errc{} || ptr != end || val < 0) return false;

    out = val;
    return true;
}

inline bool parse_record(std::string_view line, Record& out) {
    // strip \r at the end of line
    if (!line.empty() && line.back() == '\r') {
        line.remove_suffix(1);
    }

    std::string_view cols[6];
    for (int i = 0; i < 5; ++i) {
        std::size_t comma = line.find(',');
        if (comma == std::string_view::npos) return false; // fewer than 6 cols
        cols[i] = line.substr(0, comma);
        line.remove_prefix(comma + 1);
    }

    if (line.find(',') != std::string_view::npos) return false; // extra cols
    cols[5] = line;

    // leave 1 byte for the null terminator
    if (cols[1].empty() || cols[1].size() >= sizeof(Record::service)) {
        return false;
    }

    // parse into a temp struct so out stays untouched if a later column fails
    Record r{};
    if (!parse_int(cols[0], r.timestamp)) return false;
    if (!parse_level(cols[2], r.level)) return false;
    if (!parse_int(cols[3], r.status)) return false;
    if (!parse_int(cols[4], r.latency_ms)) return false;
    if (!parse_int(cols[5], r.bytes)) return false;

    std::memcpy(r.service, cols[1].data(), cols[1].size());
    r.service[cols[1].size()] = '\0';
    r.service_len = static_cast<uint8_t>(cols[1].size());

    out = r;
    return true;
}

// formats an int straight into out, also 32 bytes is plenty
// since int64_t is at most 20 chars including a - sign
inline void append_int(std::string& out, int64_t val) {
    char buf[32];
    auto [ptr, ec] = std::to_chars(buf, buf + sizeof(buf), val);
    if (ec == std::errc{}) {
        out.append(buf, static_cast<std::size_t>(ptr - buf));
    }
}

inline void append_csv_line(const Record& r, std::string& out) {
    append_int(out, r.timestamp);
    out.push_back(',');
    out.append(r.service, r.service_len);
    out.push_back(',');
    out.append(level_to_string(r.level));
    out.push_back(',');
    append_int(out, r.status);
    out.push_back(',');
    append_int(out, r.latency_ms);
    out.push_back(',');
    append_int(out, r.bytes);
    out.push_back('\n');
}
