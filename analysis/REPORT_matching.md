# REPORT Matching queues (decompiled)

Source: `analysis/decomp/unknown.c` from the unpacked in-memory image of the
private ArenaLobby copy; see `analysis/handler_table.txt` for the full command map.

## Queue timers (all fire from the framework TimerQueue)

| RVA | log file:line | message | observed period |
|---|---|---|---|
| sub_20770 | DuelMatchingQueue.cpp,846 | `[match], run duel rating match queue(1vs1), matched:%d, elapsed:%dms` | 3 s |
| sub_20CB0 | DuelMatchingQueue.cpp,989 | `[match], run duel rating match queue(3vs3), matched:%d, elapsed:%dms` | 3 s |
| sub_21A10 | DungeonMatchingQueue.cpp,339 | `[match], run dungeon match queue, matched:%d` | 5 s |
| (party) | PartyBattleFieldMatchingQueue.cpp,1356 | `[match], run party-battle rating match queue(occupation-war), matched:%d, elapsed:%dms` | 3 s |
| (party) | PartyBattleFieldMatchingQueue.cpp,818 | `[match], run party-battle unrated match queue(occupation-war), matched:%d, elapsed:%dms` | 3 s |

`sub_20770` walks 0x66 = 102 rating bands, reading three ints per band from the
queue object at `+0x390` (stride 0x48) and accumulating them, then reads the
queue count from `+0x7650`. This matches the 103-band table recovered from the
startup log (`src/Generated/MatchingBands.h`, band 102 = 0..49000).

## Request wire formats (from `Packet_Decompose` format strings)

| cmd | handler RVA | format | meaning |
|---|---|---|---|
| 56 | sub_DCE0 | `hqqqhq` | ready to match |
| 72 | sub_E430 | `hqqqhc` | cancel matching |
| 76 | sub_E600 | `hqqqh` | cancel match |
| 88 | sub_EBA0 | `hqqqhq` | retrieve waiting number; replies `hqqqE` with cmd 0x5A |
| 91 | sub_ED80 | `hqqqhq` | cancel waiting; replies through a RoomTask |
| 110 | sub_101C0 | `hq` | ping; replies cmd 0x6F with the same `q` |

(`h`=u16, `q`=u64, `c`=u8, `E`=u16. The first `h` of every format is the command
itself; `Packet_Decompose` starts at the command word.)

`sub_EBA0` builds a `RoomTask` object (`RoomTask.cpp,0x15`) and queues it with
the low byte of the first `q` as the worker id; on allocation failure it still
sends the `hqqqE` reply with cmd 0x5A and a failure value. The queue object is
shared with the session at `session+0xC0`.

## Implemented failure/queue transitions

With no room or queue state (the verified private-test scenario), the original
answers the eight matchmaking requests listed above with compact failure
packets. Those transitions are implemented in
`ArenaLobby/src/Arena/ArenaLobbyDaemon.cpp` and verified byte-for-byte by
`tests/verify_match_replies.py` (9/9 PASS, including ping). The reply echoes
the request's ids and appends a command-specific result code read directly
from the decompiled `Session_SendFmt` calls.

## Not yet implemented

Successful-path queue membership, rating-band movement, arena reservation and
match-result broadcasts are large state machines spanning
`sub_1FB00`..`sub_289E0` and the `RoomTask`/`ArenaMatchingQueue` classes. They
require a live room/arena peer to reach; only their formats and heartbeat are
reproduced here.
