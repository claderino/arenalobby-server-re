# ArenaLobby.exe — Static Binary Analysis Report

Target: `D:\service\ArenaLobby\bin\ArenaLobby.exe` (3,384,832 bytes, mtime 2019-12-18 01:57:01)
Method: **static only** — no process was run, stopped, or bound to a port. `D:\service` was opened read-only.
Working dir: `C:\serverside_re\arenalobby`. All scripts and outputs are in `C:\serverside_re\arenalobby\analysis\`.

---

## 1. PE headers

Reproduce: `python C:\serverside_re\arenalobby\analysis\pe_headers.py` (uses `pefile`).
Full output: `analysis\pe_headers.txt`.

| Field | Value |
|---|---|
| Machine | `0x8664` (x86-64) |
| Magic | `0x20b` (PE32+) |
| NumberOfSections | 9 |
| TimeDateStamp | `0x5948bcd6` = 2017-06-20T06:12:38Z |
| ImageBase | `0x140000000` |
| AddressOfEntryPoint | `0x4110f8` (inside `.text`, but `.text` has **raw size 0**) |
| SizeOfImage | `0x573000` |
| SizeOfHeaders | `0x400` |
| FileAlignment / SectionAlignment | `0x200` / `0x1000` |
| Subsystem | 3 (console) |
| DllCharacteristics | `0x8140` |
| Export directory | **none** (the EXE exports nothing) |

### Sections — evidence of packing

```
Name      VirtualAddr  VirtSize   RawPtr    RawSize   Characteristics
.text     0x1000       0x7861c    0x0       0x0       0x60000020  CODE,EXECUTE,READ
.rdata    0x7a000      0x4ecfa    0x0       0x0       0x40000040  INIT_DATA,READ
.data     0xc9000      0x5528     0x0       0x0       0xc0000040  INIT_DATA,READ,WRITE
.pdata    0xcf000      0x6894     0x0       0x0       0x40000040  INIT_DATA,READ
.tls      0xd6000      0x91       0x0       0x0       0xc0000040  INIT_DATA,READ,WRITE
.bns0     0xd7000      0x15ff74   0x0       0x0       0x60000060  CODE,INIT_DATA,EXECUTE,READ
.bns1     0x237000     0x3396ec   0x400     0x339800  0x68000060  CODE,INIT_DATA,EXECUTE,READ
.reloc    0x571000     0xac       0x339c00  0x200     0x40000040  INIT_DATA,READ
.rsrc     0x572000     0xf78      0x339e00  0x800     0x40000040  INIT_DATA,READ
```

**Conclusion: YES — the binary is packed/protected.** `.text`, `.rdata`, `.data`, `.pdata`, `.tls`, `.bns0` all have `SizeOfRawData == 0` — there is no real code or constant data on disk for them. The real program image is decompressed into these virtual-only sections at load time by a stub whose compressed payload lives in `.bns1` (raw size `0x339800`, i.e. 3,378,432 bytes, nearly the whole file). The section names `.bns0`/`.bns1` are protector-specific (Blade & Soul branded). No overlay: `.rsrc` ends at `0x33A600` = file size `0x33A600`.

Data directories (nonzero): IMPORT `0x23e2d0/0x118` (inside `.bns1`), RESOURCE `0x572000/0xf78`, EXCEPTION `0x569a50/0x6c9c`, BASERELOC `0x571000/0xac`, TLS `0x3fb888/0xb8`, IAT `0x380000/0x760`.

### Imports — the named game DLLs are NOT statically imported

13 import descriptors, ~223 import slots. DLLs referenced by the static import table:

```
KERNEL32.dll (78)   USER32.dll (2)     ADVAPI32.dll (13)  SHELL32.dll (1)
MSVCP100.dll (4)    MSVCR100.dll (73)  SHLWAPI.dll (5)    WINMM.dll (1)
VERSION.dll (3)     WS2_32.dll (28)    IPHLPAPI.DLL (1)
KERNEL32.dll (12)   USER32.dll (2)     <- second pair = unpacker stub
```

- **None** of `XmlReader_sv64.dll`, `bsConsole_sv64.dll`, `GeoData_sv64.dll`, `StsMsgSrv64.dll`, `ncguardserver64.dll`, `ggauth64_53.dll` appear in the import table.
- The program imports both `LoadLibraryW` (real program) and `LoadLibraryA`/`GetModuleHandleA`/`GetProcAddress` (stub) plus `FreeLibrary`, so those six DLLs are **loaded dynamically at runtime** as plugins. This is consistent with their export surfaces (§4).
- Networking stack: `WS2_32.dll` (`WSASocketW`, `bind`, `listen`, `connect`, `WSARecv`, `WSASend`, `WSAEventSelect`, `getaddrinfo`, `gethostbyname`, …) and `IPHLPAPI.DLL` (`GetAdaptersAddresses`).
- Service control: `ADVAPI32.dll` (`StartServiceCtrlDispatcherW`, `RegisterServiceCtrlHandlerW`, `CreateServiceW`, `OpenSCManagerW`, …) — standard daemon harness.
- Console/monitoring: named pipes (`CreateNamedPipeW`, `ConnectNamedPipe`, `GetQueuedCompletionStatus`), `WriteConsoleW`, `ReportEventW`.
- TLS callbacks present (TLS directory `0x3fb888`) — typical of protectors.

### Version resources

```
CompanyName      = NCSoft
FileDescription  = Blade & Soul ArenaLobby Daemon
FileVersion      = 0.0.0.1
InternalName     = ArenaLobby
LegalCopyright   = Copyright (C) 2012
OriginalFilename = ArenaLobby.exe
ProductName      = Blade & Soul ArenaLobby Daemon
ProductVersion   = 0.0.0.1
VS_FIXEDFILEINFO : FileVersion = ProductVersion = 0.0.210.496
                   FileFlagsMask=0x3f, FileOS=0x40004, FileType=0x1
```

The fixed version `0.0.210.496` is independently confirmed by the runtime log: `Daemon.cpp,483, … version: 0.0.210.496` and `Daemon.cpp,530, … version: 0.0.210.496`.

`.rsrc` also contains a Win32 manifest requesting `level="asInvoker" uiAccess="false"` and an ETW instrumentation manifest (`ArenaLobby.man`, provider GUID `{222F9472-692C-49FF-8B5E-E1B98AF772EB}`, counter sets `BnS.ArenaLobby.CommonCounterSet`, `BnS.ArenaLobby.RoomCounterSet`).

---

## 2. Strings

Reproduce:
```
python C:\serverside_re\ranking\analysis\extract_strings.py D:\service\ArenaLobby\bin\ArenaLobby.exe C:\serverside_re\arenalobby\analysis\strings_with_rva.txt
python C:\serverside_re\arenalobby\analysis\filter_strings.py
```
Full list: `analysis\strings_with_rva.txt` (12,555 strings). Filtered subsets: `analysis\string_subsets\*.txt`.

| Subset | Hits |
|---|---|
| config_names | 44 |
| log_formats | 89 |
| cpp_files | 2 |
| dll_names | 12 |
| packet_cmd_names | 8 |
| percent_formats | 465 |
| version_strings | 14 |

Section distribution: **12,525 strings in `.bns1`, 30 in `.rsrc`**. Because `.text`/`.rdata` have raw size 0, **the program's real literal strings (config keys, log format strings, `.cpp` filenames, packet names) are not present on disk** — every `.bns1` "string" outside the import-name table is compressed garbage (`Wa)P}QVi+`, `=h_2T>`, …). The only meaningful on-disk strings are:

- Import names/DLL names in `.bns1`, e.g. `KERNEL32.dll@0x255320`, `MSVCR100.dll@0x2576a2`, `WS2_32.dll@0x3d47de`, `ADVAPI32.dll@0x3f501a`, `IPHLPAPI.DLL@0x3fc6dc` (matching §1).
- Version resource strings in `.rsrc` (listed above), e.g. `Blade & Soul ArenaLobby Daemon@0x572298`.
- Manifest strings in `.rsrc` (`<requestedExecutionLevel level="asInvoker" …>`).

No `XmlReader_sv64.dll`, `bsConsole_sv64.dll`, `GeoData_sv64.dll`, `StsMsgSrv64.dll`, `ncguardserver64.dll`, `ggauth64_53.dll` string occurs in the file — further evidence those names are built/loaded at runtime or obtained from a config file, not baked as plaintext literals on disk.

**Practical consequence for reconstruction:** static string recovery from the file on disk cannot yield the log templates or config keys. They were recovered from the **runtime log** instead (§5), and config option names from the read-only XML `arena-lobby.config.xml` (e.g. `root-path`, `internal-port`, `manage-port`, `alert-send-address`, `arena-lobby-id`, `worker-thread`, `dump-type`, `chatting-server-port`, `chatting-server-client-port`, `chatting-server-address`, `chatting-server-client-address`, `chatting-server-enable`, `chatting-server-bns-game-id`, `ping-enable`, `max-ping-interval`, `max-waiting-queue-count`, `max-arena-room`, `max-arena-pc`, …). Secret-bearing values (signature/keymaterial) are deliberately not reproduced here.

---

## 3. DLL identity: ArenaLobby\bin vs sibling modules and reimplementations

Reproduce: `python C:\serverside_re\arenalobby\analysis\dll_hashes.py` and `python C:\serverside_re\arenalobby\analysis\dll_exports_compare.py`.
Full outputs: `analysis\dll_hashes.txt`, `analysis\dll_exports_compare.txt`.

### SHA-256 of `D:\service\ArenaLobby\bin\*.dll`

| DLL | Size | SHA-256 |
|---|---|---|
| `GeoData_sv64.dll` | 25,600 | `1c1a9e1886c0f5e0ee0fdd4c75d9fc8ae1e5db34a892222993262217b7826d01` |
| `StsMsgSrv64.dll` | 390,144 | `b5b36bc717b4c2d77b883d11a32d2e8111bd713d5084e448ab339ecdd7e64253` |
| `XmlReader_sv64.dll` | 2,037,760 | `db1d483bf784c6f9b0a17428b7ebf468459cdeb0f9b5f80f1d5ba691469d7bab` |
| `bsConsole_sv64.dll` | 121,856 | `7154ed67dc9c41c570804fd79dacb0a80cf80eb6b1a0ed3eded3a08e1cc04651` |
| `dbghelp.dll` | 1,410,984 | `24860c2c3820ad412118738ea64e16bc515999e9985c209cf72e80b05c957466` |
| `ggauth64_53.dll` | 231,936 | `ded54993d1874e84c0402b2bea9f4d5531be6e9821fbb65e4a2d6bb49b6471a3` |
| `ncguardserver64.dll` | 1,799,792 | `b7aba2c28edb4b288335ef48de166cd0782be4b9ecee682e61494f1ebf1518d2` |

**All 7 DLLs are byte-identical to the copies in 19 sibling production module bins** (`AccountInventoryDaemon`, `AchievementDaemon`, `ArenaDaemon01`, `CacheDaemon01`, `CacheGate`, `CraftDaemon`, `DuelbotDaemon`, `DungeonDaemon01`, `GameDaemon01`, `InfoGateDaemon`, `InfoGateDaemon - Copy`, `LobbyDaemon`, `LobbyGate`, `MarketDealerAgent`, `MarketDealerDaemon`, `MarketReaderAgent`, `MarketReaderDaemon`, `PostOfficeDaemon`, `RankingDaemon`) and to the `analysis/orig` copies in the sibling `C:\serverside_re\*` repos. There is **no ArenaLobby-specific DLL** — these are shared infrastructure.

### Reimplemented DLLs in sibling repos

- `XmlReader_sv64.dll` reimplementations exist but are **NOT byte-identical** to the original `db1d483b…`. Examples: `C:\serverside_re\ranking\XmlReader_sv64\build\…` and `…\ranking\release\…` = `e87a6092abe786544ad3ec3bd8bfa82ff1911c2f62ef2b803f08081086b2f5fe`; `…\accountinventory\XmlReader_sv64\build\…` = `bafd255c…`; `…\postoffice\…\build\…` = `39e114c2…`.
- `bsConsole_sv64.dll` reimplementations likewise differ: original `7154ed67…`; `…\ranking\bsConsole_sv64\build\…` and `…\ranking\release\…` = `804f8ace…`; `…\accountinventory\…\build\…` = `1e03065a…`; `…\cache\…\build\…` = `03ad5900…`; `…\marketreaderagent\…\build\…` = `b6740800…`.
- `GeoData_sv64.dll`, `StsMsgSrv64.dll`, `ggauth64_53.dll`, `ncguardserver64.dll`, `dbghelp.dll` — **no reimplementation found** in `C:\serverside_re\*` (only original copies).

### Export surfaces (exact)

| DLL | Named exports (ordinals) |
|---|---|
| `XmlReader_sv64.dll` | 7: `CreateXmlConfigReader`, `CreateXmlReader`, `DecodeFromConfigPacket`, `DestroyXmlConfigReader`, `DestroyXmlReader`, `EncodeToConfigPacket`, `GetInterfaceVersion` |
| `bsConsole_sv64.dll` | 3: `CreateConsoleWindow`, `DestroyConsoleWindow`, `GetInterfaceVersion` |
| `GeoData_sv64.dll` | 3: `CreateGeoDataProcessor`, `DestroyGeoDataProcessor`, `GetInterfaceVersion` |
| `StsMsgSrv64.dll` | 2: `CreateStsMsg`, `CleanUpStsMsg` |
| `ggauth64_53.dll` | 3: `GetErrorItems`, `GlobalFunction`, `ObjectFunction` |
| `ncguardserver64.dll` | 0 named, 13 ordinal-only exports (1..13) |

**API-compatibility verdict:** every checked reimplementation of `XmlReader_sv64.dll` and `bsConsole_sv64.dll` has an **identical export name set and ordinal range** to the original (diff: "missing from reimpl: (none) / extra in reimpl: (none) / IDENTICAL export set: True"). They are valid drop-in *functional* replacements even though not byte-identical; for byte-exact reconstruction, copy from any sibling module bin or `analysis/orig`. The remaining five DLLs need reconstruction only if a from-scratch build is required; otherwise reuse the shared originals.

---

## 4. Production startup log (read-only)

Source: `D:\log\ArenaLobby\arena-lobby(20261129-102429,02144)20261129-10.log` — 637,035 bytes, 4,457 lines, mtime 2026-11-29 10:59:59.
Reproduce: `python C:\serverside_re\arenalobby\analysis\startup_log.py`.
Normalized sample: `analysis\startup_log_sample.txt` (834 lines; original line numbers preserved as `[NNNN]`).

Log line format (observed): `YYYY/MM/DD-HH:MM:SS.mmm,SourceFile.cpp,Line,(level),[tag], message`.
Tags seen in first 1,000 lines: `[config]` 38, `[datamanager]` 516, `[match]` 349, `[arenalobby-contents-rule-config]` 67, `[arena-lobby]` 18, `[session]` 4, `[chatting-channel]` 3, `[guild]` 3, `[arena-config]` 2.

### Complete startup sequence (in order)

1. **Lines 1–24 — config dump** (`DaemonConfig.cpp:132/141/144/148/156`): paths, then `internal-port: 21500`, `manage-port: 31500`, `alert-send-address: 127.0.0.1:21102`, `arena-lobby-id: 1`, `worker-thread: 0`, `dump-type: 2`, `chatting-server-port: 10254`, `chatting-server-client-port: 10241`, `chatting-server-address: 127.0.0.1`, `chatting-server-client-address: 172.17.86.194`, `chatting-server-enable: yes`, `chatting-server-bns-game-id: 54`, `ping-enable: yes`, `max-ping-interval: 30`.
2. **Lines 25–557 — DataManager band-index spam**: 516 lines of `DataManager.cpp:1018,(debug),[datamanager], loadHiddenFieldFromArenaMatchingRuleParameters; type: <n>, bandIndex: <n>[<lo>-<hi>], count: <n>` (types 1/4/8 seen; e.g. `type: 1, bandIndex: 59[133001-135000], count: 4`). All within ~4 ms (10:24:29.983 → .987).
3. **Lines 39–40 — daemon banner** (interleaved in the spam, `Daemon.cpp:483/484`):
   - `Starting, daemon: Blade&Soul OuterWorld ArenaLobby, version: 0.0.210.496, desc: Blade&Soul OuterWorld ArenaLobby`
   - `Network Configuration, daemon: Blade&Soul OuterWorld ArenaLobby, hostname: WIN-TCL813L8OKK, public: 0.0.0.0, internal: 172.17.86.194`
4. **Lines 558–559 — arena config list** (`ArenaConfigList.cpp:249,[arena-config], dump`): `arena-id:7801, attraction:duel, max-pc-size:8000, service-enable:1, removed:0`; `arena-id:7802, attraction:dungeon, …`.
5. **Lines 560–626 — contents-rule config dump** (`ContentsRuleConfigDefinition.cpp:860/861/871/874,(notice),[arenalobby-contents-rule-config]`, 67 lines): `client-version : 20-0, server-version : 24-1`, `reload-count : 0`, then queue/rating/`yes|no` options, e.g. `arena-duel-matching-queue-type : 1`, `arena-duel-1vs1-matching-delay : 3`, `arena-duel-3vs3-use-additional-rating : yes`, `arena-party-battle-occupation-war-enable : yes`, `arena-guild-combat-enable : no`, `arena-spectate-enable : yes`, min/max rating scores `130000`/`500000`.
6. **Lines 627–631 — outbound chatting-server socket** (`port-id:3`):
   ```
   627 Port.cpp:648        [session]           created, port-id:3, session-id:300000001, session:000000000DB60000
   628 ChattingServerChannel.cpp:121 [chatting-channel] connected, Session(0x300000001)
   629 ChattingServerChannel.cpp:230 [chatting-channel] send server id, gamed-id:54, server-id:20001
   630 ChattingServerChannel.cpp:196 [chatting-channel] HandleChattingGame_A2G_PROTOCOL_VERSIONNotify, protocolVersion :65537
   631 Session.cpp:431      [session]           connect to, port id: 3, id:300000001, this:000000000DB60000, ip:127.0.0.1, port:10254
   ```
   i.e. ArenaLobby connects **as a client** to the ChattingServer at `127.0.0.1:10254`, identifying itself with game id 54 and server id 20001; peer replies protocol version 65537 (0x10001).
7. **Lines 632–634 — ready**:
   ```
   632 ArenaLobby.cpp:586 [arena-lobby] network initialize ok.
   633 ArenaLobby.cpp:612 [arena-lobby] start
   634 Daemon.cpp:530    [arena-lobby] start, daemon: Blade&Soul OuterWorld ArenaLobby, version: 0.0.210.496, loading time: 1093
   ```
   Total load time **1093 ms**.
8. **Lines 635–823 — periodic matching-queue ticks**: 349 `[match]` lines, 5 queue types on ~3 s cadence: `run duel rating match queue(1vs1|3vs3), matched:0, elapsed:0..2ms`; `run dungeon match queue, matched:0`; `run party-battle rating/unrated match queue(occupation-war), matched:0, elapsed:0..2ms`.
9. **Lines 824–829 — first inbound peer on the internal port** (`port-id:1`), at 10:26:35.026:
   ```
   824 Port.cpp:648                  [session]     created, port-id:1, session-id:100000001, session:0000000008D40000
   825 ArenaLobbySessionHandler.cpp:78 [arena-lobby] accepted, session:0x100000001, ip:172.17.86.194
   826 Session.cpp:471               [session]     accepted from, port id: 1, session id:100000001, this:0000000008D40000, ip:172.17.86.194, port:59612, socket:0000000000000770
   827-829 ArenaAttraction.cpp:1268 [guild]        UpdateGuildCombatInfo, success, Init, attraction:2, sequenceNo:1, guildId:4|5|6, seasonContentsType:8, flagBearerPcDbId:0x56|0x5d|0xab, ratingScore:130000
   ```
10. **Line 834 onward — keepalive**: `ArenaLobbySessionHandler.cpp:2130,[arena-lobby], ping received, session-id:100000001, daemon-type:0, daemon-id:7801, count:1`, repeating every ~10 s (count 1..11 within the first 1,000 lines). `daemon-id:7801` matches the `arena-id:7801 (duel)` config, i.e. the peer is the ArenaDaemon (duel) on port 21500.

### Sockets / ports observed

| Port | Direction | Role | Evidence |
|---|---|---|---|
| 21500 | listen | `internal-port` — daemon-to-daemon, `port-id:1` | config line 7; session accept lines 824–826 |
| 31500 | listen | `manage-port` | config line 8 |
| 10254 | outbound connect to 127.0.0.1 | ChattingServer, `port-id:3` | config line 16; lines 627–631 |
| 10241 | configured (client-side chatting port) | `chatting-server-client-port` | config line 17 |
| 21102 | outbound | `alert-send-address` | config line 9 |
| 59612 | remote ephemeral | source port of the peer at 172.17.86.194 | line 826 |

Peers connected within first 1,000 lines: **ChattingServer** (127.0.0.1:10254, server-id 20001, gamed-id 54) and one **internal daemon peer** (172.17.86.194:59612 → internal port 21500, session 100000001, daemon-id 7801). No other peers in that window.

### Key log format strings (templates recovered from output)

```
DaemonConfig.cpp:132 "(debug),[config], ==== <section> ===="
DaemonConfig.cpp:141 "(debug),[config], <int-option> : <int>"
DaemonConfig.cpp:144 "(debug),[config], <bool-option> : yes|no"
DaemonConfig.cpp:148 "(debug),[config], <address-option> : <ip>"
DaemonConfig.cpp:156 "(debug),[config], <path-option> : <path>"
Daemon.cpp:483   "Starting, daemon: <name>, version: <ver>, desc: <desc>"
Daemon.cpp:484   "Network Configuration, daemon: <name>, hostname: <host>, public: <ip>, internal: <ip>"
Daemon.cpp:530   "start, daemon: <name>, version: <ver>, loading time: <ms>"
DataManager.cpp:1018 "loadHiddenFieldFromArenaMatchingRuleParameters; type: %d, bandIndex: %d[%d-%d], count: %d"
ArenaConfigList.cpp:249 "dump, arena-id:%d, attraction:%s, max-pc-size:%d, service-enable:%d, removed:%d"
ContentsRuleConfigDefinition.cpp:860 "client-version : %s, server-version : %s"
ContentsRuleConfigDefinition.cpp:861 "reload-count : %d"
ContentsRuleConfigDefinition.cpp:871 "<int contents-rule option> : %d"
ContentsRuleConfigDefinition.cpp:874 "<bool contents-rule option> : yes|no"
Port.cpp:648      "created, port-id:%d, session-id:%lld, session:%p"
Session.cpp:431   "connect to, port id: %d, id:%lld, this:%p, ip:%s, port:%d"
Session.cpp:471   "accepted from, port id: %d, session id:%lld, this:%p, ip:%s, port:%d, socket:%p"
ChattingServerChannel.cpp:121 "connected, Session(0x%llx)"
ChattingServerChannel.cpp:230 "send server id, gamed-id:%d, server-id:%d"
ChattingServerChannel.cpp:196 "HandleChattingGame_A2G_PROTOCOL_VERSIONNotify, protocolVersion :%d"
ArenaLobby.cpp:586 "network initialize ok."
ArenaLobby.cpp:612 "start"
ArenaLobbySessionHandler.cpp:78   "accepted, session:0x%llx, ip:%s"
ArenaLobbySessionHandler.cpp:2130 "ping received, session-id:%lld, daemon-type:%d, daemon-id:%d, count:%d"
ArenaAttraction.cpp:1268 "UpdateGuildCombatInfo, success, Init, attraction:%d, sequenceNo:%d, guildId:%d, seasonContentsType:%d, flagBearerPcDbId:0x%x, ratingScore:%d"
DuelMatchingQueue.cpp:846  "run duel rating match queue(1vs1), matched:%d, elapsed:%dms"
DuelMatchingQueue.cpp:989  "run duel rating match queue(3vs3), matched:%d, elapsed:%dms"
DungeonMatchingQueue.cpp:339 "run dungeon match queue, matched:%d"
PartyBattleFieldMatchingQueue.cpp:818  "run party-battle unrated match queue(occupation-war), matched:%d, elapsed:%dms"
PartyBattleFieldMatchingQueue.cpp:1356 "run party-battle rating match queue(occupation-war), matched:%d, elapsed:%dms"
```

---

## 5. Reproduction quick reference

```powershell
# 0) environment
python --version                       # Python 3.11.9
python -c "import pefile; print(pefile.__version__)"   # 2024.8.26

# 1) PE headers / imports / version resources
python C:\serverside_re\ranking\analysis\pe_image.py        # helper library (not a CLI)
python C:\serverside_re\ranking\analysis\inspect_imports.py # shows the technique on a dumped image
python C:\serverside_re\arenalobby\analysis\pe_headers.py   # -> analysis\pe_headers.txt

# 2) strings with RVAs and filtered subsets
python C:\serverside_re\ranking\analysis\extract_strings.py D:\service\ArenaLobby\bin\ArenaLobby.exe C:\serverside_re\arenalobby\analysis\strings_with_rva.txt
python C:\serverside_re\arenalobby\analysis\filter_strings.py

# 3) DLL hashes and exports
python C:\serverside_re\arenalobby\analysis\dll_hashes.py
python C:\serverside_re\arenalobby\analysis\dll_exports_compare.py

# 4) production log normalization
python C:\serverside_re\arenalobby\analysis\startup_log.py
```

All scripts are read-only with respect to `D:\service`; none of them executes a binary from there.

---

## 6. Bottom line for reconstruction

- `ArenaLobby.exe` is a **packed PE32+ console daemon** (`.text/.rdata/.data` raw size 0, payload in `.bns1`, TLS callbacks). Static on-disk strings/format strings are unrecoverable; all behavioral evidence comes from the import table, version resources, config XML, and the production log.
- It is a **Blade & Soul "OuterWorld ArenaLobby" service**, version **0.0.210.496**, NCSoft, built 2017-06-20.
- It has **no exports**, and it **does not statically import** the six named game DLLs; they are dynamically loaded plugin-style objects (`CreateXxx`/`DestroyXxx`/`GetInterfaceVersion`).
- The seven DLLs in `ArenaLobby\bin` are **all standard, byte-identical shared files** — nothing unique to reconstruct there. `XmlReader_sv64` and `bsConsole_sv64` already have **API-identical reimplementations** in sibling repos; the other five have no reimplementation and should be copied verbatim from a sibling bin for fidelity.
- Startup: load config → DataManager hidden-field/band tables (516 lines) → arena/contents-rule dumps → connect to ChattingServer `127.0.0.1:10254` (game 54 / server 20001) → `network initialize ok` → `start` in **1093 ms** → listen on `internal-port 21500` / `manage-port 31500` → accept first internal daemon peer and exchange 10 s pings.
