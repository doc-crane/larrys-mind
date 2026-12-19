@echo off
setlocal
pushd "%~dp0Engine" || exit /b 1
if not exist "LarrysMind.ini" copy /y "Defaults.ini" "LarrysMind.ini" >nul
if not exist "Saves" mkdir "Saves"
uzdoom.exe -config LarrysMind.ini -savedir Saves -iwad freedoom2.wad -file "..\LarrysMind.pk3" -noautoload -skill 3 -warp 01 %*
if errorlevel 1 pause
popd
