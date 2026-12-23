@echo off
setlocal
if not defined PYTHON set "PYTHON=python"
pushd "%~dp0" || exit /b 1
"%PYTHON%" "scripts\run_all_checks.py" %*
set "RESULT=%ERRORLEVEL%"
popd
exit /b %RESULT%
