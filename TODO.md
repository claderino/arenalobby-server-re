# TODO — ArenaLobby reconstruction

## Verified / done

- C++17 rebuild with byte-identical `--version` (484 bytes), 630/630 startup-log parity.
- Config/data loaded and printed with original file/line/tag fidelity; `release/` ships 19 files with 15 SHA-256-identical config/data files.
- Session layer: full game/arena hello (4/4 byte-identical), ping cmd 110, auth failures, cmd 4/6/7, eight match request failure replies (9/9 byte-identical total).
- Outgoing A2G chatting handshake: hello, protocol-version notify, 20 s keepalive.
- Captured and implemented the room-create broadcast to arena peers (`14000800791e0000000000000000000000000000`).
- `RoomState` + `MatchQueueState` best-effort success transitions compiled in.

## Open items

1. **Populated room-create packet** — all synthesized CreateRoom variants (both recovered formats) leave `Room::team-count=0` and do not add members. Need a real game→ArenaLobby room-create request with members, or the exact decoder field mapping for team/member counts (`sub_2BAD0` first `FUN_44B350` result).
2. **Byte-verify success replies** — `MatchQueueState` success replies and `BroadcastMatchResult` (cmd 9 guess) are UNVERIFIED. Capture a real match request + matchResult pair on the private ports and diff against the reconstruction.
3. **Remaining RoomTask/ArenaMatchingQueue transitions** — arena reservation, rating-band movement, match-result broadcast fields; only the first room-create notification is captured.
4. **A2G deeper commands** — only protocol-version (cmd 7) is handled; AUTHENTICATE_USER (cmd 3) and AUTHENTICATE_GUILD (cmd 8) are documented but unimplemented.
5. **Window mode** — rebuilt bsConsole DLL may have cosmetic control-strip differences (see sibling notes); not pixel-compared.

## Where to look

- `analysis/REPORT_handlers.md` — recovered command tables and wire formats.
- `analysis/REPORT_matching.md`, `analysis/ORACLE_SUCCESS.md` — queue/broadcast findings and patched-oracle results.
- `tests/verify_*.py` — differential harnesses to re-run after any source change.
