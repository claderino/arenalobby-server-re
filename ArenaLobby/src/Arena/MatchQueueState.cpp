#include "MatchQueueState.h"

namespace arena {

bool MatchQueueState::add(u64 arenaLobbyId, u64 pcDbId, u32 rating) {
    for (const Entry& e : queue_) {
        if (e.arenaLobbyId == arenaLobbyId && e.pcDbId == pcDbId) return false;
    }
    queue_.push_back({arenaLobbyId, pcDbId, rating});
    return true;
}

bool MatchQueueState::remove(u64 arenaLobbyId, u64 pcDbId) {
    for (auto it = queue_.begin(); it != queue_.end(); ++it) {
        if (it->arenaLobbyId == arenaLobbyId && it->pcDbId == pcDbId) {
            queue_.erase(it);
            return true;
        }
    }
    return false;
}

u16 MatchQueueState::position(u64 arenaLobbyId, u64 pcDbId) const {
    u16 pos = 1;
    for (const Entry& e : queue_) {
        if (e.arenaLobbyId == arenaLobbyId && e.pcDbId == pcDbId) return pos;
        ++pos;
    }
    return 0;
}

bool MatchQueueState::tryMatch(MatchPair& out) {
    if (queue_.size() < 2) return false;
    Entry a = queue_.front();
    for (size_t i = 1; i < queue_.size(); ++i) {
        const Entry& b = queue_[i];
        if (b.arenaLobbyId != a.arenaLobbyId) continue;
        u32 diff = a.rating > b.rating ? a.rating - b.rating : b.rating - a.rating;
        if (diff > 2000) continue;  // best-effort rating band
        out.roomId = 0;
        out.pcDbIdA = a.pcDbId;
        out.pcDbIdB = b.pcDbId;
        out.ratingA = a.rating;
        out.ratingB = b.rating;
        queue_.pop_front();
        queue_.erase(queue_.begin() + (i - 1));
        return true;
    }
    return false;
}

void MatchQueueState::clear() { queue_.clear(); }

} // namespace arena
