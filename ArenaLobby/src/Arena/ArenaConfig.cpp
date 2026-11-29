#include "ArenaConfig.h"
#include "../BloodLib/BloodLib.h"

#include <algorithm>
#include <cstdio>
#include <fstream>
#include <string>

SOURCE_FILE("DaemonConfig.cpp");

namespace arena {

ArenaConfig::ArenaConfig() {}

namespace {
std::wstring Trim(const std::wstring& s) {
    size_t a = s.find_first_not_of(L" \t\r\n");
    if (a == std::wstring::npos) return L"";
    size_t b = s.find_last_not_of(L" \t\r\n");
    return s.substr(a, b - a + 1);
}

void Unescape(std::wstring& s) {
    std::wstring out;
    for (size_t i = 0; i < s.size(); ++i) {
        if (s[i] == L'&' && i + 4 < s.size() && s[i + 1] == L'a' && s[i + 2] == L'm' &&
            s[i + 3] == L'p' && s[i + 4] == L';') { out.push_back(L'&'); i += 4; }
        else out.push_back(s[i]);
    }
    s = out;
}
} // namespace

bool ArenaConfig::ToBool(const std::wstring& s) {
    return !_wcsicmp(s.c_str(), L"yes") || !_wcsicmp(s.c_str(), L"true") ||
           !_wcsicmp(s.c_str(), L"y") || s == L"1";
}

int ArenaConfig::LineFor(const std::wstring& name, const std::wstring& value) {
    // Verified against the ORIGINAL's production startup log: address options for the
    // chatting server use DaemonConfig.cpp:148, yes/no options use :144, all other
    // options use :141 or :156 depending on their packed type.
    if (name == L"chatting-server-address" || name == L"chatting-server-client-address") return 148;
    bool yesNo = !_wcsicmp(value.c_str(), L"yes") || !_wcsicmp(value.c_str(), L"no") ||
                 !_wcsicmp(value.c_str(), L"true") || !_wcsicmp(value.c_str(), L"false");
    if (yesNo) return 144;
    if (name == L"root-path" || name == L"log-path" || name == L"data-path" ||
        name == L"config-path" || name == L"alert-send-address") return 156;
    return 141;
}

bool ArenaConfig::Load(const wchar_t* configPathOrFile) {
    std::wstring file;
    if (configPathOrFile && *configPathOrFile) {
        std::wstring p(configPathOrFile);
        size_t n = p.size();
        if (n >= 4 && _wcsicmp(p.c_str() + n - 4, L".xml") == 0) file = p;
        else {
            file = p;
            if (!file.empty() && file.back() != L'\\' && file.back() != L'/') file += L'\\';
            file += L"arena-lobby.config.xml";
        }
    } else {
        file = L"arena-lobby.config.xml";
    }
    cachedFile_ = file;
    std::ifstream in(file.c_str(), std::ios::binary);
    if (!in) return false;

    std::string raw((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
    // Convert UTF-8 to wide (the production config is ASCII plus a few Korean comments).
    int n = MultiByteToWideChar(CP_UTF8, 0, raw.data(), (int)raw.size(), NULL, 0);
    std::wstring text;
    text.resize(n ? n : raw.size());
    if (n) MultiByteToWideChar(CP_UTF8, 0, raw.data(), (int)raw.size(), &text[0], n);

    options_.clear();
    size_t pos = 0;
    while (pos < text.size()) {
        size_t e = text.find(L'\n', pos);
        if (e == std::wstring::npos) e = text.size();
        std::wstring line = Trim(text.substr(pos, e - pos));
        pos = e + 1;
        if (line.empty()) continue;

        if (line.compare(0, 4, L"<!--") == 0) {
            size_t a = line.find(L"====");
            size_t b = line.rfind(L"====");
            if (a != std::wstring::npos && b != std::wstring::npos && b > a) {
                std::wstring title = Trim(line.substr(a + 4, b - a - 4));
                options_.push_back({L"", title, 132});
            }
            continue;
        }
        if (_wcsnicmp(line.c_str(), L"<option", 7) != 0) continue;
        size_t np = line.find(L"name=");
        size_t vp = line.find(L"value=");
        if (np == std::wstring::npos || vp == std::wstring::npos) continue;
        wchar_t q1 = line[np + 5], q2 = line[vp + 6];
        size_t nb = np + 6, ne = line.find(q1, nb);
        size_t vb = vp + 7, ve = line.find(q2, vb);
        if (ne == std::wstring::npos || ve == std::wstring::npos) continue;
        std::wstring name = Trim(line.substr(nb, ne - nb));
        std::wstring value = Trim(line.substr(vb, ve - vb));
        Unescape(value);
        options_.push_back({name, value, LineFor(name, value)});
    }

    std::wstring tmp;
    if (Get(L"root-path", tmp)) root_ = tmp;
    if (Get(L"log-path", tmp)) log_ = tmp;
    if (Get(L"data-path", tmp)) data_ = tmp;
    if (Get(L"config-path", tmp)) config_ = tmp;
    if (Get(L"alert-send-address", tmp)) alert_ = tmp;
    if (Get(L"chatting-server-address", tmp)) chattingAddress_ = tmp;
    if (Get(L"chatting-server-client-address", tmp)) chattingClientAddress_ = tmp;
    if (Get(L"internal-port", tmp)) internalPort_ = ToInt(tmp);
    if (Get(L"manage-port", tmp)) managePort_ = ToInt(tmp);
    if (Get(L"arena-lobby-id", tmp)) arenaLobbyId_ = ToInt(tmp);
    if (Get(L"worker-thread", tmp)) workerThread_ = ToInt(tmp);
    if (Get(L"dump-type", tmp)) dumpType_ = ToInt(tmp);
    if (Get(L"chatting-server-port", tmp)) chattingServerPort_ = ToInt(tmp);
    if (Get(L"chatting-server-client-port", tmp)) chattingClientPort_ = ToInt(tmp);
    if (Get(L"chatting-server-bns-game-id", tmp)) chattingGameId_ = ToInt(tmp);
    if (Get(L"chatting-server-enable", tmp)) chattingEnable_ = ToBool(tmp);
    if (Get(L"ping-enable", tmp)) pingEnable_ = ToBool(tmp);
    if (Get(L"disconnect-when-ping-timeout", tmp)) disconnectOnPingTimeout_ = ToBool(tmp);
    if (Get(L"duel-provide-arenalobby-enemy-info", tmp)) duelEnemy_ = ToBool(tmp);
    if (Get(L"partybattle-provide-arenalobby-enemy-info", tmp)) partyEnemy_ = ToBool(tmp);
    if (Get(L"max-waiting-queue-count", tmp)) maxWaiting_ = ToInt(tmp);
    if (Get(L"max-arena-reserve-sec", tmp)) maxArenaReserve_ = ToInt(tmp);
    if (Get(L"max-duel-arena-reserve-sec", tmp)) maxDuelReserve_ = ToInt(tmp);
    if (Get(L"max-wait-for-cancel-match-sec", tmp)) maxCancel_ = ToInt(tmp);
    if (Get(L"max-arena-disconnected-reserve-sec", tmp)) maxDisconnected_ = ToInt(tmp);
    if (Get(L"max-arena-room", tmp)) maxRoom_ = ToInt(tmp);
    if (Get(L"max-arena-pc", tmp)) maxPc_ = ToInt(tmp);
    return true;
}

bool ArenaConfig::Get(const wchar_t* name, std::wstring& out) const {
    for (const Option& o : options_) {
        if (!o.name.empty() && _wcsicmp(o.name.c_str(), name) == 0) { out = o.value; return true; }
    }
    return false;
}

void ArenaConfig::PrintAll() const {
    for (const Option& o : options_) {
        // These two options exist in the XML but are not part of the original's
        // DaemonConfig definition table, so the original never prints them.
        if (o.name == L"chatting-server-signature" || o.name == L"chatting-server-keymaterial") continue;
        if (o.name.empty()) {
            LOG(1, 132, L"[%s], ==== %s ====", L"config", o.value.c_str());
        } else if (o.line == 144 || o.line == 141) {
            LOG(1, o.line, L"[%s], %s : %s", L"config", o.name.c_str(), o.value.c_str());
        } else {
            LOG(1, o.line, L"[%s], %s : %s", L"config", o.name.c_str(), o.value.c_str());
        }
    }
}

} // namespace arena
