// Best-effort queue/match transitions reconstructed from sub_1FB00..sub_289E0.
// Wire replies for the *success* cases were never captured; only the failure
// codes and the room-create broadcast are verified byte-for-byte. Everything
// in this header is therefore explicitly UNVERIFIED.
#pragma once
#include "RoomState.h"
#include <deque>
#include <map>

namespace arena {

struct MatchPair {
    u64 roomId = 0;
    u64 pcDbIdA = 0;
    u64 pcDbIdB = 0;
    u32 ratingA = 0;
    u32 ratingB = 0;
};

class MatchQueueState {
public:
    // Queue membership: keyed by (arena-lobby id, pcDbId).
    bool add(u64 arenaLobbyId, u64 pcDbId, u32 rating);
    bool remove(u64 arenaLobbyId, u64 pcDbId);
    u16 position(u64 arenaLobbyId, u64 pcDbId) const;
    size_t size() const { return queue_.size(); }

    // Pairs the two oldest compatible entries (best-effort rating band ±2000).
    bool tryMatch(MatchPair& out);

    void clear();

private:
    struct Entry { u64 arenaLobbyId; u64 pcDbId; u32 rating; };
    std::deque<Entry> queue_;
};

} // namespace arena
