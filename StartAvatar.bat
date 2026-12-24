@echo off
setlocal
cd /d "%~dp0"
echo Quantum Cube avatar. Keep this window open; close it to stop.
echo API key: strata launch --show-key
start "" "http://127.0.0.1:8123/"
where py >nul 2>nul && (py -3 quantum-cube-server.py %*) || (python quantum-cube-server.py %*)
pause
