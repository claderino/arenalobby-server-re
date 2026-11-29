# ArenaLobby ↔ ChattingServer (A2G) handshake — recovered on private test ports

All experiments used **private copies only**. Nothing under `D:\service` was started,
stopped, modified, or bound. Production ports 21500/31500/10254/10241 were never used.

Private endpoints used:

| role | port | notes |
|---|---|---|
| daemon internal | 21600 / 21601 / 21602 / 21603 | private config copies |
| daemon manage | 31600 / 31601 / 31602 / 31603 | private config copies |
| chatting A2G (daemon connects **outbound** to fake server) | **10354** (canonical), 10355 (isolated copy while a sibling test owned 10354) | fake chatting server |

## 1. Result in one line

```
daemon -> chatting : 0c00010036000000214e0000     (hello: gamed-id=54, server-id=20001)
chatting -> daemon : 0800070001000100             (A2G_PROTOCOL_VERSION, version=65537)
daemon -> chatting : 04000200                     (periodic keepalive, every 20 s)
```

The daemon logs, on receipt of the reply:

```
...,ChattingServerChannel.cpp,196,(debug),[chatting-channel], HandleChattingGame_A2G_PROTOCOL_VERSIONNotify, protocolVersion :65537
```

and keeps the chatting session open. No immediate reply packet is emitted after the
version notify; the only further traffic is the 20-second cmd-2 keepalive.

## 2. Wire formats (little-endian, all sizes include the size and cmd words)

### 2.1 Daemon hello — 12 bytes

```
0c 00   01 00   36 00 00 00   21 4e 00 00
│        │       │              │
│        │       │              └─ u32 server-id = 0x00004e21 = 20001
│        │       └──────────────── u32 gamed-id   = 0x00000036 = 54
│        └──────────────────────── u16 cmd = 1  (send server id)
└───────────────────────────────── u16 size = 12
```

Confirmed by the daemon log:

```
ChattingServerChannel.cpp,230,(debug),[chatting-channel], send server id, gamed-id:54, server-id:20001
```

`gamed-id` is `chatting-server-bns-game-id` from `arena-lobby.config.xml` (value `54`);
`server-id` is the arena-lobby daemon id (20001).

(An earlier note parsed `36 00 00 00` as "flag=6, u16 gamed-id=54"; that was wrong —
it is one `u32` = 54, followed by one `u32` = 20001.)

### 2.2 A2G_PROTOCOL_VERSION notify — 8 bytes (the answer)

```
08 00   07 00   01 00 01 00
│        │       │
│        │       └─ u32 protocolVersion = 0x00010001 = 65537
│        └───────── u16 cmd = 7  (A2G_PROTOCOL_VERSIONNotify)
└───────────────── u16 size = 8
```

`struct.pack('<HHI', 8, 7, 65537)` in Python.

Important: on the chatting channel the word at wire offset 4 is the **first data
field**, not a BloodLib fragmentation flag. Fuzzing with
`0c0007000400000001000100` (size=12, cmd=7, u32 flag=4, payload `01000100`)
produced `protocolVersion :4`, i.e. the handler read the u32 at offset 4 directly.
With `0800070000000000` it logged `protocolVersion :0`. Only
`0800070001000100` yields `65537`.

### 2.3 Periodic keepalive — 4 bytes

```
04 00   02 00
│        └─ u16 cmd = 2 (no payload, no version word)
└────────── u16 size = 4
```

Sent by the daemon roughly every 20 s while the chatting session is up. When the
peer is gone, the same 20 s timer produces:

```
Session.cpp,1254,(error),[session], cannot send packet; not connected, id:300000001, this:0000000009A60000, state:4, socket:ffffffff
```

repeated at 20-second intervals (observed from 14:00:19 through 14:03:19 in
`chat_run_alt` logs).

## 3. Command dispatch on the chatting channel

Fuzzed cmd 1..10 with the daemon restarted for every candidate
(`tests/fuzz_a2g.py`). Handler table accepts cmd 0..9; cmd ≥ 10 is out of range.

| cmd | handler / result | exact log format (file, line, severity, tag) |
|---|---|---|
| 1, 2, 4, 5, 6, 9 | no handler | `ChattingServerChannel.cpp,106,(error),[chatting-channel], invalid command; handler is NULL, cmd:%d, original-cmd:%d` |
| 3 | `HandleChattingGame_A2G_AUTHENTICATE_USERNotify` | `ChattingServerChannel.cpp,180,(error),[chatting-channel], failed to HandleChattingGame_A2G_AUTHENTICATE_USERNotify, daemonlist send failed, name:%s, pcid:0x%x` (malformed body also logs `PacketBuffer.cpp,278,(error),length overflow` or `PacketBuffer.cpp,413,(error),Decompose overflow.`) |
| **7** | **`HandleChattingGame_A2G_PROTOCOL_VERSIONNotify`** | **`ChattingServerChannel.cpp,196,(debug),[chatting-channel], HandleChattingGame_A2G_PROTOCOL_VERSIONNotify, protocolVersion :%d`** |
| 8 | `HandleChattingGame_A2G_AUTHENTICATE_GUILDNotify` | `ChattingServerChannel.cpp,212,(debug),[chatting-channel], HandleChattingGame_A2G_AUTHENTICATE_GUILDNotify, guildName :%s, worldId :0x%x, pdId :0x%x, cause :%d` |
| ≥ 10 | out of range | `ChattingServerChannel.cpp,101,(error),[chatting-channel], invalid command; command out of range, cmd:%d, original-cmd:%d` |

Other chatting-channel lines observed:

```
ChattingServerChannel.cpp,61,(debug),[chatting-channel], ChattingServerChannel::InitSession(), ChattingServer is disable.
ChattingServerChannel.cpp,79,(debug),[chatting-channel], ChattingServerChannel::InitSession(), ChattingServer is not start...
ChattingServerChannel.cpp,121,(debug),[chatting-channel], connected, Session(0x%x)
ChattingServerChannel.cpp,125,(debug),[chatting-channel], reconnected, Session(0x%x)
ChattingServerChannel.cpp,142,(debug),[chatting-channel], trying to reconnect, Session(0x%x)
ChattingServerChannel.cpp,230,(debug),[chatting-channel], send server id, gamed-id:%d, server-id:%d
Session.cpp,431,(debug),[session], connect to, port id: %d, id:%x, this:%p, ip:%s, port:%d
Port.cpp,648,(debug),[session], created, port-id:3, session-id:%x, session:%p
```

A bad command makes the daemon close the chatting socket and log
`trying to reconnect` about 1.4–1.8 s later. With the correct cmd-7 reply the
session stays open (no reconnect until the fake peer closes it).

## 4. Reproducing command output

### 4.1 Successful handshake + keepalive (reusable script)

Isolated private copy `tests/chat_run_alt2` uses internal 21603, manage 31603,
chatting 10355 (10354 was concurrently owned by another private test). Protocol is
identical; the same result was reproduced on canonical 10354 at 13:54:55, 13:57:47
and 13:59:39.

```
$ python -u tests\probe_a2g.py --dir tests\chat_run_alt2 --port 10355 --keepalive
private dir : C:\serverside_re\arenalobby\tests\chat_run_alt2
chatting port: 10355
reply packet: 0800070001000100
capture window: 22.0 s

--- daemon -> chatting server ---
hello  : 0c00010036000000214e0000
after  : 04000200
--- chatting server -> daemon ---
reply  : 0800070001000100

--- relevant daemon log lines (6) ---
2026/11/29-14:06:23.760,ChattingServerChannel.cpp,121,(debug),[chatting-channel], connected, Session(0x300000001)
2026/11/29-14:06:23.761,ChattingServerChannel.cpp,230,(debug),[chatting-channel], send server id, gamed-id:54, server-id:20001
2026/11/29-14:06:23.761,Session.cpp,431,(debug),[session], connect to, port id: 3, id:300000001, this:0000000008EC0000, ip:127.0.0.1, port:10355
2026/11/29-14:06:23.761,ChattingServerChannel.cpp,196,(debug),[chatting-channel], HandleChattingGame_A2G_PROTOCOL_VERSIONNotify, protocolVersion :65537
2026/11/29-14:06:45.858,Session.cpp,760,(error),[session], recv zero; socket has closed, id:300000001, this:0000000008EC0000
2026/11/29-14:06:45.858,ChattingServerChannel.cpp,142,(debug),[chatting-channel], trying to reconnect, Session(0x300000001)

private daemon stopped (pid=20496); production untouched
```

Notes: the `recv zero`/`trying to reconnect` pair at +22.098 s is caused by the
probe closing its listening socket at the end of the capture window, not by a
handshake failure. The `04000200` keepalive was received ~20 s after the hello.

### 4.2 Wrong version value (word read from offset 4)

```
$ python -u tests\fuzz_a2g.py hex 0c0007000400000001000100 2.0
--- hex/0c0007000400000001000100 reply=0c0007000400000001000100 hello=0c00010036000000214e0000 recv_after=- alive=False
    2026/11/29-13:53:19.140,ChattingServerChannel.cpp,196,(debug),[chatting-channel], HandleChattingGame_A2G_PROTOCOL_VERSIONNotify, protocolVersion :4
```

(That candidate declares size 12 but carries a 4-byte payload `01000100`; the
handler reported the u32 at offset 4, i.e. `4`.)

### 4.3 Invalid / out-of-range commands (scanner excerpts)

```
$ python -u tests\fuzz_a2g.py scan1
--- cmd1/empty/frag reply=0800010000000000 hello=0c00010036000000214e0000 recv_after=-
    ChattingServerChannel.cpp,106,(error),[chatting-channel], invalid command; handler is NULL, cmd:1, original-cmd:1
--- cmd3/empty/frag reply=0800030000000000 hello=0c00010036000000214e0000 recv_after=-
    ChattingServerChannel.cpp,180,(error),[chatting-channel], failed to HandleChattingGame_A2G_AUTHENTICATE_USERNotify, daemonlist send failed, name:, pcid:0x0
--- cmd7/empty/frag reply=0800070000000000 hello=0c00010036000000214e0000 recv_after=-
    ChattingServerChannel.cpp,196,(debug),[chatting-channel], HandleChattingGame_A2G_PROTOCOL_VERSIONNotify, protocolVersion :0
--- cmd8/empty/frag reply=0800080000000000 hello=0c00010036000000214e0000 recv_after=-
    ChattingServerChannel.cpp,212,(debug),[chatting-channel], HandleChattingGame_A2G_AUTHENTICATE_GUILDNotify, guildName :, worldId :0x0, pdId :0x0, cause :0
--- cmd10/empty/frag reply=08000a0000000000 hello=0c00010036000000214e0000 recv_after=-
    ChattingServerChannel.cpp,101,(error),[chatting-channel], invalid command; command out of range, cmd:10, original-cmd:10
HITS: ['cmd3/u32_65537/frag', 'cmd3/empty/frag', 'cmd7/u32_65537/frag', 'cmd7/empty/frag', 'cmd8/u32_65537/frag', 'cmd8/empty/frag']
```

### 4.4 Baseline: no reply from the fake chatting server

```
$ python -u tests\probe_a2g.py --dir tests\chat_run_alt2 --port 10355 --no-reply --hold 2
...
--- daemon -> chatting server ---
hello  : 0c00010036000000214e0000
after  : <none>
--- chatting server -> daemon ---
reply  : <none>
...
2026/11/29-14:07:03.370,ChattingServerChannel.cpp,121,(debug),[chatting-channel], connected, Session(0x300000001)
2026/11/29-14:07:03.371,ChattingServerChannel.cpp,230,(debug),[chatting-channel], send server id, gamed-id:54, server-id:20001
2026/11/29-14:07:03.371,Session.cpp,431,(debug),[session], connect to, port id: 3, id:300000001, this:0000000009340000, ip:127.0.0.1, port:10355
2026/11/29-14:07:05.474,Session.cpp,760,(error),[session], recv zero; socket has closed, id:300000001, this:0000000009340000
2026/11/29-14:07:05.474,ChattingServerChannel.cpp,142,(debug),[chatting-channel], trying to reconnect, Session(0x300000001)
2026/11/29-14:07:10.358,ChattingServerChannel.cpp,125,(debug),[chatting-channel], reconnected, Session(0x300000001)
2026/11/29-14:07:10.358,ChattingServerChannel.cpp,230,(debug),[chatting-channel], send server id, gamed-id:54, server-id:20001
```

No `protocolVersion` line is logged without the reply; the daemon keeps retrying
the connection (`reconnected` / `trying to reconnect`) after the peer closes.

### 4.5 Earlier raw peer log (canonical 10354, parent session)

`tests/chat_run/peer.log`:

```
13:43:16 0c00010036000000214e0000
13:43:36 04000200
13:43:56 04000200
```

This independently shows the 20-second cmd-2 keepalive on the canonical port.

## 5. Files left for reuse

* `tests/probe_a2g.py` — reusable handshake probe. Prints hello, reply, bytes after
  reply and relevant log lines. Options: `--dir`, `--port`, `--hold`, `--keepalive`,
  `--cmd`, `--version`, `--hex`, `--no-reply`.
* `tests/fuzz_a2g.py` — candidate scanner with a fresh private daemon per candidate
  (`scan1`, `scan2`, `one`, `hex` modes).
* `tests/kill_private.ps1`, `tests/start_chat_test.ps1` — process helpers that only
  start/stop the selected **private** directory; production is never touched.
* `tests/make_chat_alt.py`, `tests/make_chat_alt2.py`, `tests/make_chat_temp.py` —
  builders for isolated private config copies used while sibling tests occupied the
  canonical ports.
