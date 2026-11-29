# Verification — ArenaLobby reconstruction

All tests used private directories and test ports. The production process
(`D:\service\ArenaLobby\bin\ArenaLobby.exe`, PID 2144 at capture time) and its
ports 21500/31500 were never touched.

| surface | original | reconstruction | result |
|---|---|---|---|
| `--version` output | 484 bytes | 484 bytes | SHA/byte equal (`python` subprocess capture) |
| `--help` | usage text, exit without daemon | same | pass |
| `--text --conf=<dir>` startup | binds 21600/31600 | binds 21600/31600 | pass |
| config dump (38 lines, lines 132/141/144/148/156) | present | present | byte equal after path normalisation |
| `Daemon.cpp,483/484/530` | present | present | equal except natural loading-time value |
| `DataManager.cpp,1018` band lines | 515 | 515 | equal after table recovery |
| `ArenaConfigList.cpp,249` | 2 dumps | 2 dumps | equal |
| `ContentsRuleConfigDefinition.cpp,860/861/871/874` | 67 records | 67 records | equal |
| `ArenaLobby.cpp,586/612`, `ChattingServerChannel.cpp,61` | present | present | equal |
| five periodic matching tick lines | 3 s / 5 s periods | 3 s / 5 s periods | equal |
| hello id 7801 | `090002000100000000` | `090002000100000000` | byte equal |
| hello bad version / bad id | `060003000300` | `060003000300` | byte equal |
| unauthorised / invalid command | logged, no reply | logged, no reply | equal |
| authenticated cmd 4 (guild-info list) | `04000500` + line 598 | `04000500` + line 598 | byte equal |
| authenticated cmd 6 / 7 | lines 665 / 721 + 162 | lines 665 / 721 + 162 | equal |
| cmd 110 ping (`hq`, count=7) | `0c006f000700000000000000` + line 2130 | same bytes + line 2130 | byte equal |
| outgoing A2G hello (chatting enabled) | `0c00010036000000214e0000` + lines 121/230 | same bytes + lines 121/230 | byte equal |
| A2G keepalive | `[len=4][cmd=2][u16 0]` every 20 s | same | equal |
| full game/arena daemon hello (type field) | game 7801→`...00`, arena 7801→`...01`, arena 7802→`...02`, invalid 7802/game→`060003000300` | same bytes | 4/4 byte equal |
| synthesized fragmented CreateRoom (both full format strings) | `ArenaLobbySessionHandler.cpp,988 ... requesterPcDbId:0x20000, attraction:0` | identical record | `tests/verify_create_full.py` PASS |
| room-create success broadcast to arena peer (oracle capture) | `14000800791e0000000000000000000000000000` | same bytes | `tests/capture_broadcast.py` / reconstruction probe PASS |
| 8 matchmaking requests (cmds 56/60/64/68/72/76/88/91) | error replies with result codes 0x51/0x5a/0x5d/0x76/0x84/0x8a/0x98/0x9c | same bytes | 8/8 byte equal |
| full differential suite | `tests/verify_match_replies.py` | — | **9/9 PASS** |
| config/data shipped in `release/` | production bytes | SHA-256 equal for 15 files | pass |

## How to reproduce

```
# original (private copy, test ports)
powershell -File tests\start_orig_test.ps1
python tests\probe_authed2.py 21600

# reconstruction
python tests\make_our_run.py
Start-Process <our_run>\ArenaLobby.exe -ArgumentList '--text','--conf=<our_run>' -WindowStyle Hidden
python tests\diff_startup.py
python tests\make_release.py
```

`tests/diff_startup.py` normalises timestamps, run paths and pointers and
compares the prefix up to `Daemon.cpp,530`. Latest result: **630 vs 630 lines,
one expected difference (`loading time: 1047` vs `1016`)**.

## Known limitations

* Only the first ~15 minutes of original logs were available for the matching
  engine; complex match results (arena reservation, team assembly, dungeon
  reinforcements) are outside the verified surface.
* The console DLL in `release/` is the rebuilt ABI-compatible build from the
  `postoffice` sibling, not the packed production DLL; cosmetic control-strip
  differences in window mode are expected and documented in sibling repos.
* The `arena-lobby-iplist.xml` peers are only connected when
  `chatting-server-enable=yes`; in the private test config they are disabled to
  avoid contacting production services.
