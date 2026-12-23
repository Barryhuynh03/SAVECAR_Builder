@echo off
title SAVECAR_builder
cd /d "%~dp0"
if not exist "python\python.exe" (
  echo python\python.exe was not found. Put this file in the "app" folder of Save Garage.
  echo Khong thay python\python.exe. Hay dat file nay trong thu muc "app" cua Save Garage.
  pause
  exit /b 1
)
"python\python.exe" "savecar_builder\server.py"
pause
