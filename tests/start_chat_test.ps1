# Start the PRIVATE copy of the original daemon with chatting enabled on test ports.
param([string]$Dir = 'C:\serverside_re\arenalobby\tests\chat_run')
$exe = Join-Path $Dir 'ArenaLobby.exe'
$p = Start-Process -FilePath $exe -ArgumentList @('--text', "--conf=$Dir") -WorkingDirectory $Dir -RedirectStandardOutput (Join-Path $Dir 'stdout.txt') -RedirectStandardError (Join-Path $Dir 'stderr.txt') -PassThru -WindowStyle Hidden
"pid=$($p.Id)"
