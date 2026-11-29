# Private (non-production) game instance — ArenaLobby success-path attempt

Per user authorization, a private copy of GameDaemon01 was created at
`tests/gamed_run` with offset ports (public 11100, internal 21910, manage 31910,
builder 41910, arena-listen 20111, peers on +10 offsets) and logs in its own
directory. Production PIDs/ports were never modified.

## Results

1. **Original `GameDaemon.exe` private copy**: starts after ~2 minutes of data
   loading, listens on the four private ports, but never opens an arena-lobby
   session (only cache peers at 20211 are connected). No room-create traffic is
   generated without a live client-driven arena flow.
2. **Reconstructed `GameDaemon.exe`** from `C:\serverside_re\game\GameDaemon\build`
   starts quickly and does open a session to the private ArenaLobby:
   ```
   GameArenaChannel.cpp,6007,(debug),[game-arenalobby], connected, session:0x0000000F00000001, ip:arena-lobby
   ```
   and ArenaLobby logs `ArenaLobbySessionHandler.cpp,78 ... accepted ... 172.17.86.194`.
   However it sends **no bytes** on that connection (verified through the local
   relay `tests/proxy_arena.py`: only `accepted`, zero payload frames), because
   the game reconstruction does not implement the ArenaLobby hello/room messages.
3. Consequently no real room state can be created in the test ArenaLobby, and
   the matchmaking success transitions (`sub_1FB00`..`sub_289E0`) remain
   unreachable for differential testing.

## What would unblock it

A game daemon (or recorded client flow) that actually sends the ArenaLobby
hello and room-create/match request packets on a private port. The private
ports and proxy are already in place in `tests/gamed_run` / `tests/proxy_arena.py`.
A read-only scan of the live production ArenaLobby process (`tests/scan_prod_rooms.py`)
found no real Room objects in its heap; the only pattern matches were false
positives in system DLL mappings, and the production logs show only idle
`matched:0` queue ticks — there is currently no room or match traffic to capture.
