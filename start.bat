@echo off
rem Sets up (first run) and starts RetrofitIQ at http://localhost:8000. Needs Python and Node.js.
setlocal
cd /d "%~dp0"

set PY=python
where py >nul 2>nul && set PY=py
%PY% --version >nul 2>nul || (echo Python 3.11 or newer is not installed: https://www.python.org/downloads/ & goto fail)
where npm >nul 2>nul || (echo Node.js is not installed: https://nodejs.org/ & goto fail)

if not exist backend\.venv\Scripts\python.exe %PY% -m venv backend\.venv || goto fail
echo Installing Python packages...
backend\.venv\Scripts\python -m pip install -q -r backend\requirements.txt || goto fail
if not exist frontend\node_modules (
    echo Installing web packages...
    call npm ci --prefix frontend || goto fail
)
echo Building the website...
call npm run build --prefix frontend || goto fail

if exist .env for /f "usebackq eol=# tokens=1* delims==" %%a in (".env") do set "%%a=%%b"
set RETROFITIQ_SITE_DIR=frontend/dist
echo.
echo RetrofitIQ is starting at http://localhost:8000  (close this window to stop it)
start "" /b cmd /c "ping -n 6 127.0.0.1 >nul & start http://localhost:8000"
backend\.venv\Scripts\python -m uvicorn app.main:app --app-dir backend --port 8000
goto :eof

:fail
echo.
echo Setup did not finish. See the message above and the Troubleshooting section of README.md.
pause
exit /b 1
