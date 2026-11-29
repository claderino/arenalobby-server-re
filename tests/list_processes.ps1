Get-CimInstance Win32_Process | Where-Object { $_.Name -in @('python.exe','ArenaLobby.exe') } | Select-Object ProcessId,Name,ExecutablePath,CommandLine | Format-List | Out-String -Width 300
