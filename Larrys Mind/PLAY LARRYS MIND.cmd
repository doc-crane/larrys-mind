@echo off
setlocal
pushd "%~dp0Engine" || exit /b 1
if exist "..\..\publish.py" if exist "..\..\.git" goto play
if "%LARRYS_MIND_OFFLINE%"=="1" goto play
if not exist "..\Check for updates.exe" goto play
echo Checking GitHub for Larry's Mind updates...
"..\Check for updates.exe" --auto
:play
if not exist "LarrysMind.ini" copy /y "Defaults.ini" "LarrysMind.ini" >nul
if not exist "Saves" mkdir "Saves"
uzdoom.exe -config LarrysMind.ini -savedir Saves -iwad freedoom2.wad -file "..\LarrysMind.pk3" -noautoload -skill 3 -warp 01 %*
if errorlevel 1 pause
popd
