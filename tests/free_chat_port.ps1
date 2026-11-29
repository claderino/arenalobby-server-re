# Stop stale PRIVATE fake-chatting helpers that hold the test A2G port 10354.
# Never touches anything under D:\service.
Get-CimInstance Win32_Process -Filter "name='python.exe'" |
  Where-Object { $_.CommandLine -like '*arenalobby\tests\fake_chatting.py*' } |
  ForEach-Object {
    "stopping stale fake_chatting pid=$($_.ProcessId)"
    Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue
  }
