@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0" || exit /b 2
call .\video.cmd example
set "rc=%errorlevel%"
popd
pause
exit /b %rc%
