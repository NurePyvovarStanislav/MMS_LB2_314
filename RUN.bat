@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" if exist ".venv\.ready" goto venv
py -3.14 -c "import sys; sys.exit(sys.version_info[:2] != (3, 14))" >nul 2>&1
if not errorlevel 1 goto launcher
python -c "import sys; sys.exit(sys.version_info[:2] != (3, 14))" >nul 2>&1
if not errorlevel 1 goto pathpython
echo Cannot find Python 3.14 x64. Check py -3.14 --version or python --version.
pause
exit /b 1
:launcher
py -3.14 run.py
goto done
:pathpython
python run.py
goto done
:venv
".venv\Scripts\python.exe" run.py
:done
if errorlevel 1 pause
