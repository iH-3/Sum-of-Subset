@echo off
setlocal
pushd "%~dp0" || exit /b 2
where py >nul 2>nul
if errorlevel 1 (
  python -I -S -B verify.py %*
) else (
  py -3 -I -S -B verify.py %*
)
set "rc=%errorlevel%"
popd
if "%~1"=="" pause
exit /b %rc%
