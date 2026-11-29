// ArenaLobby configuration - reconstructed option set of arena-lobby.config.xml.
// The original loads this through XmlReader_sv64.dll into a packed struct and prints it
// from DaemonConfig.cpp lines 132/141/144/148/156. We keep the same order and log lines.
#pragma once
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <winsock2.h>
#include <ws2tcpip.h>
#include <windows.h>
#include <string>
#include <vector>

namespace arena {

struct Option {
    std::wstring name;
    std::wstring value;
    int line;   // original DaemonConfig.cpp PrintAll line for this option type
};

class ArenaConfig {
public:
    ArenaConfig();
    bool Load(const wchar_t* configPathOrFile);
    void PrintAll() const;

    const std::wstring& RootPath() const { return root_; }
    const std::wstring& LogPath() const { return log_; }
    const std::wstring& DataPath() const { return data_; }
    const std::wstring& ConfigPath() const { return config_; }
    const std::wstring& AlertAddress() const { return alert_; }
    int InternalPort() const { return internalPort_; }
    int ManagePort() const { return managePort_; }
    int ArenaLobbyId() const { return arenaLobbyId_; }
    int WorkerThread() const { return workerThread_; }
    int DumpType() const { return dumpType_; }
    bool ChattingEnable() const { return chattingEnable_; }
    int ChattingServerPort() const { return chattingServerPort_; }
    int ChattingClientPort() const { return chattingClientPort_; }
    std::wstring ChattingAddress() const { return chattingAddress_; }
    std::wstring ChattingClientAddress() const { return chattingClientAddress_; }
    bool PingEnable() const { return pingEnable_; }
    bool DisconnectOnPingTimeout() const { return disconnectOnPingTimeout_; }
    bool DuelProvideEnemyInfo() const { return duelEnemy_; }
    bool PartyBattleProvideEnemyInfo() const { return partyEnemy_; }
    int MaxWaitingQueueCount() const { return maxWaiting_; }
    int MaxArenaReserveSec() const { return maxArenaReserve_; }
    int MaxDuelArenaReserveSec() const { return maxDuelReserve_; }
    int MaxWaitForCancelMatchSec() const { return maxCancel_; }
    int MaxArenaDisconnectedReserveSec() const { return maxDisconnected_; }
    int MaxArenaRoom() const { return maxRoom_; }
    int MaxArenaPc() const { return maxPc_; }

    static int ToInt(const std::wstring& s) { return _wtoi(s.c_str()); }
    static bool ToBool(const std::wstring& s);

private:
    static int LineFor(const std::wstring& name, const std::wstring& value);
    bool Get(const wchar_t* name, std::wstring& out) const;

    std::vector<Option> options_;
    std::wstring root_, log_, data_, config_, alert_;
    std::wstring chattingAddress_, chattingClientAddress_;
    int internalPort_ = 0, managePort_ = 0, arenaLobbyId_ = 0;
    int workerThread_ = 0, dumpType_ = 0;
    int chattingServerPort_ = 0, chattingClientPort_ = 0, chattingGameId_ = 0;
    bool chattingEnable_ = false, pingEnable_ = false, disconnectOnPingTimeout_ = false;
    bool duelEnemy_ = false, partyEnemy_ = false;
    int maxWaiting_ = 0, maxArenaReserve_ = 0, maxDuelReserve_ = 0, maxCancel_ = 0;
    int maxDisconnected_ = 0, maxRoom_ = 0, maxPc_ = 0;
    std::wstring cachedFile_;
};

} // namespace arena
