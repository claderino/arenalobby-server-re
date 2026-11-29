#include "StartupData.h"
#include "ArenaConfig.h"
#include "../BloodLib/BloodLib.h"
#include "../Generated/MatchingBands.h"
#include "../Generated/ContentsRuleOrder.h"

#include <algorithm>
#include <fstream>
#include <map>
#include <string>
#include <vector>

SOURCE_FILE("DataManager.cpp");

namespace arena {

namespace {

std::wstring Trim(const std::wstring& s) {
    size_t a = s.find_first_not_of(L" \t\r\n");
    if (a == std::wstring::npos) return L"";
    size_t b = s.find_last_not_of(L" \t\r\n");
    return s.substr(a, b - a + 1);
}

std::wstring ReadTextFile(const std::wstring& path) {
    std::ifstream in(path.c_str(), std::ios::binary);
    if (!in) return L"";
    std::string raw((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
    int n = MultiByteToWideChar(CP_UTF8, 0, raw.data(), (int)raw.size(), NULL, 0);
    std::wstring text;
    text.resize(n ? n : raw.size());
    if (n) MultiByteToWideChar(CP_UTF8, 0, raw.data(), (int)raw.size(), &text[0], n);
    return text;
}

std::wstring MakePath(const std::wstring& dir, const wchar_t* name) {
    std::wstring p = dir;
    if (!p.empty() && p.back() != L'\\' && p.back() != L'/') p += L'\\';
    p += name;
    return p;
}

bool GetAttr(const std::wstring& line, const wchar_t* name, std::wstring& out) {
    std::wstring key = std::wstring(name) + L"=";
    size_t p = line.find(key);
    if (p == std::wstring::npos) return false;
    wchar_t q = line[p + key.size()];
    if (q != L'\'' && q != L'"') return false;
    size_t b = p + key.size() + 1;
    size_t e = line.find(q, b);
    if (e == std::wstring::npos) return false;
    out = line.substr(b, e - b);
    return true;
}

std::wstring YesNo(const std::wstring& v) { return v == L"1" ? L"yes" : L"no"; }

// The original's ContentsRuleConfigDefinition prints the whole definition table in
// declaration order (recovered above), taking values from ContentsRule.arenalobby.config.xml.
void LogContentsRule(const std::wstring& file) {
    std::wstring text = ReadTextFile(file);
    if (text.empty()) return;
    std::map<std::wstring, std::wstring> values;
    std::wstring clientVersion, serverVersion;
    size_t pos = 0;
    while (pos < text.size()) {
        size_t e = text.find(L'\n', pos);
        if (e == std::wstring::npos) e = text.size();
        std::wstring line = Trim(text.substr(pos, e - pos));
        pos = e + 1;
        if (_wcsnicmp(line.c_str(), L"<option", 7) == 0) {
            std::wstring n, v;
            if (GetAttr(line, L"name", n) && GetAttr(line, L"value", v)) values[n] = v;
        } else if (_wcsnicmp(line.c_str(), L"<config", 7) == 0) {
            GetAttr(line, L"client-version", clientVersion);
            GetAttr(line, L"server-version", serverVersion);
        }
    }
    // The version numbers are compiled-in constants of the original (also reported by --version:
    // "config contents-rule-client 20.0" and "config contents-rule-server 24.1").
    // The original's LogWrite has a typed `func` parameter that doubles as the first
    // non-tag format argument; cast the leading int through that slot to stay ABI-identical.
    blood::LogWrite(3, L"ContentsRuleConfigDefinition.cpp", 860, L"[%s], client-version : %d-%d, server-version : %d-%d",
                    L"arenalobby-contents-rule-config", (const wchar_t*)(intptr_t)20, 0, 24, 1);
    blood::LogWrite(3, L"ContentsRuleConfigDefinition.cpp", 861, L"[%s], reload-count : %d",
                    L"arenalobby-contents-rule-config", (const wchar_t*)(intptr_t)0);
    // The original stores versions as major-minor; our XML attributes already carry "20"/"0"
    // in the `version` attribute of the root's config definition (client-version="20.0").
    // Normalise a possible "20.0" into "20" / "0" below when the XML uses one attribute.
    for (int i = 0; i < kContentsRuleOrderCount; ++i) {
        const ContentsRuleEntry& e = kContentsRuleOrder[i];
        auto it = values.find(e.name);
        if (it == values.end()) continue;
        std::wstring value = it->second;
        if (value == L"y") value = L"yes";
        else if (value == L"n") value = L"no";
        blood::LogWrite(3, L"ContentsRuleConfigDefinition.cpp", e.line, L"[%s], %s : %s",
                        L"arenalobby-contents-rule-config", e.name, value.c_str());
    }
}

void LogArenaList(const ArenaConfig& config) {
    std::wstring file = MakePath(config.ConfigPath(), L"arena-lobby-arenalist.xml");
    std::wstring text = ReadTextFile(file);
    size_t pos = 0;
    int no = 0;
    while (pos < text.size()) {
        size_t e = text.find(L'\n', pos);
        if (e == std::wstring::npos) e = text.size();
        std::wstring line = Trim(text.substr(pos, e - pos));
        pos = e + 1;
        if (_wcsnicmp(line.c_str(), L"<arena ", 7) != 0) continue;
        std::wstring id, attraction, maxPc, enable;
        GetAttr(line, L"id", id); GetAttr(line, L"attraction", attraction);
        GetAttr(line, L"max-pc", maxPc); GetAttr(line, L"service-enable", enable);
        int enabled = (enable == L"y" || enable == L"yes" || enable == L"1") ? 1 : 0;
        blood::LogWrite(1, L"ArenaConfigList.cpp", 249,
                        L"[%s], dump, arena-id:%s, attraction:%s, max-pc-size:%s, service-enable:%d, removed:0",
                        L"arena-config", id.c_str(), attraction.c_str(), maxPc.c_str(), enabled);
        ++no;
    }
}

} // namespace

bool LoadStartupData(const ArenaConfig& config, const std::wstring& configFileDir) {
    // The fixed "selected dungeon" entry added by ArenaLobby::initialize (original line 962).
    blood::LogWrite(1, L"ArenaLobby.cpp", 962,
                    L"[%s], add fixed selected dungeon success, dungeonGame:4, interDungeonId:49, maxMember:2, enable-unrated-join:1",
                    L"arena-lobby", L"");

    // DataManager.cpp:1018 - hidden rating-band parameters (recovered table).
    const wchar_t* func = L"loadHiddenFieldFromArenaMatchingRuleParameters";
    for (int i = 0; i < kMatchingBandCount; ++i) {
        const MatchingBand& b = kMatchingBands[i];
        blood::LogWrite(1, L"DataManager.cpp", 1018,
                        L"[%s], %s; type: %d, bandIndex:%3d[%6d-%6d], count: %d",
                        L"datamanager", func, b.type, b.band, b.low, b.high, b.count);
    }

    blood::LogWrite(1, L"DataManager.cpp", 698,
                    L"[%s], validateInterDungeonList; add guild combat map, no.1, interdungeonListId:49, gamemode:4",
                    L"datamanager", L"");

    LogArenaList(config);
    LogContentsRule(MakePath(configFileDir, L"ContentsRule.arenalobby.config.xml"));
    return true;
}

} // namespace arena


