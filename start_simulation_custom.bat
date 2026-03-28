@echo off
title Bus Simulation Service (Custom) - SaddaSafar
color 0B

echo ============================================
echo  SaddaSafar - Custom Simulation Settings
echo ============================================
echo.

:menu
echo Select simulation mode:
echo.
echo 1. All buses (default - 10 second interval)
echo 2. All buses (fast - 5 second interval)
echo 3. Demo bus only (DEMO-001)
echo 4. Custom settings
echo 5. Exit
echo.
set /p choice="Enter choice (1-5): "

if "%choice%"=="1" goto mode1
if "%choice%"=="2" goto mode2
if "%choice%"=="3" goto mode3
if "%choice%"=="4" goto mode4
if "%choice%"=="5" goto exit
goto menu

:mode1
echo.
echo Starting simulation for ALL buses (10s interval)...
echo.
cd /d "%~dp0saddasafar"
python manage.py simulate_bus_operations
goto end

:mode2
echo.
echo Starting FAST simulation for ALL buses (5s interval)...
echo.
cd /d "%~dp0saddasafar"
python manage.py simulate_bus_operations --interval 5
goto end

:mode3
echo.
echo Starting simulation for DEMO-001 bus only...
echo.
cd /d "%~dp0saddasafar"
python manage.py simulate_bus_operations --buses 283
goto end

:mode4
echo.
set /p interval="Enter interval in seconds (default 10): "
set /p buses="Enter bus IDs (comma-separated, or leave empty for all): "
echo.
echo Starting custom simulation...
echo.
cd /d "%~dp0saddasafar"
if "%buses%"=="" (
    python manage.py simulate_bus_operations --interval %interval%
) else (
    python manage.py simulate_bus_operations --interval %interval% --buses %buses%
)
goto end

:exit
exit

:end
echo.
echo Simulation stopped.
pause
