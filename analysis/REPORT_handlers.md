# REPORT ArenaLobbySessionHandler / command table

Recovered from the in-memory unpacked image of `ArenaLobby.exe` (PID-private dump)
and Ghidra decompilation. The dispatcher is `sub_09610`:

```c
cmd = ((u16*)packet)[1];
if ((u16)(cmd-1) < 0x87 && table_0x4c9960[cmd] != 0) {
    if (cmd == 1) fragment_hello(...);          // sub_097B0
    else handler = table_0x4c9960[cmd](session, packet);
} else log(0, "ArenaLobbySessionHandler.cpp", 0x8f, "invalid command ...");
```

| cmd | RVA | handler | inferred from diagnostic |
|---|---|---|---|
| 1 | 0x97b0 | sub_97b0 | fragment hello recv, concatenate fail, session:0x%I64x |
| 4 | 0xa120 | sub_a120 | fragment InitializeGuildInfoListReq recv, concatenate fail, session:0x%I64x |
| 6 | 0xa7f0 | sub_a7f0 | HandleArenaLobbyArenaLobbyUpdateGuildInfoNotify, decompose failed, session:0x%I64x |
| 7 | 0xad90 | sub_ad90 | decompose clear guild combat play notify packet failed, session:0x%I64x |
| 10 | 0xaf00 | sub_af00 | decompose confirm arena packet failed, session:0x%I64x |
| 13 | 0xb1c0 | sub_b1c0 | decompose relay packet failed, session:0x%I64x |
| 14 | 0xb530 | sub_b530 | fragment relay recv, concatenate fail, session:0x%I64x |
| 16 | 0xb910 | sub_b910 | cannot invite unrated room; decompose failed, session:0x%I64x |
| 20 | 0xbbf0 | sub_bbf0 | set arena state failed; decompose failed, session:0x%I64x |
| 21 | 0xbdc0 | sub_bdc0 | cannot create room; decompose failed, session:0x%I64x |
| 25 | 0xc100 | sub_c100 | cannot reserve return to arenalobby; decompose failed, session:0x%I64x |
| 27 | 0xc760 | sub_c760 | cannot enter room; decompose failed, session:0x%I64x |
| 31 | 0xc230 | sub_c230 | cannot return to room; decompose failed, session:0x%I64x |
| 34 | 0xcc50 | sub_cc50 | cannot leave room; decompose failed, session:0x%I64x |
| 38 | 0xd260 | sub_d260 | cannot change match option; decompose failed, session:0x%I64x |
| 42 | 0xce80 | sub_ce80 | cannot delegate team leader; decompose failed, session:0x%I64x |
| 46 | 0xd090 | sub_d090 | cannot set room password; decompose failed, session:0x%I64x |
| 50 | 0xd810 | sub_d810 | cannot set room password; decompose failed, session:0x%I64x |
| 53 | 0xdab0 | sub_dab0 | cannot banish from room; decompose failed, session:0x%I64x |
| 56 | 0xdce0 | sub_dce0 | cannot ready to match; decompose failed, session:0x%I64x |
| 60 | 0xdea0 | sub_dea0 | cannot unready to match; decompose failed, session:0x%I64x |
| 64 | 0xe050 | sub_e050 | cannot match room; decompose failed, session:0x%I64x |
| 68 | 0xe280 | sub_e280 | cannot skip match; decompose failed, session:0x%I64x |
| 72 | 0xe430 | sub_e430 | cannot cancel matching; decompose failed, session:0x%I64x |
| 76 | 0xe600 | sub_e600 | cannot cancel match; decompose failed, session:0x%I64x |
| 79 | 0xe7b0 | sub_e7b0 | cannot ready to go to arena; decompose failed, session:0x%I64x |
| 83 | 0xe9d0 | sub_e9d0 | cannot decide to go to arena; decompose failed, session:0x%I64x |
| 88 | 0xeba0 | sub_eba0 | cannot retrieve waiting number req; decompose failed, session:0x%I64x |
| 91 | 0xed80 | sub_ed80 | cannot cancel waiting req; decompose failed, session:0x%I64x |
| 94 | 0xef60 | sub_ef60 | ArenaLobbySessionHandler.cpp |
| 96 | 0xf6c0 | sub_f6c0 | cannot reserve arena; decompose failed, session:0x%I64x |
| 97 | 0xf870 | sub_f870 | cannot reserve arena; decompose failed, session:0x%I64x |
| 100 | 0xf1d0 | sub_f1d0 | cannot reserve arena; decompose failed, session:0x%I64x |
| 101 | 0xf3d0 | sub_f3d0 | cannot reserve return to arena fail; decompose failed, session:0x%I64x |
| 102 | 0xfa10 | sub_fa10 | enter failed; decompose failed, session:0x%I64x |
| 103 | 0xfb70 | sub_fb70 | leave failed; decompose failed, session:0x%I64x |
| 104 | 0xfcb0 | sub_fcb0 | HandleArenaLobbyArenaLobbyRemoveArenaLobbyMemberReq failed; decompose failed, session:0x%I64x |
| 108 | 0xfe20 | sub_fe20 | chatting authenticate user result, ok; decompose failed, session:0x%I64x |
| 109 | 0x10020 | sub_10020 | chatting authenticate user result, fail; decompose failed, session:0x%I64x |
| 110 | 0x101c0 | sub_101c0 | ArenaLobbySessionHandler.cpp |
| 112 | 0x10300 | sub_10300 | cannot publish recruit arena dungeon member; decompose failed, session:0x%I64x |
| 115 | 0x104b0 | sub_104b0 | cannot cancel recruit arena dungeon member; decompose failed, session:0x%I64x |
| 119 | 0x10650 | sub_10650 | HandleArenaLobbyArenaLobbyReserveRecruitMemberToArenaOk; decompose failed, session:0x%I64x |
| 120 | 0x10a20 | sub_10a20 | HandleArenaLobbyArenaLobbyReserveRecruitMemberToArenaFail; decompose failed, session:0x%I64x |
| 121 | 0x10df0 | sub_10df0 | fail spectate game; decompose failed, session:0x%I64x |
| 125 | 0x110e0 | sub_110e0 | HandleArenaLobbyArenaLobbyReserveSpectatorToArenaOk; decompose failed, session:0x%I64x |
| 126 | 0x11300 | sub_11300 | HandleArenaLobbyArenaLobbyReserveSpectatorToArenaFail; decompose failed, session:0x%I64x |
| 127 | 0x115a0 | sub_115a0 | HandleArenaLobbyArenaLobbyListSpectateGameReq; decompose failed, session:0x%I64x |
| 130 | 0x118d0 | sub_118d0 | cannot move to arena; decompose failed, session:0x%I64x |
| 133 | 0x11ac0 | sub_11ac0 | cannot find arena session; decompose failed, session:0x%I64x |

## Notable wire formats (recovered from decompiled format strings)

- cmd 1 hello: fragment header `[u16 len][u16 cmd][u32 flag]` + `ii` (u32 version=56, u32 daemon-id).
- cmd 4 InitializeGuildInfoListReq: fragment header + `qi` (u64 guildInfoSeqNo, u32 guildInfoCount), reply `hh` cmd 4 / 5.
- cmd 110 ping: `hq` (u16 cmd, u64 count), reply cmd 0x6f with the same `q`.
- ChattingServer A2G dispatch `sub_167D0`: table at 0x4c9910, cmd<10, command bit 0x4000 masked.
  - cmd 1 AUTHENTICATE_USER, cmd 7 PROTOCOL_VERSION (`hi` format, u32 version), cmd 8 AUTHENTICATE_GUILD.
- Outgoing A2G hello: `[len=12][cmd=1][flag=6][u16 gamed-id=54][u16 server-id=20001]`;
  keepalive every 20 s: `[len=4][cmd=2][u16 0]`.
