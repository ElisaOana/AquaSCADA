@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -Command "$tcp=Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue; if($tcp -and (Test-Path server.log)){ $proc=Get-CimInstance Win32_Process -Filter ('ProcessId='+$tcp.OwningProcess); if($proc.Name -eq 'python.exe' -and $proc.CommandLine -match 'server\.py' -and (((Get-Content server.log -First 1) -replace '\x1b\[\d+m','') -like ('*Started server process *'+$proc.ProcessId+'*'))){Stop-Process -Id $proc.ProcessId}}"


