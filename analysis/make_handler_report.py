"""Turn the recovered ArenaLobbySessionHandler pointer table into a markdown report."""
import re
src = r'C:\serverside_re\arenalobby\analysis\handler_table.txt'
out = r'C:\serverside_re\arenalobby\analysis\REPORT_handlers.md'
rows = []
cur = None
for line in open(src, encoding='utf-8'):
    m = re.match(r'\s*(\d+)\s+0x[0-9a-f]+ -> (0x[0-9a-f]+) sub_([0-9a-f]+) (\S+)', line)
    if m:
        cur = [int(m.group(1)), m.group(2), int(m.group(3), 16), m.group(4), []]
        rows.append(cur)
    elif cur is not None and line.startswith('      '):
        cur[4].append(line.strip())
with open(out, 'w', encoding='utf-8') as f:
    f.write('# REPORT ArenaLobbySessionHandler / command table\n\n')
    f.write('Recovered from the in-memory unpacked image of `ArenaLobby.exe` (PID-private dump)\n')
    f.write('and Ghidra decompilation. The dispatcher is `sub_09610`:\n\n')
    f.write('```c\n')
    f.write('cmd = ((u16*)packet)[1];\n')
    f.write('if ((u16)(cmd-1) < 0x87 && table_0x4c9960[cmd] != 0) {\n')
    f.write('    if (cmd == 1) fragment_hello(...);          // sub_097B0\n')
    f.write('    else handler = table_0x4c9960[cmd](session, packet);\n')
    f.write('} else log(0, "ArenaLobbySessionHandler.cpp", 0x8f, "invalid command ...");\n')
    f.write('```\n\n')
    f.write('| cmd | RVA | handler | inferred from diagnostic |\n|---|---|---|---|\n')
    for idx, ptr, rva, name, strings in rows:
        if idx == 0:
            continue
        desc = ''
        for s in strings:
            if '[arena-lobby]' in s and '%I64x' in s:
                desc = s.replace('[arena-lobby], ', '')[:130]
                break
        if not desc and strings:
            desc = strings[0][:130]
        f.write('| %d | 0x%x | sub_%x | %s |\n' % (idx, rva, rva, desc))
    f.write('\n## Notable wire formats (recovered from decompiled format strings)\n\n')
    f.write('- cmd 1 hello: fragment header `[u16 len][u16 cmd][u32 flag]` + `ii` (u32 version=56, u32 daemon-id).\n')
    f.write('- cmd 4 InitializeGuildInfoListReq: fragment header + `qi` (u64 guildInfoSeqNo, u32 guildInfoCount), reply `hh` cmd 4 / 5.\n')
    f.write('- cmd 110 ping: `hq` (u16 cmd, u64 count), reply cmd 0x6f with the same `q`.\n')
    f.write('- ChattingServer A2G dispatch `sub_167D0`: table at 0x4c9910, cmd<10, command bit 0x4000 masked.\n')
    f.write('  - cmd 1 AUTHENTICATE_USER, cmd 7 PROTOCOL_VERSION (`hi` format, u32 version), cmd 8 AUTHENTICATE_GUILD.\n')
    f.write('- Outgoing A2G hello: `[len=12][cmd=1][flag=6][u16 gamed-id=54][u16 server-id=20001]`;\n')
    f.write('  keepalive every 20 s: `[len=4][cmd=2][u16 0]`.\n')
print('wrote', out, 'rows', len(rows))
