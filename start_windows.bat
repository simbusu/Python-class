@echo off
cd /d "%~dp0"
set PY=python
where py >nul 2>nul && set PY=py -3
echo Checking requirements (Flask, Waitress)...
%PY% -m pip install -q -r requirements.txt
echo.
%PY% app.py %*
pause
