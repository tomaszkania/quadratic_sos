@echo off
setlocal
if not defined PYTHON set PYTHON=python
pushd "%~dp0"
%PYTHON% scripts
un_all_checks.py %*
set RESULT=%ERRORLEVEL%
popd
exit /b %RESULT%
