$p = Start-Process -FilePath 'C:\serverside_re\arenalobby\tests\chat_run\ArenaLobby.exe' -ArgumentList @('--text','--conf=C:\serverside_re\arenalobby\tests\chat_run') -WorkingDirectory 'C:\serverside_re\arenalobby\tests\chat_run' -RedirectStandardOutput 'C:\serverside_re\arenalobby\tests\chat_run\stdout.txt' -RedirectStandardError 'C:\serverside_re\arenalobby\tests\chat_run\stderr.txt' -PassThru -WindowStyle Hidden
"started=$($p.Id)"
Start-Sleep -Seconds 2
$q = Get-Process -Id $p.Id -ErrorAction SilentlyContinue
if ($q) { "alive=$($q.Id) path=$($q.Path)" } else { "alive=no" }
