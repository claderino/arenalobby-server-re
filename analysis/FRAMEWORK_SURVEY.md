# ArenaLobby reconstruction - reusable framework survey

Scope: study-only. No binary was executed for this survey. `D:\service` was read
(listings, config text, hashes, live process title/PID only); nothing there was
written, stopped or restarted. Python 3.11 / PowerShell were used only for
read-only enumeration. All source paths below are under `C:\serverside_re`.

## 1. Sibling survey

Sources: each repo's `SUMMARY.md` and `SUGGESTIONS.md`/`suggestions.md`; source
tree counts computed from non-`analysis`, non-`tests`, non-`.git` `*.cpp/*.h/*.c`
files (`Get-ChildItem -Recurse | Measure-Object -Line`). Ports are the production
values stated in those documents. "BloodLib variant" is a file-hash comparison of
each repo's `src/BloodLib` against `craft/CraftDaemon/src/BloodLib`.

| repo | daemon / version | ports (production) | framework | listen / outgoing / DB / XML data | source tree |
|---|---|---|---|---|---|
| ranking | RankingDaemon 0.0.210.92 | 22501 game, 22502 infogate, 32500 manage | BloodLib "ranking" variant (AlertSender.h, Memory*, LogNetwork*, Db, ThreadFreePacketPump; 14 files differ from craft) | 3 listen / no peer connect / RankingDB (285 SPs) / `RankingRewardGroupData.xml`, two list XMLs | 99 files, 17,289 lines |
| accountinventory | AccountInventoryDaemon 0.0.210.314 | 21700 lobby, 21701 world, 31700 manage | BloodLib "early" variant from achievement (55 files differ from craft; no framework Db.h, no ThreadFreePacketPump; adds AlertSender.h, LogNetwork*, Memory*) | 3 listen / NP gateway (StsMsgSrv) / GameWarehouseDB (43 SPs) / config + iplist XML | 94 files, 16,598 lines |
| achievement | AchievementDaemon 0.0.210.567 | 22200 game, 32200 manage | BloodLib "early" variant (55 files differ from craft; same extra files as accountinventory) | 2 listen / no peer connect / AchievementDB / many `data/*.xml` tables | 112 files, 21,752 lines |
| cache | CacheDaemon 0.0.210.828 (Garena) | 20201 game cache, 20202 economy relay | BloodLib "early" variant (55 files differ from craft) | 2 listen / no peer connect / BlGame01 (248 SPs extracted) / config only; DataReader kept for parity | 97 files, 25,294 lines |
| cachegate | CacheGate 0.0.210.400 | 20800 public listen; connects to 20202 of every peer in `cached-list.config.xml` | BloodLib outgoing variant from marketdealeragent (10 files differ from craft: ConfigOptions, Connection, Daemon(.h/.cpp), Network.h, Session(.h/.cpp), WindowConsole, XmlReader.h) | 1 listen / outgoing peers / **no DB** / peer-list XML | 60 files, 8,270 lines |
| channelchatting | ChannelChattingServer 1.0.0.37 | 10241 client, 10254 A2G, 20241 gate, 10255 watchdog, 10261 manage | **Not BloodLib** - own `ChatServer`/`ServerFramework` recovered from the shipped PDB; 2 IOCP pools | 5 listen / optional webgate/log/relay/UIC clients / no DB / `ChannelChattingServer.xml` | 85 files, 30,450 lines |
| craft | CraftDaemon 0.0.210.409 | 21000 world listen, 31000 manager listen, 20500 postoffice and 20800 cachegate **outgoing** | BloodLib **craft** variant = postoffice + `deferConnectLogs` + custom caption (only 4 files differ from postoffice: Connection.cpp, Session.h/.cpp, WindowConsole.cpp) | 2 listen / **2 outgoing** / CraftDB (27 SPs) / 4 recipe XMLs + gamed list | 65 files, 9,929 lines |
| duelbot | DuelBotDaemon 0.0.210.258 | 22400 internal, 32400 debug (normally closed) | BloodLib "duelbot" variant (14 files differ from craft; adds NativeConsole.cpp; no ConnectTo) | 1-2 listen / no peer connect / no DB / ~209 XML data files + AIAgentDLL | 66 files, 8,820 lines |
| marketdealer | MarketDealerDaemon 0.0.210.358 | 20300 agent, 30300 manager | BloodLib reader variant (11 files differ from craft; no ConnectTo) | 2 listen / no peer connect / MarketDB (53 SPs) / 2 tax-rate XMLs | 69 files, 12,421 lines |
| marketdealeragent | MarketAgent 0.0.210.380 (dealer mode) | 20600 world listen (20601/30600 configured but not bound); outgoing 20800 cachegate, 20500 postoffice, 20300 dealer | BloodLib outgoing variant (10 files differ from craft; `Session::ConnectTo`, `Port::CreateOutgoingSession`, `SendRawFields`) | 1 listen / **3 outgoing** / no DB / gamed-list XML | 63 files, 9,750 lines |
| marketreader | MarketReaderDaemon 0.0.210.353 | 20400 agent listen (30400 debug configured, not opened) | BloodLib reader variant (11 files differ from craft) | 1 listen / no peer connect / MarketDB (3 SPs) / none | 63 files, 9,352 lines |
| marketreaderagent | MarketAgent 0.0.210.380 (reader mode, same EXE as dealer agent) | 20700 world listen (20701/30700 not bound); outgoing 20400 MarketReaderDaemon | BloodLib outgoing variant (same as marketdealeragent) | 1 listen / **1 outgoing** / no DB / gamed-list XML | 63 files, 9,646 lines |
| postoffice | PostOfficeDaemon 0.0.210.367 | 20500 agent, 20501 world, 30500 manage (text console on the wire); outgoing 20800 cachegate | BloodLib **canonical** variant (4 files differ from craft; has ConnectTo, Db, ThreadFreePacketPump, AlertSender.cpp) | 2 packet listen + 1 text manage / **1 outgoing** / PostOfficeDB (12 SPs) / gamed-list XML | 68 files, 11,135 lines |

Framework-variant evidence (MD5 comparison of `src/BloodLib/*` vs craft):

```
postoffice\PostOfficeDaemon : differing=4 [Connection.cpp, Session.cpp, Session.h, WindowConsole.cpp]
marketdealeragent\MarketAgent: differing=10 [ConfigOptions.cpp, Connection.cpp, Daemon.cpp, Daemon.h, DaemonConfig.cpp, Network.h, Session.cpp, Session.h, WindowConsole.cpp, XmlReader.h]
cachegate\src               : differing=10 [same ten files]
marketdealer\MarketDealerDaemon: differing=11 [the ten + Port.cpp]
ranking\RankingDaemon       : differing=14 [the ten + LogFile.cpp, PipeConsole.cpp, UpdatePerfCounter.cpp]
duelbot\DuelBotDaemon       : differing=14 [the ten + LogFile.cpp, PipeConsole.cpp, UpdatePerfCounter.cpp; extra NativeConsole.cpp]
achievement / accountinventory / cache: differing=55 [early variant: extra AlertSender.h, LogNetwork.*, Memory*.cpp/.h; no Db.*, no ThreadFreePacketPump.*]
channelchatting             : no BloodLib directory at all
```

## 2. Best architectural match and copy recommendation

ArenaLobby facts read from `D:\service\ArenaLobby` (read-only):

* `bin/arena-lobby.config.xml`: `internal-port=21500`, `manage-port=31500`,
  `alert-send-address=127.0.0.1:21102`, `arena-lobby-id=1`,
  `chatting-server-enable=yes`, `chatting-server-address=127.0.0.1`,
  `chatting-server-port=10254` (game-server side, A2G),
  `chatting-server-client-port=10241` (client side),
  `chatting-server-bns-game-id=54`, `signature=BNS-CHATTING-START`, plus
  matching-queue limits (`max-waiting-queue-count=10000`, reserve/cancel
  timeouts, desired member counts for 3 party-battle types).
* `config/arena-lobby-iplist.xml`: gamed/arenad peers with ids 7801/7802.
* `config/arena-lobby-arenalist.xml`: arena ids 7801 (duel) / 7802 (dungeon).
* `bin/csauth3.cfg` (ODBC cert), `data/`: 10 XML data tables.
* Live process 2144 has `MainWindowTitle = "BnS Console"` (read-only query).
* Private test copy in `tests/orig_run` uses 21600/31600, alert 22102 and
  chatting ports 10354/10341 with `chatting-server-enable=no`.
  `tests/probe_hello.py` sends a **fragmented** frame `[u16 len][u16 cmd][u32 flag][fields]`,
  so the framework's `FragmentPacket` support matters.

**Recommendation: start from `craft`** (`C:\serverside_re\craft\CraftDaemon`).
It is the only sibling that simultaneously has two listening ports (world +
manager), multiple outgoing peer channels (cachegate + postoffice), an ODBC DB,
XML data loading, timers and the AlertSender needed by `alert-send-address`.
Its framework is only 4 files away from the canonical `postoffice` framework,
so postoffice can supply the original-style behaviour where craft customised it.

Copy exactly these source directories:

1. `craft/CraftDaemon/src/BloodLib/*.cpp|*.h` -> `arenalobby/ArenaLobby/src/BloodLib/`
   (IOCP, packets, log, config, timers, Db, AlertSender, consoles, crash handler).
2. `craft/CraftDaemon/src/Craft/{App.h,App.cpp,CraftConfig.h,CraftConfig.cpp,CraftDaemon.cpp}`
   -> `arenalobby/ArenaLobby/src/ArenaLobby/` as **templates only** (rename classes
   to `ArenaLobbyApp`, `ArenaLobbyConfig`, `ArenaLobbyDaemon`).
3. `postoffice/PostOfficeDaemon/src/BloodLib/WindowConsole.cpp` over the copied
   craft one (ArenaLobby's live caption is `BnS Console`, not craft's
   `<description> <version>`).
4. `postoffice/PostOfficeDaemon/XmlReader_sv64/src/` ->
   `arenalobby/XmlReader_sv64/src/` and `postoffice/PostOfficeDaemon/bsConsole_sv64/src/`
   -> `arenalobby/bsConsole_sv64/src/` (buildable DLL sources; use the rebuilt
   ABI-compatible DLLs, never the production DLL, see known traps below).
5. For ArenaLobby's job/queue layer, take the *pattern* (not verbatim classes)
   from `ranking/RankingDaemon/src/Ranking/JobContext.{h,cpp}` (the `Job`
   base with `Initialize/verifyParameter/handleJob` and typed reply helpers),
   `marketdealer/MarketDealerDaemon/src/MarketDealer/{Jobs.h,Jobs.cpp,Channels.h}`
   (`RawPacketReader` for repeat blocks), and
   `achievement/AchievementDaemon/src/DataReader/*.{h,cpp}` or
   `ranking/RankingDaemon/src/DataReader/*.{h,cpp}` for XML table loaders.
6. Config/data seeds from the read-only production install:
   `arena-lobby.config.xml`, `ContentsRule.arenalobby.config.xml`,
   `arena-lobby-iplist.xml`, `arena-lobby-arenalist.xml` and all 10 `data/*.xml`.
   Keep shipped configs byte-identical; use a placeholder cert for source.

Path/config fixes required after copying:

* `ConfigOptions.cpp`/`DaemonConfig.cpp`/`XmlReader.h::DaemonConfigData`: craft
  still carries postoffice's 23-option `XmlConfigDef` table and 0x58-byte packed
  struct, and `DaemonConfig::Load` hardcodes `postofficed.config.xml` / module
  `postofficed`. Replace with ArenaLobby's option table (names/offsets/types/
  group headers recovered from the runtime image, as every sibling did) and
  `arena-lobby.config.xml` / module `arena-lobby`. ArenaLobby has ~34 options
  including `alert-send-address`, `chatting-server-*`, `arena-lobby-id` and the
  matching-queue settings, so the struct size grows past 0x58.
* `craft::Config` parses XML with `std::ifstream`, not `XmlReader_sv64.dll`.
  Switch to `blood::DaemonConfig::Load` + `IXmlReader` for log/ABI fidelity, or
  keep the simple parser only as a bootstrap harness.
* `AlertSender.cpp` hardcodes prefix `L"RankingDaemon"`; change to
  `L"ArenaLobby"` and call `AlertSender_Open` with the parsed
  `alert-send-address` (host:port split) during `initLog`/`onStart`.
* `WindowConsole.cpp`: restore postoffice's caption rule (`BnS Console`) as
  above; check font/registry key and control strip against a captured window.
* `DaemonMain()` in `BloodLib/Daemon.cpp` prints a hardcoded
  `PostOfficeDaemon`/market-reader version table. Craft avoids it by handling
  `--version` in `wmain` before `DaemonMain`; do the same for ArenaLobby and
  recover the exact banner from a private copy of the original later.
* `Daemon.h` identity virtuals (`GetServiceName`, `GetLogTag`, `GetName`,
  `GetDescription`), `SOURCE_FILE(...)` names and every `LOG` line number must
  be changed to ArenaLobby's originals (recover from decompilation/log files).
* `craft::Config` reads `cert` from config; ArenaLobby's production install uses
  `bin/csauth3.cfg` and has no `cert-file` option in the XML. Point `Db::Init`
  at that file (test config must use a raw ODBC string to an `*_RE` DB).
* `config/` file names change from `gamed-list.config.xml` to
  `arena-lobby-iplist.xml` + `arena-lobby-arenalist.xml`; `data/` holds the 10
  matching XMLs. Ports change from 21000/31000/20500/20800 to
  21500/31500/21102/10254/10241 (test offsets 21600/31600/22102/10354/10341).
* Framework pitfalls carried by all siblings (from their SUGGESTIONS.md):
  session ids start at 1; `TimerQueue::Add()` is one-shot (re-add with
  `interval - resolutionMs`); `Packet_Decompose` already consumes the command
  field (do not add a leading `h`); console media must be registered in
  `initLog` before `PrintAll`; `LogWriteV` must not eat tag/func for non-`[%s]`
  formats; bind every ODBC parameter with its own `SQLLEN`; the `/O2` build has
  a session-teardown UAF with `worker-thread>1`, so use 1 for e2e tests.

## 3. Recommended-sibling framework in detail (craft / canonical postoffice BloodLib)

Public APIs (all in `namespace blood`; headers are self-documenting, paths
relative to `craft/CraftDaemon/src/BloodLib`):

| concern | files | public API |
|---|---|---|
| common types / logging macros | `BloodLib.h` | `u8/u16/u32/u64/i8..i64`, `kMaxPacketSize=4000`, `SOURCE_FILE(name)`, `LOG(level,line,...)`, `LOG0`, `CRASH`, `CRASH_NOLOG`, `RefCntObject::AddRef/Release`, `Assert_FailW/A`, `DaemonMillis()`, `IpToWideString()` |
| daemon base + process entry | `Daemon.h`, `Daemon.cpp` | `Daemon::Instance`, virtual identity (`GetServiceName/GetLogTag/GetName/GetDescription`), `GetTimerInterval/GetTimerMaxTime/GetWorkerThreadCount`, lifecycle `initLog/initialize/initNetwork/onStart/shutdown/reload/cooldown`, `start(Console*,bool)`, `run()`, `timerLoop`, `selectNetworkAddresses`, `readVersion`, `State/SetState`, `Version`, `StopEvent/RequestStop`, `ConfigPath/SetConfigPath`, `ExeDirectory`, `PublicAddress/InternalAddress`, `Timers`, `GetConsole/GetLog/GetConfig`; `DaemonMain(Daemon*,argc,argv)` handles `--version` pre-console and (only with a console) `--help/--text/--window/--install/--uninstall/--conf=`; `CreateConsole(runMode)` (0 service, 1 text, 2 window) |
| config / XmlConfigDef | `DaemonConfig.cpp`, `ConfigOptions.cpp`, `XmlReaderLib.cpp`, `XmlReader.h` | `XmlConfigDef` (40-byte ABI: `offset,name,type,flags,default,description`), `IXmlReader/IXmlDoc/IXmlElement/IXmlNode/IXmlFileIO/IXmlConfigReader` vtables, `XmlReader_Open/CheckVersion/Close` (`XmlReader_sv64.dll`, required version `13`), `DaemonConfig::Load(configPathOrFile, XmlReaderApi*)`, `PrintAll()`, `RootPath/DataPath/CertFile/LogPath/ConfigPath/WorkerThread/ManagePort/...`, `RawData()` |
| network | `Network.h`, `Network.cpp`, `Port.cpp`, `Listener.cpp`, `Connection.cpp`, `NetworkInternal.h` | `Network::Create/Instance/Initialize(workerCount)/Finalize/OpenPort(id,listenPort,type,manager,maxSessions)/StartPort/StopPort/FindPort/SetFailedEventHandler`, `WideToInetAddr`; `Port::Initialize/Start/Stop/CreateSession/CreateOutgoingSession/RemoveBySession/RemoveSession`, ids 1..24 (0 listen port = outgoing-only); `Listener::Initialize/PostAccept/CompleteAccept`; `Connection::ConnectAndAssociate/CompleteAsyncConnect/AsyncRecv/AsyncSend` |
| sessions / channels | `Session.h/.cpp`, `SessionBuffer.cpp`, `Channel.h/.cpp`, `RefCntObject.cpp`, `DelayedRelease.*` | `Session::OnAccept`, `InitOutgoing`, `ConnectTo(address,port,reconnect,channelFile,channelValue)`, `StartRecv`, `Close(force)`, `RemoveFromPort`, `SetFragmentConcatenater`, static `SendFmt/SendPacket/SendPacketPtr/SendRawFields/GetBoundChannel`, `deferConnectLogs` (craft-only); `Channel::Bind/Detach/GetSession/SendFmt/SendPacketPtr/CloseSession/GetChannelValue`; `ChannelManager::OnAccept/OnConnect/OnClose/PacketHandler`; `PacketHandlerFn = bool(*)(Session*,Packet*)` |
| packet engine / fields | `Packet.h/.cpp`, `PacketBuffer.h/.cpp`, `PacketFormat.h/.cpp`, `PacketUtil.h/.cpp`, `FragmentPacket.h/.cpp` | `Packet_Init/GetSize/GetCommand/GetFree/GetEnd/BeginAppend/NewBuffer/ComposeAt/AddBytes/Advance/Decompose/Release/Finalize/CopyBody`; `PacketComposer(command,fmt,startIndex)` with `NewBuffer/Compose/BeginRepeat/EndRepeat/Finalize/EnsureFree`; `PacketBuffer::Acquire/Fields/End/FreeSize`, 4000-byte wire max; `ComposeFormat(V)/DecomposeFormat(V)` mini-language (`cQ`=u8, `hEU Cu`=u16, `id`=u32, `f`=float, `q`=u64, `o`=16B, `s`=UTF-16, `bK`=counted bytes, `P`=property, `C...;`=repeat); fragmentation header `[u16 len][u16 cmd][u32 total/flag]` |
| jobs / timers | `Timer.h/.cpp`, `ThreadFreePacketPump.*`, `Thread.h/.cpp`, `IoWorkerThread.cpp` | `Timer::HandleEvent/SetTime/GetTime`, `TimerQueue::Initialize/Update/Add/Remove/Finalize`, `DaemonTimers()`, `ThreadManager::Init/Start/Stop/StopAll/Finalize`, `EventObject::EventClass/HandleEvent/OnFailedEvent`, `IoWorkerThread`; job objects are application-layer (`ranking/.../JobContext.h`, `marketdealer/.../Jobs.h`), not framework classes |
| log | `Log.h/.cpp`, `LogBuffer.cpp`, `LogMedia.cpp`, `LogFile.cpp`, `PipeConsole.cpp`, `WindowConsole.cpp`, `WinServiceConsole.cpp` | `LogWrite/LogWriteV/LogWrite0`, `LogLevelName`, `Log::Init/AddMedia/FlushAndStop/SignalFlush/Flush`, `LogMedia::WriteLog/WriteRecord/Levels`, `LogFile(tag,logPath,startTime,pid)`, `LogBuffer` binary layout (first 0x8E bytes shared with `bsConsole_sv64.dll`) |
| DB | `Db.h/.cpp` | `Db::Init(connectionString)/CloseAll/AcquireTransaction(dbId)/ReleaseTransaction/TimestampToTime/TimeToTimestamp/ConnectionString`; `DbTransaction::Prepare/BindParam/BindCol/Execute/Fetch` |
| alerts / crash | `AlertSender.cpp`, `CrashHandler.cpp`, `UpdatePerfCounter.cpp` | `AlertSender_Startup/Shutdown/Open(ip,port)`, `Assert_FailW/A`, `CrashHandler_Init(logPath,dumpType)`, `StartPerfCounters/StopPerfCounters/SetPerfCounterValue` |

`main()` shape (from `craft/CraftDaemon.cpp` + `BloodLib/Daemon.cpp`):

```
int wmain(argc, argv) {
  Daemon* d = craft::CreateDaemon();           // ctor sets version_, builds App
  if (--version) { print banner; return 0; }   // pre-console, exact text per daemon
  return blood::DaemonMain(d, argc, argv);
}
DaemonMain:
  SetConfigPath(ExeDirectory()); AlertSender_Startup();
  runMode = GetConsoleWindow() ? 2 : 0;        // no console => service, args ignored
  if (console) parse --text/--window/--conf=..., --install/--uninstall, --help
  Console* c = CreateConsole(runMode);
  bool ok = d->start(c, runMode==0); AlertSender_Shutdown(); return ok?0:1;
Daemon::start: CrashHandler_Init, new Log+Init, console->Open(), run() or service wrapper
Daemon::run:
  stopEvent, title "BnS Console", state=3 STARTING
  initLog()  -> config load, console media, LogFile media
  selectNetworkAddresses(); log lines 483/484
  initialize() -> data + DB load
  create TimerQueue + Network::Initialize(workers)
  initNetwork() -> (craft: no-op)
  onStart() -> open listen ports (1 world, 2 manager), open outgoing ports (3 postoffice, 4 cachegate), hellos, timers, "ready"
  state=4 RUNNING, log start/loading time, StartPipeConsole, StartPerfCounters
  timerLoop(): wait stopEvent(interval); timers->Update(); DelayedRelease.Flush; Log.Flush
  shutdown(): StopPort, Db::CloseAll, Finalize; log stop; SetState(1)
```

Craft's `onStart()` is the exact template for ArenaLobby: `net->OpenPort(id, 0, 2, mgr, max)`
to create outgoing-only ports, `Port::CreateOutgoingSession(&sid, addr, port, option)`,
`s->ConnectTo(ip, port, true, L"ChannelFile.cpp", wid)`, a bounded wait for the
hello (`for 50 x Sleep(100)`), then `OpenPort(id, listenPort, 2, mgr, max)` +
`StartPort(id)` for the internal and manage ports. For ArenaLobby add the two
chatting-server outgoing channels (A2G 10254 and client 10241) and the
gamed/arenad peers from `arena-lobby-iplist.xml`, and attach the matching-queue
state to the internal-port channel manager.

### File-by-file reuse plan for ArenaLobby

| source file (from) | destination | action |
|---|---|---|
| `craft/.../src/BloodLib/BloodLib.h`, `Log.h/.cpp`, `LogBuffer.cpp`, `LogMedia.cpp`, `LogFile.cpp`, `RefCntObject.cpp`, `DelayedRelease.*`, `Thread.*`, `IoWorkerThread.cpp`, `Timer.*`, `Packet*.cpp/.h`, `FragmentPacket.*`, `Channel.*`, `Session.*`, `SessionBuffer.cpp`, `Network.*`, `Port.cpp`, `Listener.cpp`, `Connection.cpp`, `CrashHandler.cpp`, `UpdatePerfCounter.cpp`, `PipeConsole.cpp`, `WinServiceConsole.cpp`, `ConsoleDllLib.cpp`, `BsConsole.h`, `XmlReaderLib.cpp`, `XmlReader.h`, `AlertSender.cpp`, `Db.*` | `arenalobby/ArenaLobby/src/BloodLib/` | copy verbatim; later adjust AlertSender prefix, `Daemon.cpp` version banner, log line numbers |
| `craft/.../src/BloodLib/Daemon.h/.cpp` | same | copy; change version banner in `DaemonMain`, keep lifecycle/CLI |
| `craft/.../src/BloodLib/ConfigOptions.cpp`, `DaemonConfig.cpp` | same | rewrite table/struct for ArenaLobby's options and `arena-lobby.config.xml` |
| `postoffice/.../src/BloodLib/WindowConsole.cpp` | overwrite craft copy | caption `BnS Console` (verified on live PID 2144) |
| `craft/.../src/Craft/CraftConfig.{h,cpp}` | `src/ArenaLobby/ArenaLobbyConfig.{h,cpp}` | rename, add ArenaLobby options, print order/line numbers from original |
| `craft/.../src/Craft/App.{h,cpp}` | `src/ArenaLobby/ArenaLobbyApp.{h,cpp}` | rename; replace recipes/productions with arena/duel/dungeon matching queues, chatting-server channels, iplist peers; keep hello/ack and `RawPacketReader`-style decode |
| `craft/.../src/Craft/CraftDaemon.cpp` | `src/ArenaLobby/ArenaLobbyDaemon.cpp` | rename; 2 listen ports + N outgoing peers; alert address; `wmain` banner |
| `ranking/.../src/Ranking/JobContext.{h,cpp}` | `src/ArenaLobby/MatchingJob.{h,cpp}` | port the `Job` base (`Initialize/verifyParameter/handleJob`) and typed reply pattern |
| `marketdealer/.../src/MarketDealer/{Jobs.h,Jobs.cpp,Channels.h}` | `src/ArenaLobby/` (reference) | repeat-block decode helper and channel dispatch table pattern |
| `achievement/.../src/DataReader/*` | `src/DataReader/` | XML table loader pattern for the 10 `data/*.xml` matching tables |
| `postoffice/.../{XmlReader_sv64,bsConsole_sv64}/src/*` | `arenalobby/{XmlReader_sv64,bsConsole_sv64}/src/` | DLL sources, build with their own build.bat; ship rebuilt DLLs |

## 4. Build strategy (ready-to-use plan written to `analysis/proposed_build.bat`)

Verified toolchain from 2-3 sibling `build.bat` files (craft, postoffice,
marketdealeragent; cachegate additionally compiles `rc.exe` separately):

* `MSVC=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC\14.44.35207`
  with a `for /d` fallback to any `2022\*\VC\Tools\MSVC\*`.
* SDK include dirs from `C:\Program Files (x86)\Windows Kits\10\Include\<newest 10.0.*>\ucrt|um|shared`;
  libs from `...\Lib\<sdk>\ucrt\x64` and `...\um\x64`.
* Source glob: `set "CPPFILES=" & for /r "%SRC%" %%f in (*.cpp) do set "CPPFILES=!CPPFILES! "%%f""`.
* Flags: `cl /nologo /EHsc /std:c++17 /O2 /W3 /utf-8 /MT /Zc:wchar_t`
  `/D_CRT_SECURE_NO_WARNINGS /DUNICODE /D_UNICODE /DNOMINMAX /D_WIN32_WINNT=0x0601`,
  includes for MSVC/UCRT/UM/SHARED + `src\BloodLib`, `src\ArenaLobby`, `src\DataReader`,
  `/Fo<OUT>\\`, `/Fe:<OUT>\ArenaLobby.exe`, `/link /MAP:<OUT>\ArenaLobby.map`.
* Libraries: `ws2_32 iphlpapi odbc32 odbccp32 advapi32 version user32 gdi32 shell32 shlwapi ole32 winmm`
  (craft/postoffice use all but iphlpapi/winmm; ArenaLobby's import table lists
  `WINMM.dll` and `IPHLPAPI.DLL`, so include them).
* `analysis/cl.ps1` (ranking) is a *probe* helper, not the project build: it
  compiles individual files into `analysis\objs` with `/Od|/O2 /Z7 /std:c++17`,
  then links with `link.exe`; reuse it for oracle/differential harnesses.
* The plan file copies `arena-lobby.config.xml`, iplist/arenalist into
  `build\config\`, and `data\*.xml` into `build\data\`, mirroring craft.
  It is intentionally a PLAN: version resource and DLL copies are commented out
  until the original version banner/DLL ABI are verified.

## 5. `release/` layout and git convention (with evidence)

Release contents pattern (from `Get-ChildItem <repo>\release -Recurse -File`):

* Older/flat siblings (ranking, marketreader, marketdealer, marketreaderagent,
  marketdealeragent, postoffice): `<exe>`, `XmlReader_sv64.dll`,
  `bsConsole_sv64.dll`, `dbghelp.dll`, the byte-identical production config,
  plus data XMLs where the daemon uses them (and `csauth3.cfg` for agents).
* Newer siblings (accountinventory, achievement, cache, cachegate, craft, duelbot):
  `bin\` (exe, `.man`, config, rebuilt `bsConsole_sv64.dll`,
  `XmlReader_sv64.dll`, `dbghelp.dll`, `cert.example.cfg`, `start.bat`, optional
  unreferenced vendor DLLs for layout parity), `config\` (lists), `data\`
  (XML/AI tables). ArenaLobby should follow this newer pattern:
  `release/bin/ArenaLobby.exe`, `arena-lobby.config.xml`, `ArenaLobby.man`,
  rebuilt DLLs, `dbghelp.dll`, `csauth3.cfg`, `start.bat`;
  `release/config/arena-lobby-iplist.xml`, `arena-lobby-arenalist.xml`,
  `ContentsRule.arenalobby.config.xml`; `release/data/*.xml`.

Evidence that the pattern includes byte-identical configs and release==build:

```
craft config      30AA6FCF020731D3C9A9CB073B3210ED2B40536B4B716B52537AC3493CC2B20F
craft prod config 30AA6FCF020731D3C9A9CB073B3210ED2B40536B4B716B52537AC3493CC2B20F  SAME=True
craft release exe 9E31D43ACD01960E94D87699B1784AF5E8CB3DBD08382ACF2DFBCC8042517154
craft build exe   9E31D43ACD01960E94D87699B1784AF5E8CB3DBD08382ACF2DFBCC8042517154  SAME=True
postoffice config 432F528AF490E7FED7AC3874907F6F5F5B9480FCF0717BE0797FDEA81E6994B7
postoffice prod   432F528AF490E7FED7AC3874907F6F5F5B9480FCF0717BE0797FDEA81E6994B7  SAME=True
```

DLL sizes show why rebuilt DLLs must be shipped, not production ones:
production `bsConsole_sv64.dll` is 121,856 bytes in every install; siblings
ship rebuilt 182,784/185,344-byte versions, and `XmlReader_sv64.dll` is
2,037,760 bytes in production vs 217,600 rebuilt. accountinventory and
achievement both report crashes when the original console DLL is used with the
reconstructed log-record ABI.

Git convention (`git -C <repo> remote -v`, exact output):

```
origin  https://github.com/claderino/<name>-server-re.git (fetch)
origin  https://github.com/claderino/<name>-server-re.git (push)
```

Names and current branches:

```
ranking               claderino/rankingdaemon-server-re.git              master
accountinventory      claderino/accountinventory-server-re.git           master
achievement           claderino/achievement-server-re.git                main
cache                 claderino/cache-server-re.git                     main
cachegate             claderino/cachegate-server-re.git                  main
channelchatting       claderino/channelchatting-server-re.git            main
craft                 claderino/craftdaemon-server-re.git               main
duelbot               claderino/duelbotdaemon-server-re.git              master
marketdealer          claderino/marketdealerdaemon-server-re.git         main
marketdealeragent     claderino/marketdealeragent-server-re.git          master
marketreader          claderino/marketreaderdaemon-server-re.git         main
marketreaderagent     claderino/marketreaderagent-server-re.git          main
postoffice            claderino/postofficedaemon-server-re.git           main
```

For ArenaLobby the consistent name is
`https://github.com/claderino/arenalobby-server-re.git`
(or `arenalobbydaemon-server-re.git` if following the `*Daemon` suffix used by
ranking/craft/postoffice); branch `main`, remote `origin`, created with
`gh repo create claderino/<name>-server-re --public --source=. --remote=origin --push`.
`C:\serverside_re\arenalobby` is not yet a git repo.

## 6. Safety notes carried forward

* `D:\service` stays read-only; no production port (21500/31500) or production
  chatting port (10254/10241) may be bound by a test instance. Use the existing
  private `tests\orig_run` with 21600/31600/22102/10354/10341.
* Use a restored copy of the DB (not production), and a test cert containing
  only a raw ODBC connection string.
* Kill only test PIDs whose path is under `C:\serverside_re\arenalobby`; the
  production ArenaLobby PID 2144 must keep running.
* Before trusting any of this, recover ArenaLobby's own `XmlConfigDef` table,
  command tables and version banner from a read-only runtime snapshot (all
  production EXEs use the `.bns0/.bns1` packer, so on-disk `.text/.rdata` are
  empty) and keep log file/line/level/tag identical.
