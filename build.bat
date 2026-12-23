@echo off
REM Builds a single-file Windows executable in dist\. Run from this folder on a Windows machine with Python 3.10+.
REM   build.bat            -> dist\My tool.exe (no console window)
REM   build.bat console    -> keeps the console window (useful while debugging)
setlocal
set NAME=My tool
if not exist .venv (python -m venv .venv)
call .venv\Scripts\activate
python -m pip install --upgrade pip >nul
pip install -r requirements.txt pyinstaller
set CONSOLE=--noconsole
if /I "%1"=="console" set CONSOLE=
pyinstaller --onefile %CONSOLE% --name "%NAME%" --clean --hidden-import job app_gui.py
echo.
echo Built: dist\%NAME%.exe
endlocal
