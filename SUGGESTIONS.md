# SUGGESTIONS — techniques that paid off on ArenaLobby

Reusable lessons for reversing a sibling NCSoft daemon. All work used private copies on offset ports; `D:\service` was read-only.

## 1. Don't redo a sibling's work

- Compare `Get-FileHash` of every sibling EXE first. Identical binaries share behaviour; config selects the mode.
- Copy a proven BloodLib framework from the closest sibling (here `craft`/`postoffice`) instead of reconstructing IOCP, packets and logging from scratch.
- Read sibling `SUGGESTIONS.md` files: they contain the packer trick, ABI traps and log-fidelity rules that cost days to learn elsewhere.

## 2. Packed EXE → usable image

- On-disk `.text` raw size 0 (`.bns0/.bns1` packer). Start a **private** copy on test ports, then use `analysis/dump_process.py` (`OpenProcess(VM_READ)` + `ReadProcessMemory`) to dump the *unpacked* image and rebuild a PE (`analysis/pe_image.py`).
- Run Ghidra headless on the rebuilt PE (`analysis/run_ghidra.ps1`); export all functions into one `decomp/unknown.c`. Even imperfect pseudo-C is enough to recover log strings, format literals and dispatch tables.

## 3. Logs are the best oracle

- Production/private logs give exact `__FILE__`, line, level, tag and format strings. Replicate them literally; diff normalized logs (timestamps, pointers, ports, run paths) to find behavioural gaps fast.
- Derive config `PrintAll` line numbers and ordering from a real startup log instead of guessing the def table.
- Recover large data tables (here 5×103 rating bands) from the log and generate C++ headers.

## 4. Differential harness before changing source

- Write a reusable probe that sends fixed byte sequences to a chosen port and prints exact replies (`tests/verify_*.py`). Keep expected hex strings captured from the original.
- Run original and reconstruction sequentially with identical fake peers; require byte equality at the wire level, not "looks similar".
- Gate new unverified behaviour so verified replies cannot regress (e.g. success path only when a room actually holds the member).

## 5. Recovering wire formats

- Search the decompilation for `Packet_Decompose`/`SendFmt` format literals (`h`,`q`,`i`,`c`,`Q`,`C...;` repeat blocks). Also scan the dumped image's `.rdata` for ASCII strings made only of format characters — this found long CreateRoom formats not visible as literals in the main module.
- The **peer's** decompilation can reveal the format on the other side (GameDaemon `HandleArenaLobbyArenaCreateRoomNotify` gave the room-create format).
- Handler tables are data: find a function-pointer slot in the dumped image, dump neighbouring qwords, then resolve each RVA to a Ghidra function. `analysis/resolve_table.py` automates this.

## 6. In-memory oracle patching (private process only)

- `WriteProcessMemory` on a private copy can bypass validation and reveal deeper success paths. Use capstone to measure instruction lengths: a near `jcc` is **6 bytes**, a short `jcc` is 2 bytes. Patching only 2 bytes of a near jump corrupts the function and produces a minidump — the minidump RIP is an excellent diagnostic.
- For inline hooks, stop the patch at an instruction boundary and keep the overwritten instructions' relative offsets valid; a 10-byte patch (`mov [abs32], rcx` + short `jmp +1` + NOP) captured a live `Room*` without a code cave.
- Read live objects back with `ReadProcessMemory` to confirm field offsets from the decompilation.

## 7. Process and port hygiene

- Always kill only processes whose `ExecutablePath` is under your private workspace; production PIDs must stay alive. Verify with `Get-NetTCPConnection -State Listen` before and after.
- Before every rebuild/kill cycle, add a short sleep: file locks (`LNK1104`, `Copy-Item` "in use") otherwise cause spurious failures.
- Run test daemons with `Start-Process -WindowStyle Hidden`; the harness has no console, so a plain `& exe` goes to service mode and exits.

## 8. Known traps in this codebase

- Fragmented packets carry `[u16 len][u16 cmd][u32 flag][fields]`; omitting the flag makes the handler misread the first field as a fragment header.
- `Session::SendRawFields` takes bytes *starting at cmd*; `buf->size = 2 + bytes`. Off-by-one here silently appends stale bytes.
- LogWrite consumes `(tag, func)` as leading varargs even for literal-tag formats; keep them or values shift.
- `worker-thread=1` in test configs; original configs use 0 and the /O2 framework has a teardown UAF under load.

## 9. Honest scope reporting

- Record what is byte-verified vs best-effort in `SUMMARY.md`/`TODO.md`. A guessed success reply should be compiled and gated, but never presented as verified parity.
