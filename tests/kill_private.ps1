# Kill ONLY ArenaLobby processes from the chosen PRIVATE test copy.
# Production (D:\service) and sibling agents' other private copies are never touched.
param([string]$Dir = 'C:\serverside_re\arenalobby\tests\chat_run')
$prefix = $Dir.TrimEnd('\') + '\'
Get-CimInstance Win32_Process -Filter "name='ArenaLobby.exe'" |
  Where-Object { $_.ExecutablePath -and $_.ExecutablePath.StartsWith($prefix) } |
  ForEach-Object {
    "killing private pid=$($_.ProcessId) path=$($_.ExecutablePath)"
    Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue
  }
