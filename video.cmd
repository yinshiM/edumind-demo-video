@echo off
setlocal DisableDelayedExpansion
if not exist "%~dp0runtime\python\python.exe" (
  echo Missing runtime. Extract the complete Windows x64 release ZIP.
  exit /b 2
)
"%~dp0runtime\python\python.exe" -I -B -X utf8 "%~dp0scripts\start.py" %*
exit /b %errorlevel%
