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

## Arena/game peer registration (implemented)

The full hello format `hiiiQcihihiiCcCc;;Cqq;` carries a daemon-type field:
type 0 = gamed (7801), type 1 = arenad (7801 duel / 7802 dungeon). The original
answers with `09 00 02 00 01 00 00 00 XX`, where `XX` is the channel index
0 (game 7801), 1 (arena 7801) or 2 (arena 7802); an invalid combination gets
`06 00 03 00 03 00`. This is implemented and byte-verified by
`tests/verify_hello_types.py` (4/4 PASS), so fake room/arena peers can now
register on the internal port before sending match requests.

## CreateRoom failure path (implemented)

`cmd 21` uses the decomposed format `hqqQcQQCCoqqqqhQQiiccccccsqqbCQi;;;`.
It is a **fragmented** request: the wire packet is
`[u16 size][u16 cmd=21][u32 flag=body_len][fields...]`; a plain packet without
the flag word is misread by the fragment concatenater and rejected as a broken
hello. The full peer hello also uses all fields of
`hiiiQcihihiiCcCc;;Cqq;`, not just version/id (`tests/build_create_full.py`,
`tests/verify_create_full.py`). With no live room data the original rejects the request and logs
`ArenaLobbySessionHandler.cpp,988 ...cannot create room; invalid attraction, session:..., requesterPcDbId:..., attraction:0`
without sending a reply. That observable behaviour is implemented in our
daemon and matches the original's log line.

## Not yet implemented

Successful-path queue membership, rating-band movement, arena reservation and
match-result broadcasts are large state machines spanning
`sub_1FB00`..`sub_289E0` and the `RoomTask`/`ArenaMatchingQueue` classes. They
require a live room state created by a real game server; single-byte fuzzing of
the 163-byte create-room request (`tests/fuzz_create_fields.py`) did not yield
an accepted room. A further attempt enabling the arena with `cmd 20`
(format `hc`, enabled 0/1) from both game and arena peers produced no
`set arena state` diagnostic and no accepted room (`tests/probe_set_arena_state.py`).
The decomposed `PacketDecoder` object at `DAT_491fa0` uses a vtable and the
format literal `hqqQcQQCCoqqqqhQQiiccccccsqqbCQi;;;`; Ghidra's six output
slots could not be mapped unambiguously to `attraction`/`gameMode`: an attempt
to replay the format through the framework's own `DecomposeFormatV`
(`analysis/probe_decoder.cpp`) crashes before printing, and the widths of the
first six fields (`h`,`q`,`q`,`Q`,`c`,`Q`) do not line up with the six decompiler
output variables (mixed 1/5/8-byte slots). Those transitions therefore remain
documented rather than reimplemented. A final hypothesis test varied the high
bytes of every synthesized scalar (`tests/probe_attraction_q.py`,
`tests/probe_attraction_slot.py`): `requesterPcDbId` responded to the high byte
of the first `q`, but `attraction` stayed 0 in every case, so no accepted
room-create packet could be synthesized. A direct search of
`sub_1FB00`..`sub_289E0` in the decompilation found no `Session_SendFmt` calls
or ASCII wire-format literals (`analysis/find_matchresult.py`,
`formats_in_matching.py`, `dat_formats_matching.py`), so the matchResult
payload is composed elsewhere and its bytes cannot be recovered from that
function range alone. The GameDaemon receive handler
`HandleArenaLobbyArenaCreateRoomNotify` does reveal the room-create format:
`hqqQqhihhcccQCc;CCoqqqqhQQiiccccccsqqbCQi;;;`. An oracle run with an arena
peer captured the actual room-create broadcast
`14000800791e0000000000000000000000000000` (size 20, cmd 8, u32 arena-id 7801,
12 zero bytes); it is implemented in `ArenaLobbyDaemon.cpp` and produced
byte-identically by the reconstruction. Synthesizing CreateRoom with the
longer GameDaemon sender format (`tests/build_create_gamedfmt.py`,
`tests/probe_create_gamedfmt.py`) still produced `team-count=0` in the live
room, so a populated-room match request remains unavailable. Instrumenting
`Room::CreateRoom`'s decoder (`tests/hook_teamcount.py`) and fuzzing each packet
byte (`tests/fuzz_team_decoder.py`) still yielded `team-count=0` for every
non-crashing packet; extending the fuzz across the entire 141-byte body did
not change that, confirming the field cannot be derived from the recovered
formats alone. The GameDaemon sender `sub_86A50` takes an ArenaLobby channel
object pointer as its first argument (`analysis/gamed_sender_sig.py`), so it
cannot be invoked standalone without reconstructing that object and its live
session; no native create-room packet could be emitted from the private game
peer.

## Best-effort implementation (explicitly UNVERIFIED)

`ArenaLobby/src/Arena/MatchQueueState.{h,cpp}` now implements queue membership
(`add`/`remove`/`position`) and a rating-band `tryMatch` pairer, wired into the
ready/cancel/waiting-number handlers and the duel-1vs1 tick. A best-effort
matchResult broadcast (`BroadcastMatchResult`, cmd 9) is emitted on a match.
None of these success replies were captured; the guessed wire format is marked
UNVERIFIED in the source. They are only reachable when a room actually holds
the requesting member, so all verified no-room failure replies are unchanged. A broader search of the sibling GameDaemon
decompilation found the receiving handler
`HandleArenaLobbyArenaCreateRoomNotify` (`analysis/search_gamed_formats.py`,
`arena_notify_format.py`), but its body contains no literal wire format either
— the decoder is configured elsewhere — so the broadcast format remains
unrecovered.
