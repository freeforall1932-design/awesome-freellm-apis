@echo off
setlocal
rem Double-click launcher (Windows): runs the resync script against a LOCAL CLONE
rem of this repo (the folder must contain .git — a downloaded ZIP will not work).
rem Git for Windows must be installed (it provides git + bash).
cd /d "%~dp0..\.."

echo ============================================================
echo  Resync fork main to upstream (open-free-llm-api)
echo  You will be asked to type REPLACE_MAIN to confirm.
echo  A backup branch is created before anything is reset.
echo ============================================================
echo.

where git >nul 2>nul
if errorlevel 1 goto nogit

set "BASH_EXE="
if exist "%ProgramFiles%\Git\bin\bash.exe" set "BASH_EXE=%ProgramFiles%\Git\bin\bash.exe"
if not defined BASH_EXE if exist "%ProgramFiles(x86)%\Git\bin\bash.exe" set "BASH_EXE=%ProgramFiles(x86)%\Git\bin\bash.exe"
if not defined BASH_EXE (
  where bash >nul 2>nul && set "BASH_EXE=bash"
)
if not defined BASH_EXE goto nobash

"%BASH_EXE%" fork-work/scripts/resync-fork-from-upstream.sh --apply
echo.
pause
exit /b %errorlevel%

:nogit
echo ERROR: Git was not found. Install Git for Windows from https://git-scm.com/download/win
echo Then clone this repo (e.g. with GitHub Desktop) and double-click this file inside the clone.
pause
exit /b 1

:nobash
echo ERROR: bash was not found. Reinstall Git for Windows (it includes Git Bash).
pause
exit /b 1
