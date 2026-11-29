// Room / RoomMember state recovered from the unpacked ArenaLobby image.
// Layout offsets come from sub_2BAD0 (Room::CreateRoom) and sub_30F10
// (RoomManager room dump): id +8, band +0x18, attr +0x41, spectate +0x43,
// mode +0x4c, reserveKey +0x58, teamCount +0x60, member array +0x6c.
#pragma once
#include "../BloodLib/BloodLib.h"
#include <cstdint>
#include <map>
#include <vector>

namespace arena {

using blood::u8;
using blood::u16;
using blood::u32;
using blood::u64;

struct RoomMember {
    u64 pcDbId = 0;
    u64 pcArenaLobbyId = 0;
    u16 team = 0;
    bool readyToMatch = false;
    bool disconnected = false;
};

struct Room {
    u64 id = 0;
    u32 band = 0;
    u32 detail = 0;
    u8 attraction = 0;
    u8 gameMode = 0;
    u8 allowSpectate = 1;
    u64 reserveKey = 0;
    u32 teamCount = 0;
    std::vector<RoomMember> members;
};

// The observable failure result codes of the recovered match handlers.
enum MatchResult : u16 {
    kReadyToMatchFailed = 0x51,
    kCancelWaitingFailed = 0x9c,
    kRetrieveWaitingFailed = 0x98,
    kCancelMatchFailed = 0x8a,
    kCancelMatchingFailed = 0x84,
};

class RoomState {
public:
    // Creates an arena room; mirrors Room::CreateRoom's validation order.
    bool createRoom(u64 pcArenaLobbyId, u64 pcDbId, u8 attraction, u8 gameMode,
                    u32 teamCount, const std::vector<u32>& memberCounts, Room& out);

    // RoomManager lookups used by the ready/cancel/waiting-number requests.
    Room* findByMember(u64 pcArenaLobbyId, u64 pcDbId);
    bool readyToMatch(u64 pcArenaLobbyId, u64 pcDbId);
    bool cancelMatching(u64 pcArenaLobbyId, u64 pcDbId);
    u16 waitingNumber(u64 pcArenaLobbyId, u64 pcDbId);

    void clear();
    size_t size() const { return rooms_.size(); }

private:
    std::map<u64, Room> rooms_;   // key = room id
    u64 nextRoomId_ = 1;
};

} // namespace arena
