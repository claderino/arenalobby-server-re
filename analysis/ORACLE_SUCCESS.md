# Oracle-driven room success path (patched private copy)

All patches were applied with `WriteProcessMemory` to a **private** copy of the
original ArenaLobby (port 21600). Nothing under `D:\service` was modified.

## Patched branches (RVA in the dumped image)

| RVA | original bytes | patched | effect |
|---|---|---|---|
| 0xBEB7 | `0f87dc010000` (ja) | 6×NOP | bypass attraction range check |
| 0xBEC0 | `7554` (jne) | 2×NOP | treat any attraction as attraction==1 |
| 0xBEC9 | `7e08` (jle) | 2×NOP | skip gameMode<1 rejection |
| 0x2BB14 | `0f8ea9040000` (jle) | 6×NOP | skip team-count<1 rejection (Room::CreateRoom) |
| 0x8DAD | `745b` (je) | `eb5b` (jmp) | dispatch any attraction to the attraction==1 task queue |

Patch tool: `tests/patch_attraction.py`; driver: `tests/probe_room_success.py`.
Note: a near `jcc` is **6 bytes**; patching only 2 bytes crashes the process
(minidump `...173252.dmp` documents this failure).

## Recovered success-path wire/log behaviour

With the patches and the synthesized fragmented CreateRoom request, the oracle
reaches the RoomTask success path and logs:

```
RoomManager.cpp,408,(debug),[room], room create success(new room), room-id:1,
  band:0, detail:0, reserveKey:0x0, attr:0, mode:0, state:0,
  allowSpectate:1, reinforce:[N:N], map:0[0,0,0]
```

No reply packet is sent for CreateRoom. Subsequent match requests on a fresh
session produce the original's *room-lookup failure* diagnostics and the same
failure replies already implemented in the reconstruction:

```
ready to match failed; cannot find room, pc-arena-lobby-id:0x1, pcDbId:0x2
retrieve waiting number failed; cannot find room, pc-arena-lobby-id:0x1, pcDbId:0x2
cancel matching failed; cannot find room, pc-arena-lobby-id:0x1, pcDbId:0x2, cancel-reason:5
```

Varying `pcDbId` (0x1/0x2/0x20000/0x20100) still misses the room. The lookup is
`RoomManager::readyToMatch` (`sub_36D40`); at RVA `0x36DC8` a `je` after a NULL
room-pointer test jumps to the `0x572` failure log. Simply NOPing that jump
leaves `rsi=NULL` and the next success-path instruction dereferences it, so the
patch alone cannot produce a valid match; the room key (created with
`attr:0, mode:0, band:0`) is not reproduced by any synthesized request field.
The success-side matchResult broadcast is therefore still not captured.

A final attempt injected a zeroed fake room object via `VirtualAllocEx` and
patched all five room-key branches plus the member-presence jump
(`tests/patch_room_pointer.py`). The `cannot find room` log disappeared and no
failure reply was sent, but the daemon then crashed while dereferencing the
synthetic room object; no matchResult broadcast was emitted. Deeper patching
would require reconstructing the full in-memory `Room`/`RoomMember` layout,
which is outside what can be inferred from the available oracle logs. A code-cave hook of the room logger (`tests/hook_room_pointer.py`) did capture a real `Room*` once (`0x327d670`), but copying the prologue across a relative `call` corrupted execution; after correcting the prologue length the hook no longer fired because the private daemon crashed before room creation. The real-room pointer injection could not be made stable. A simpler inline
hook (`tests/hook_room_inline.py`, storing `RCX` at the logger entry with a
10-byte patch ending on an instruction boundary) captured a live `Room*`
reliably in two runs (`0x30cd670`, `0x291d670`), and reading that object
confirmed `id=1` at `+8` and `team-count=0` at `+0x60` (the patched path
creates a room with no members). The hook/injection sequence is not stable
enough across restarts to drive a match request through a populated room.
A precise fuzz of all three repeat-block counts and all six scalar slots
(`tests/fuzz_team_precise.py`) left `team-count=0` in the live room for every
non-crashing packet, confirming the member/team fields are not reachable from
the recovered format layout.
