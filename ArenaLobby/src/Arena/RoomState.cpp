#include "RoomState.h"
#include "../BloodLib/BloodLib.h"

namespace arena {

bool RoomState::createRoom(u64 pcArenaLobbyId, u64 pcDbId, u8 attraction, u8 gameMode,
                           u32 teamCount, const std::vector<u32>& memberCounts, Room& out) {
    // Room.cpp,0x19d / 0x1a7: team count must be 1..2, each member count 1..6.
    if (teamCount < 1 || teamCount > 2) return false;
    if (memberCounts.size() != teamCount) return false;
    for (u32 n : memberCounts) if (n < 1 || n > 6) return false;

    Room room;
    room.id = nextRoomId_++;
    room.attraction = attraction;
    room.gameMode = gameMode;
    room.teamCount = teamCount;
    room.allowSpectate = 1;
    for (u32 team = 0; team < teamCount; ++team) {
        for (u32 i = 0; i < memberCounts[team]; ++i) {
            RoomMember m;
            m.team = static_cast<u16>(team + 1);
            if (m.team == 1 && i == 0) {
                m.pcDbId = pcDbId;
                m.pcArenaLobbyId = pcArenaLobbyId;
            }
            room.members.push_back(m);
        }
    }
    rooms_[room.id] = room;
    out = room;
    return true;
}

Room* RoomState::findByMember(u64 pcArenaLobbyId, u64 pcDbId) {
    for (auto& kv : rooms_) {
        for (auto& m : kv.second.members) {
            if (m.pcDbId == pcDbId && m.pcArenaLobbyId == pcArenaLobbyId)
                return &kv.second;
        }
    }
    return NULL;
}

bool RoomState::readyToMatch(u64 pcArenaLobbyId, u64 pcDbId) {
    Room* r = findByMember(pcArenaLobbyId, pcDbId);
    if (!r) return false;
    for (auto& m : r->members) {
        if (m.pcDbId == pcDbId && m.pcArenaLobbyId == pcArenaLobbyId) {
            m.readyToMatch = true;
            return true;
        }
    }
    return false;
}

bool RoomState::cancelMatching(u64 pcArenaLobbyId, u64 pcDbId) {
    Room* r = findByMember(pcArenaLobbyId, pcDbId);
    if (!r) return false;
    for (auto& m : r->members) {
        if (m.pcDbId == pcDbId && m.pcArenaLobbyId == pcArenaLobbyId) {
            m.readyToMatch = false;
            return true;
        }
    }
    return false;
}

u16 RoomState::waitingNumber(u64 pcArenaLobbyId, u64 pcDbId) {
    Room* r = findByMember(pcArenaLobbyId, pcDbId);
    return r ? 0 : kRetrieveWaitingFailed;
}

void RoomState::clear() {
    rooms_.clear();
    nextRoomId_ = 1;
}

} // namespace arena
