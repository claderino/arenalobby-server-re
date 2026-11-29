# ArenaLobby — reconstruction summary

## What the original is

`D:\service\ArenaLobby\bin\ArenaLobby.exe` is the Blade&Soul **OuterWorld ArenaLobby**
daemon (version `0.0.210.496`, built 2017-06-20). It matches players for duel,
dungeon, party-battle (occupation-war / capture-the-flag), guild-combat and
spectator arenas. It listens on an internal port (21500) and a manage port
(31500), optionally opens an outgoing A2G channel to `ChannelChattingServer`
(127.0.0.1:10254), reads `arena-lobby-arenalist.xml` / `arena-lobby-iplist.xml`
and ten `data/*.xml` tables, and prints its complete configuration, matching
rules and periodic queue ticks to `D:\log\ArenaLobby\`.

`--version` output is byte-identical to the reconstruction (484 bytes).

## How it was reverse engineered

* The shipped EXE is packed: `.text`/`.rdata`/`.data` have raw size 0; the real
  image is decompressed from `.bns1` at load time. Static evidence (PE headers,
  imports, version resources, strings) is in `analysis/BINARY_REPORT.md`.
* Behavioural evidence came from the read-only production logs in
  `D:\log\ArenaLobby` and from **private copies** of the packed EXE run on test
  ports (`tests/orig_run`, internal 21600 / manage 31600, alert 22102,
  chatting-server disabled) — never from `D:\service` itself.
* Wire probes (`tests/probe_*.py`) recovered the fragment frame layout
  `[u16 len][u16 cmd][u32 flag][fields]` and the hello exchange:
  version is `u32 56`, daemon id is `u32`; id 7801 is accepted with reply
  `09 00 02 00 01 00 00 00 00`, all others get `06 00 03 00 03 00`.
* The matching-parameter band table (5 types × 103 bands) and the
  `ContentsRuleConfigDefinition` declaration order were extracted from the
  original's startup log into `src/Generated/`.
* A second pass dumped the *unpacked* image from a private running copy
  (`analysis/mem/ArenaLobby.mem.exe`) and decompiled 1,825 functions with
  Ghidra (`analysis/decomp/unknown.c`). `analysis/handler_table.txt` and
  `analysis/REPORT_handlers.md` recover the 135-entry internal command table
  and the A2G chatting command table, including the ping format (`hq`, cmd 110,
  reply cmd 0x6f) and the A2G protocol-version format (`hi`, cmd 7).
* Framework reuse: `src/BloodLib` is the canonical BloodLib variant from
  `C:\serverside_re\craft\CraftDaemon` (plus `postoffice`'s `WindowConsole.cpp`),
  which supplies IOCP, sessions, channels, packet framing/fragmentation,
  timers, logging, crash dumps, alert sender and console modes.

## Layout

* `ArenaLobby/src/BloodLib/` — shared server framework (reused).
* `ArenaLobby/src/Arena/` — `ArenaConfig` (option table/PrintAll), `StartupData`
  (data-table loading and original log fidelity), `ArenaLobbyDaemon`
  (process entry, life cycle, listen ports, channel handlers, matching timers).
* `ArenaLobby/src/Generated/` — tables recovered from the original's logs.
* `ArenaLobby/config`, `ArenaLobby/data` — byte-identical seeds from production.
* `build/` — build output; `release/` — shippable folder.
* `analysis/` — RE reports, framework survey, PE/import/string dumps, verification.
* `tests/` — differential harness (startup-log diff, wire probes, release builder).

## Build and run

```
C:\serverside_re\arenalobby\ArenaLobby\build.bat
python C:\serverside_re\arenalobby\tests\make_release.py
```

The release folder holds the rebuilt `ArenaLobby.exe`, byte-identical
`arena-lobby.config.xml`, `ContentsRule.arenalobby.config.xml`, `ArenaLobby.man`,
`config/*.xml` and `data/*.xml`, plus ABI-compatible rebuilt
`bsConsole_sv64.dll` / `XmlReader_sv64.dll` and `dbghelp.dll`. The config uses
absolute `D:\Service\ArenaLobby\` paths, so it self-locates in the production
layout: drop `release\*` into `D:\Service\ArenaLobby\bin\` and start normally.

For tests, copy the release somewhere private and rewrite the ports (see
`tests/our_run`); never bind 21500/31500 while production is running.

## Verification (see `analysis/verification.md`)

* `--version`: 484 bytes, byte-for-byte equal to the original.
* CLI modes: `--version`, `--help`, `--text --conf=<dir>` behave as the original
  (args parsed only when a console exists).
* Startup log: **630/630 records line-for-line identical** after normalising
  timestamps, paths and pointers (only the natural `loading time` differs).
* Wire: hello success/failure replies byte-identical to the original probe.
* Ports: test instance listens on 21600/31600 only; production PID and ports untouched.
* Idle matching ticks: all five queue lines reproduce with the original periods.

## Scope decisions

* The reconstruction implements the verified observable surfaces:
  identity/version, config and data diagnostics, port binding, session
  hello/authorisation/failure paths, ping (cmd 110), the outgoing A2G chatting
  hello + 20 s keepalive, protocol-version notify handling, the periodic
  matching-queue heartbeat, full game/arena daemon hello registration
  (`tests/verify_hello_types.py`, 4/4 byte-identical), and the eight verified
  matchmaking request/reply transitions (`tests/verify_match_replies.py`, 9/9).
  The captured room-create broadcast is implemented byte-identically.
  Queue membership, pairing and a matchResult broadcast are implemented as an
  explicitly **UNVERIFIED best-effort** (`MatchQueueState`), reachable only
  when a room holds the requesting member. No populated-room packet was
  captured, so those success replies are not byte-verified;
  `analysis/REPORT_matching.md` documents the boundary.
* `D:\service` was read-only throughout; no production process, port or DB was
  modified. No DB credentials are stored in this repository (the original
  ArenaLobby does not use ODBC at all — zero DB records in its logs).
