param([int]$PortOffset = 100)
$d = 'C:\serverside_re\arenalobby\tests\orig_run'
Get-CimInstance Win32_Process -Filter "name='ArenaLobby.exe'" | Where-Object {$_.ExecutablePath -like '*serverside_re*'} | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Start-Sleep -Milliseconds 500
$p = Start-Process -FilePath "$d\ArenaLobby.exe" -ArgumentList @('--text', "--conf=$d") -WorkingDirectory $d -RedirectStandardOutput "$d\stdout.txt" -RedirectStandardError "$d\stderr.txt" -PassThru -WindowStyle Hidden
"orig pid=$($p.Id)"
for ($i=0; $i -lt 60; $i++) {
  $ok = $true
  foreach ($port in (21600,31600)) {
    $t = New-Object System.Net.Sockets.TcpClient
    try { $t.Connect('127.0.0.1',$port); $t.Close() } catch { $ok=$false }
  }
  if ($ok) { "ready after $i x 250ms"; break }
  Start-Sleep -Milliseconds 250
}
