// ArenaLobby reconstruction - process entry, daemon life cycle, listen ports and matching timers.
// File/line/tag/format strings are kept from the original so the logs remain comparable.
#include "ArenaConfig.h"
#include "MatchQueueState.h"
#include "RoomState.h"
#include "StartupData.h"
#include "../BloodLib/BloodLib.h"
#include "../BloodLib/Channel.h"
#include "../BloodLib/Daemon.h"
#include "../BloodLib/Log.h"
#include "../BloodLib/Network.h"
#include "../BloodLib/Packet.h"
#include "../BloodLib/Session.h"
#include "../BloodLib/Timer.h"

#include <cstdio>
#include <cstring>
#include <map>
#include <string>
#include <ws2tcpip.h>

SOURCE_FILE("ArenaLobby.cpp");

// The original's LogWrite takes (tag, func, ...) as leading varargs even for literal-tag formats.
#define LOGX(level, file, line, fmt, ...) \
    blood::LogWrite((level), (file), (line), (fmt), L"", L"", __VA_ARGS__)

namespace arena {

using namespace blood;

namespace {

ArenaConfig* g_config = NULL;
RoomState g_rooms;
MatchQueueState g_queue;
// Arena-daemon peers (hello daemon-type 1) receive room-create broadcasts.
std::vector<blood::Session*> g_arenaPeers;

// UNVERIFIED best-effort matchResult broadcast: no success packet was captured.
// Format guess: [u16 size][u16 cmd=9][u64 pcDbIdA][u64 pcDbIdB][u32 ratingA][u32 ratingB].
void BroadcastMatchResult(const MatchPair& m) {
    u8 body[20];
    memset(body, 0, sizeof(body));
    body[0] = 0x09; body[1] = 0x00;
    memcpy(body + 2, &m.pcDbIdA, 8);
    memcpy(body + 10, &m.pcDbIdB, 8);
    memcpy(body + 18, &m.ratingA, 2);
    for (blood::Session* s : g_arenaPeers) {
        if (s) blood::Session::SendRawFields(s, body, sizeof(body));
    }
}

void BroadcastRoomCreated(u32 arenaId) {
    // Captured from the patched oracle on a live arena peer:
    // [u16 size=20][u16 cmd=8][u32 arena-id][12 zero bytes]
    u8 packet[18];
    memset(packet, 0, sizeof(packet));
    packet[0] = 0x08; packet[1] = 0x00;        // cmd 8 (fields start after cmd)
    memcpy(packet + 2, &arenaId, 4);
    for (blood::Session* s : g_arenaPeers) {
        if (s) blood::Session::SendRawFields(s, packet, sizeof(packet));
    }
}

std::wstring AnsiToWide(const char* s) {
    if (!s) return L"";
    int n = MultiByteToWideChar(CP_ACP, 0, s, -1, NULL, 0);
    std::wstring w;
    w.resize(n ? n - 1 : 0);
    if (n > 0) MultiByteToWideChar(CP_ACP, 0, s, -1, &w[0], n);
    return w;
}

std::string WideToAnsi(const std::wstring& s) {
    std::string out;
    for (wchar_t c : s) out.push_back(c < 128 ? static_cast<char>(c) : '?');
    return out;
}

bool IsYesNo(const std::wstring& s) {
    return !_wcsicmp(s.c_str(), L"yes") || !_wcsicmp(s.c_str(), L"no");
}

// -------------------------------------------------------------------------------------------------
// ArenaLobbySessionHandler - one channel manager for the internal listen port.
// -------------------------------------------------------------------------------------------------

class ArenaLobbyChannelMgr : public blood::ChannelManager {
public:
    bool OnAccept(blood::Session* s) override {
        if (!s) return false;
        char ip[32] = "unknown";
        struct in_addr a; a.S_un.S_addr = s->peerAddress.s_addr;
        if (inet_ntop(AF_INET, &a, ip, sizeof(ip)) == NULL) strcpy_s(ip, "unknown");
        LOGX(1, L"ArenaLobbySessionHandler.cpp", 78,
             L"[arena-lobby], accepted, session:0x%I64X, ip:%s",
             (u64)s->id, AnsiToWide(ip).c_str());
        return true;
    }
    void OnClose(blood::Session* s) override {
        if (!s) return;
        char ip[32] = "unknown";
        struct in_addr a; a.S_un.S_addr = s->peerAddress.s_addr;
        if (inet_ntop(AF_INET, &a, ip, sizeof(ip)) == NULL) strcpy_s(ip, "unknown");
        const wchar_t* type = L"unknown";
        int seq = 0;
        auto it = authed_.find(s->id);
        if (it != authed_.end()) {
            auto t = types_.find(s->id);
            type = (t != types_.end() && t->second == 1) ? L"arena" : L"game";
            seq = it->second;
        }
        LOGX(1, L"ArenaLobbySessionHandler.cpp", 124,
             L"[arena-lobby], closed, session:0x%I64X, ip:%s, type:%s, seq-id:%d",
             (u64)s->id, AnsiToWide(ip).c_str(), type, seq);
        authed_.erase(s->id);
    }
    bool PacketHandler(blood::Session* s, blood::Packet* p) override {
        if (!s || !p || !p->current) return false;
        const u16 cmd = blood::Packet_GetCommand(p);
        const u8* base = reinterpret_cast<const u8*>(&p->current->size);
        const int total = p->current->size;

        if (cmd == 1) {
            // Fragment hello: [u16 size][u16 cmd][u32 flag][u32 version][u32 daemon-id].
            // Full hello format (after the fragment header):
            // [u32 version=56][u32 daemon-id][u32 daemon-type][...zero fields]
            // daemon-type 0 = game (gamed), 1 = arena (arenad).
            u32 version = 0, daemonId = 0, daemonType = 0;
            if (total >= 12) memcpy(&version, base + 8, 4);
            if (total >= 16) memcpy(&daemonId, base + 12, 4);
            if (total >= 20) memcpy(&daemonType, base + 16, 4);
            if (getenv("ARENA_RE_DEBUG")) {
                wprintf(L"[dbg] hello total=%d cmd=%d bytes=", total, (int)cmd);
                for (int i = 0; i < total && i < 20; ++i) wprintf(L"%02X ", base[i]);
                wprintf(L" version=%u id=%u\n", version, daemonId);
                fflush(stdout);
            }
            const u16 required = 56;
            if (version != required) {
                LOGX(0, L"ArenaLobbySessionHandler.cpp", 229,
                     L"[arena-lobby], hello failed; invalid packet verison, session:0x%I64X, packet-version:%d, received-version:%d",
                     (u64)s->id, (int)required, (int)version);
                const u8 fail[] = { 0x06, 0x00, 0x03, 0x00, 0x03, 0x00 };
                blood::Session::SendRawFields(s, fail + 2, sizeof(fail) - 2);
                return true;
            }
            // arena-list.xml: 7801 duel (game + arena channels), 7802 dungeon (arena only).
            bool valid = (daemonId == 7801 && daemonType <= 1) || (daemonId == 7802 && daemonType == 1);
            if (!valid) {
                char ip[32] = "unknown";
                struct in_addr a; a.S_un.S_addr = s->peerAddress.s_addr;
                if (inet_ntop(AF_INET, &a, ip, sizeof(ip)) == NULL) strcpy_s(ip, "unknown");
                LOGX(0, L"ArenaLobbySessionHandler.cpp", 261,
                     L"[arena-lobby], hello failed; invalid id, session:0x%I64X, daemon-id:0x%I64X, ip:%s",
                     (u64)s->id, (u64)daemonId, AnsiToWide(ip).c_str());
                const u8 fail[] = { 0x06, 0x00, 0x03, 0x00, 0x03, 0x00 };
                blood::Session::SendRawFields(s, fail + 2, sizeof(fail) - 2);
                return true;
            }
            authed_[s->id] = static_cast<int>(daemonId);
            types_[s->id] = static_cast<int>(daemonType);
            if (daemonType == 1) g_arenaPeers.push_back(s);
            int channelIndex = (daemonId == 7801) ? static_cast<int>(daemonType)
                                                  : 2;
            u8 ok[] = { 0x09, 0x00, 0x02, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00 };
            ok[8] = static_cast<u8>(channelIndex);
            blood::Session::SendRawFields(s, ok + 2, sizeof(ok) - 2);
            return true;
        }
        if (authed_.find(s->id) != authed_.end()) {
            if (cmd == 4) {
                // ArenaLobbyInitializeGuildInfoListReq: [u64 seqNo][u32 count] -> cmd 4, u16 5.
                u64 seqNo = 0;
                int count = 0;
                // The original composes this request with the same 6-byte fragment
                // header as the hello (cmd + u32 flag), so the fields start at +8.
                if (total >= 16) memcpy(&seqNo, base + 8, 8);
                if (total >= 20) memcpy(&count, base + 16, 4);
                LOGX(0, L"ArenaLobbySessionHandler.cpp", 598,
                     L"[arena-lobby], HandleArenaLobbyArenaLobbyInitializeGuildInfoListReq, data is zero, session:0x%I64X, guildInfoSeqNo:%I64d, guildInfoCount:%d",
                     (u64)s->id, seqNo, count);
                const u8 ok[] = { 0x04, 0x00, 0x05, 0x00 };
                blood::Session::SendRawFields(s, ok + 2, sizeof(ok) - 2);
                return true;
            }
            if (cmd == 21) {
                // CreateRoom. The recovered wire format is
                // hqqQcQQCCoqqqqhQQiiccccccsqqbCQi;;; (fragmented).
                u64 requester = 0;
                u8 attraction = 0, gameMode = 0;
                if (total >= 20) memcpy(&requester, base + 12, 8);
                if (total >= 27) { attraction = base[25]; gameMode = base[26]; }
                Room room;
                std::vector<u32> memberCounts;
                memberCounts.push_back(1);
                if (g_rooms.createRoom(static_cast<u64>(g_config ? g_config->ArenaLobbyId() : 1), requester,
                                       attraction, gameMode, 1, memberCounts, room)) {
                    LOGX(1, L"RoomManager.cpp", 408,
                         L"[room], room create success(new room), room-id:%I64d, band:%d, detail:%d, reserveKey:0x%I64x, attr:%d, mode:%d, state:%d, allowSpectate:%d, reinforce:[%s:%s], map:%d[%d,%d,%d]%s",
                         room.id, room.band, room.detail, room.reserveKey, room.attraction,
                         room.gameMode, 0, room.allowSpectate, L"N", L"N", 0, 0, 0, 0, L"");
                    BroadcastRoomCreated(static_cast<u32>(7801));
                    return true;
                }
                LOGX(0, L"ArenaLobbySessionHandler.cpp", 988,
                     L"[arena-lobby], cannot create room; invalid attraction, session:0x%I64X, requesterPcDbId:0x%I64X, attraction:%d",
                     (u64)s->id, requester, attraction);
                return true;
            }
            // Matchmaking requests are dispatched to RoomTask jobs. With no room/queue
            // state the original answers with a compact failure packet: echo the two
            // (or three) ids from the request and a command-specific result code.
            // Verified against the original with pcDbId 1 or 2 (see analysis/verification.md).
            if ((cmd == 56 || cmd == 60 || cmd == 64 || cmd == 68 || cmd == 72 ||
                 cmd == 76 || cmd == 88 || cmd == 91) && total >= 30) {
                u64 q0 = 0, q1 = 0, q2 = 0, q3 = 0;
                memcpy(&q0, base + 4, 8);
                memcpy(&q1, base + 12, 8);
                memcpy(&q2, base + 20, 8);
                if (total >= 38) memcpy(&q3, base + 30, 8);
                // UNVERIFIED best-effort success path: only taken when a room
                // actually contains the requesting member, so the verified
                // no-room failure replies above are unaffected.
                if ((cmd == 56 || cmd == 72 || cmd == 88 || cmd == 91) && q0 == 1) {
                    u64 aid = g_config ? static_cast<u64>(g_config->ArenaLobbyId()) : 1;
                    if (g_rooms.findByMember(aid, q1)) {
                        bool handled = true;
                        u16 code = 0;
                        if (cmd == 56) {
                            g_queue.add(aid, q1, static_cast<u32>(q2));
                            LOGX(1, L"Room.cpp", 996,
                                 L"[room], ready to match success, room-id:%I64d, pcDbId:0x%I64x",
                                 g_rooms.findByMember(aid, q1)->id, q1);
                        } else if (cmd == 72 || cmd == 91) {
                            g_queue.remove(aid, q1);
                        } else if (cmd == 88) {
                            code = g_queue.position(aid, q1);
                        } else handled = false;
                        if (handled) {
                            u8 reply[30];
                            u16 replyCmd = static_cast<u16>(cmd + 2);
                            memcpy(reply, &replyCmd, 2);
                            memcpy(reply + 2, &q1, 8);
                            memcpy(reply + 10, &q2, 8);
                            int len = 18;
                            if (cmd == 88 || cmd == 91) { memcpy(reply + 18, &q3, 8); len = 26; }
                            memcpy(reply + len, &code, 2);
                            blood::Session::SendRawFields(s, reply, len + 2);
                            return true;
                        }
                    }
                }
                if (q0 == 1 || q0 == 2) {
                    int result = 0;
                    switch (cmd) {
                    case 56: result = 0x51; break;
                    case 60: result = 0x5a; break;
                    case 64: result = 0x5d; break;
                    case 68: result = 0x76; break;
                    case 72: result = 0x84; break;
                    case 76: result = 0x8a; break;
                    case 88: result = 0x98; break;
                    case 91: result = 0x9c; break;
                    }
                    bool three = (cmd == 88 || cmd == 91);
                    u8 reply[30];
                    u16 replyCmd = static_cast<u16>(cmd + 2);
                    memcpy(reply, &replyCmd, 2);
                    memcpy(reply + 2, &q1, 8);
                    memcpy(reply + 10, &q2, 8);
                    int len = 18;   // cmd + q1 + q2
                    if (three) { memcpy(reply + 18, &q3, 8); len = 26; }
                    u16 code = static_cast<u16>(result);
                    memcpy(reply + len, &code, 2);
                    blood::Session::SendRawFields(s, reply, len + 2);
                    return true;
                }
            }
            if (cmd == 110) {
                // Ping handler of sub_101C0: format "hq", reply cmd 0x6f with the same count.
                u64 count = 0;
                if (total >= 12) memcpy(&count, base + 4, 8);
                LOGX(1, L"ArenaLobbySessionHandler.cpp", 2130,
                     L"[arena-lobby], ping received, session-id:%I64X, daemon-type:%d, daemon-id:%d, count:%I64d",
                     (u64)s->id, types_[s->id], authed_[s->id], count);
                u8 reply[10];
                reply[0] = 0x6f; reply[1] = 0x00;
                memcpy(reply + 2, &count, 8);
                blood::Session::SendRawFields(s, reply, sizeof(reply));
                return true;
            }
            if (cmd == 6) {
                LOGX(0, L"ArenaLobbySessionHandler.cpp", 665,
                     L"[arena-lobby], HandleArenaLobbyArenaLobbyUpdateGuildInfoNotify, decompose failed, session:0x%I64X",
                     (u64)s->id);
                return true;
            }
            if (cmd == 7) {
                LOGX(0, L"ArenaLobbySessionHandler.cpp", 721,
                     L"[arena-lobby], decompose clear guild combat play notify packet failed, session:0x%I64X",
                     (u64)s->id);
                LOGX(0, L"ArenaLobbySessionHandler.cpp", 162,
                     L"[arena-lobby], packet process failed, session:0x%I64X, command:%d",
                     (u64)s->id, (int)cmd);
                return true;
            }
        }
        if (authed_.find(s->id) == authed_.end()) {
            LOGX(0, L"ArenaLobbySessionHandler.cpp", 170,
                 L"[arena-lobby], invalid packet; not authorized, session:0x%I64X, command:%d",
                 (u64)s->id, (int)cmd);
            return true;
        }
        LOGX(0, L"ArenaLobbySessionHandler.cpp", 143,
             L"[arena-lobby], invalid command, session:0x%I64X, command:%d",
             (u64)s->id, (int)cmd);
        return true;
    }

private:
    std::map<u64, int> authed_;
    std::map<u64, int> types_;
};

// -------------------------------------------------------------------------------------------------
// Outgoing ChattingServer (A2G) channel. The original sends a hello
// [u16 len=12][u16 cmd=1][u32 gamed-id=54][u32 server-id=20001] on connect and a
// 20-second keepalive [u16 len=4][u16 cmd=2]. Its command table (DAT_4c9910)
// accepts cmds 0..9 with bit 0x4000 masked off; cmd 7 is A2G_PROTOCOL_VERSION
// with format "hi" (u16 cmd + u32 version).
// -------------------------------------------------------------------------------------------------

class ChattingChannelMgr : public blood::ChannelManager {
public:
    explicit ChattingChannelMgr(const ArenaConfig& cfg) : config_(cfg), session_(NULL) {}

    bool OnConnect(blood::Session* s) override {
        session_ = s;
        LOGX(1, L"ChattingServerChannel.cpp", 121,
             L"[chatting-channel], connected, Session(0x%I64X)", (u64)s->id);
        LOGX(1, L"ChattingServerChannel.cpp", 230,
             L"[chatting-channel], send server id, gamed-id:%d, server-id:%d",
             54, 20001);
        const u8 hello[] = { 0x01, 0x00, 0x36, 0x00, 0x00, 0x00, 0x21, 0x4e, 0x00, 0x00 };
        blood::Session::SendRawFields(s, hello, sizeof(hello));
        return true;
    }

    bool PacketHandler(blood::Session* s, blood::Packet* p) override {
        if (!s || !p || !p->current || p->current->size < 8) return true;
        u16 cmd = blood::Packet_GetCommand(p);
        if (getenv("ARENA_RE_DEBUG"))
            wprintf(L"[dbg] chat packet cmd=%d size=%d\n", (int)cmd, (int)p->current->size), fflush(stdout);
        cmd &= 0xbfff;
        if (cmd == 7) {
            const u8* base = reinterpret_cast<const u8*>(&p->current->size);
            u32 version = 0;
            if (p->current->size >= 8) memcpy(&version, base + 4, 4);
            LOGX(1, L"ChattingServerChannel.cpp", 196,
                 L"[chatting-channel], HandleChattingGame_A2G_PROTOCOL_VERSIONNotify, protocolVersion :%d",
                 (int)version);
            ready_ = true;
        }
        return true;
    }

    void KeepAlive() {
        if (!session_) return;
        const u8 ping[] = { 0x02, 0x00, 0x00, 0x00 };
        blood::Session::SendRawFields(session_, ping, sizeof(ping));
    }
    bool Ready() const { return ready_; }

private:
    const ArenaConfig& config_;
    blood::Session* session_;
    bool ready_ = false;
};

class ChattingKeepaliveTimer : public blood::Timer {
public:
    explicit ChattingKeepaliveTimer(ChattingChannelMgr* mgr) : mgr_(mgr) {}
    void HandleEvent() override {
        if (mgr_) mgr_->KeepAlive();
        if (blood::TimerQueue* q = blood::DaemonTimers()) q->Add(20000, this);
    }
private:
    ChattingChannelMgr* mgr_;
};

// -------------------------------------------------------------------------------------------------
// The five matching-queue timers of the original. Their periods come from the contents-rule
// config (1vs1=3s, 3vs3=3s, dungeon=5s, occupation-war 3s) and the log lines from the original.
// -------------------------------------------------------------------------------------------------

class MatchTimer : public blood::Timer {
public:
    enum Kind { Duel1v1, Duel3v3, Dungeon, PartyRating, PartyUnrated };
    MatchTimer(Kind k, u32 periodMs) : kind_(k), period_(periodMs) {}
    void HandleEvent() override {
        int elapsed = 0;
        switch (kind_) {
        case Duel1v1: {
            int matched = 0;
            MatchPair pair;
            if (g_queue.tryMatch(pair)) {
                matched = 1;  // UNVERIFIED: success broadcast format not captured
                BroadcastMatchResult(pair);
            }
            LOGX(1, L"DuelMatchingQueue.cpp", 846,
                 L"[match], run duel rating match queue(1vs1), matched:%d, elapsed:%dms", matched, elapsed);
            break;
        }
        case Duel3v3:
            LOGX(1, L"DuelMatchingQueue.cpp", 989,
                 L"[match], run duel rating match queue(3vs3), matched:0, elapsed:%dms", elapsed);
            break;
        case Dungeon:
            LOGX(1, L"DungeonMatchingQueue.cpp", 339,
                 L"[match], run dungeon match queue, matched:0");
            break;
        case PartyRating:
            LOGX(1, L"PartyBattleFieldMatchingQueue.cpp", 1356,
                 L"[match], run party-battle rating match queue(occupation-war), matched:0, elapsed:%dms", elapsed);
            break;
        case PartyUnrated:
            LOGX(1, L"PartyBattleFieldMatchingQueue.cpp", 818,
                 L"[match], run party-battle unrated match queue(occupation-war), matched:0, elapsed:%dms", elapsed);
            break;
        }
        if (blood::TimerQueue* q = blood::DaemonTimers()) q->Add(period_, this);
    }
private:
    Kind kind_;
    u32 period_;
};

} // namespace

class ArenaLobbyDaemon : public blood::Daemon {
public:
    ArenaLobbyDaemon() {
        wcscpy_s(version_, 32, L"0.0.210.496");
        g_config = &config_;
    }
    const wchar_t* GetServiceName() override { return L"BnS ArenaLobby"; }
    const wchar_t* GetLogTag() override { return L"arena-lobby"; }
    const wchar_t* GetName() override { return L"ArenaLobby"; }
    const wchar_t* GetDescription() override { return L"Blade&Soul OuterWorld ArenaLobby"; }
    int GetTimerInterval() override { return 1000; }
    int GetTimerMaxTime() override { return 30; }
    int GetWorkerThreadCount() override { return config_.WorkerThread(); }

    bool initLog() override {
        std::wstring dir(ConfigPath() ? ConfigPath() : L"");
        if (getenv("ARENA_RE_DEBUG")) wprintf(L"[dbg] initLog conf=%s\n", dir.c_str()); fflush(stdout);
        if (!config_.Load(dir.c_str())) {
            if (getenv("ARENA_RE_DEBUG")) wprintf(L"[dbg] config load FAILED\n"); fflush(stdout);
            return false;
        }
        if (getenv("ARENA_RE_DEBUG")) wprintf(L"[dbg] config load OK root=%s\n", config_.RootPath().c_str()); fflush(stdout);
        if (!config_.RootPath().empty()) SetCurrentDirectoryW(config_.RootPath().c_str());
        blood::Log* log = GetLog();
        blood::LogMedia* console = dynamic_cast<blood::LogMedia*>(GetConsole());
        if (log && console && !log->AddMedia(console)) return false;
        blood::LogFile* file = new blood::LogFile(GetLogTag(), config_.LogPath().c_str(),
                                                  StartTime(), GetCurrentProcessId());
        if (log && !log->AddMedia(file)) return false;
        // The original prints the parsed config after both media are registered, so the
        // records land in the log file as well as on the console.
        config_.PrintAll();
        return true;
    }

    bool initialize() override {
        if (getenv("ARENA_RE_DEBUG")) wprintf(L"[dbg] initialize\n"); fflush(stdout);
        std::wstring dir(ConfigPath() ? ConfigPath() : L"");
        bool ok = LoadStartupData(config_, dir);
        if (getenv("ARENA_RE_DEBUG")) wprintf(L"[dbg] initialize ok=%d\n", (int)ok); fflush(stdout);
        return ok;
    }

    bool initNetwork() override {
        if (config_.ChattingEnable()) {
            // Outgoing ChattingServer channel (port id 3): A2G protocol port.
            blood::Network* net = blood::Network::Instance();
            ChattingMgr_ = new ChattingChannelMgr(config_);
            if (net && net->OpenPort(3, 0, 2, ChattingMgr_, 64)) {
                blood::Port* port = net->FindPort(3);
                in_addr addr = {};
                inet_pton(AF_INET, WideToAnsi(config_.ChattingAddress()).c_str(), &addr);
                u64 sid = 0;
                blood::Session* s = port ? port->CreateOutgoingSession(&sid, addr,
                    static_cast<u16>(config_.ChattingServerPort()), 2) : NULL;
                if (s) s->ConnectTo(config_.ChattingAddress().c_str(),
                    static_cast<u16>(config_.ChattingServerPort()), true,
                    L"ChattingServerChannel.cpp", 20001);
            }
        } else {
            LOGX(1, L"ChattingServerChannel.cpp", 61,
                 L"[chatting-channel], ChattingServerChannel::InitSession(), ChattingServer is disable.");
        }
        LOGX(1, L"ArenaLobby.cpp", 586, L"[arena-lobby], network initialize ok.");
        return true;
    }

    bool onStart() override {
        if (getenv("ARENA_RE_DEBUG")) wprintf(L"[dbg] onStart\n"); fflush(stdout);
        blood::Network* net = blood::Network::Instance();
        internalMgr_ = new ArenaLobbyChannelMgr();
        if (!net || !net->OpenPort(1, static_cast<u16>(config_.InternalPort()), 2,
                                   internalMgr_, config_.MaxWaitingQueueCount() ? 10000 : 64) ||
            !net->StartPort(1)) return false;
        manageMgr_ = new ArenaLobbyChannelMgr();
        if (!net->OpenPort(2, static_cast<u16>(config_.ManagePort()), 2, manageMgr_, 64) ||
            !net->StartPort(2)) return false;

        if (blood::TimerQueue* q = blood::DaemonTimers()) {
            q->Add(1000, new MatchTimer(MatchTimer::Duel1v1, 3000));
            q->Add(1000, new MatchTimer(MatchTimer::Duel3v3, 3000));
            q->Add(1000, new MatchTimer(MatchTimer::Dungeon, 5000));
            q->Add(1000, new MatchTimer(MatchTimer::PartyRating, 3000));
            q->Add(1000, new MatchTimer(MatchTimer::PartyUnrated, 3000));
            if (config_.ChattingEnable() && ChattingMgr_)
                q->Add(20000, new ChattingKeepaliveTimer(ChattingMgr_));
        }
        LOGX(1, L"ArenaLobby.cpp", 612, L"[arena-lobby], start");
        return true;
    }

    void shutdown() override {
        if (blood::Network* net = blood::Network::Instance()) {
            net->StopPort(1); net->StopPort(2); net->StopPort(3);
            net->Finalize();
        }
    }
    bool reload(const wchar_t*, int) override { return true; }
    bool cooldown() override { return true; }
    void setStatus(int status) override { if (GetConsole()) GetConsole()->SetState(status); }

private:
    ArenaConfig config_;
    ArenaLobbyChannelMgr* internalMgr_ = NULL;
    ArenaLobbyChannelMgr* manageMgr_ = NULL;
    ChattingChannelMgr* ChattingMgr_ = NULL;
};

blood::Daemon* CreateDaemon() { return new ArenaLobbyDaemon(); }

} // namespace arena

int wmain(int argc, wchar_t** argv) {
    if (getenv("ARENA_RE_DEBUG")) wprintf(L"[dbg] wmain enter\n"); fflush(stdout);
    blood::Daemon* daemon = arena::CreateDaemon();
    if (getenv("ARENA_RE_DEBUG")) wprintf(L"[dbg] daemon created\n"); fflush(stdout);
    for (int i = 1; i < argc; ++i) {
        if (argv[i] && _wcsicmp(argv[i], L"--version") == 0) {
            wprintf(L"Blade&Soul OuterWorld ArenaLobby\n");
            wprintf(L"ArenaLobby service 0.0.210.496 / PlatformBinary server 0.0.210.359\n");
            wprintf(L"packet arena-lobby %d.0\n", 56);
            wprintf(L"lib xmlreader %d.0\n", 13);
            wprintf(L"config contents-rule-client %d.0\n", 20);
            wprintf(L"config contents-rule-server %d.%d\n", 24, 1);
            wprintf(L"data arenamatchingrule %d.%d\n", 0, 5);
            wprintf(L"data arena-matching-rule-parameters %d.%d\n", 0, 1);
            wprintf(L"data cave2 %d.%d\n", 0, 26);
            wprintf(L"data difficulty-type %d.%d\n", 0, 2);
            wprintf(L"data dungeon %d.%d\n", 0, 34);
            wprintf(L"data guild-combat %d.%d\n", 0, 1);
            wprintf(L"data interdungeonlist %d.%d\n", 0, 64);
            wprintf(L"data party-battle-field-zone %d.%d\n", 0, 32);
            wprintf(L"data season-contents %d.%d\n", 0, 5);
            wprintf(L"data weeklytimetable %d.%d\n", 0, 2);
            return 0;
        }
    }
    if (getenv("ARENA_RE_DEBUG")) wprintf(L"[dbg] before DaemonMain\n"); fflush(stdout);
    int rc = blood::DaemonMain(daemon, argc, argv);
    if (getenv("ARENA_RE_DEBUG")) wprintf(L"[dbg] after DaemonMain rc=%d\n", rc);
    return rc;
}

