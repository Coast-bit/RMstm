@echo off
setlocal
set NINJA=C:\Program Files\JetBrains\CLion 2026.2.4\bin\ninja\win\x64\ninja.exe
set OPENOCD=D:\OpenOCD\bin\openocd.exe
set SCRIPTS=D:\OpenOCD\share\openocd\scripts
set BUILD=D:\STM32Projects\RMstem\build\Debug
set ELFT=D:/STM32Projects/RMstem/build/Debug/RMstem.elf
echo ===== BUILD =====
"%NINJA%" -C "%BUILD%"
if errorlevel 1 goto fail
echo ===== FLASH =====
"%OPENOCD%" -f "%SCRIPTS%\interface\stlink.cfg" -f "%SCRIPTS%\target\stm32f1x.cfg" -c "program %ELFT% verify reset exit"
if errorlevel 1 goto fail
echo.
echo ===== OK - LED should blink 3 times, pause, repeat =====
pause
exit /b 0
:fail
echo.
echo *** FAILED - read the messages above ***
pause
exit /b 1
