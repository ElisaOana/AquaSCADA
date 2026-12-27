@echo off
cd /d "%~dp0"
curl.exe --silent --fail --max-time 2 http://127.0.0.1:8765/ | findstr /C:"AquaSCADA" >nul
if not errorlevel 1 (
  start "" http://127.0.0.1:8765/
  exit /b
)
set PY=py -3.13
if exist "%LocalAppData%\Programs\Python\Python313\python.exe" set PY="%LocalAppData%\Programs\Python\Python313\python.exe"
if not exist ".runtime\ready3.txt" (
  %PY% -c "import sys; sys.path.insert(0,'.runtime'); import fastapi,uvicorn,pymodbus,amqtt.broker,paho.mqtt.client,openpyxl,websockets" 2>nul
  if errorlevel 1 (
    %PY% -m pip install --target .runtime -r requirements.txt
    if errorlevel 1 goto failed
  )
  if exist .runtime echo OK>.runtime\ready3.txt
)
%PY% server.py 2>server.log
if not errorlevel 1 exit /b
type server.log
:failed
pause
