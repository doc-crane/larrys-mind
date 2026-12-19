@echo off
setlocal
pushd "%~dp0" || exit /b 1
title Larry's Mind - Publish update
python -I publish.py
if errorlevel 1 echo Publication did not finish. See the message above.
echo.
pause
popd

