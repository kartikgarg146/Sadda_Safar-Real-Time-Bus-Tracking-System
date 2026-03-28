@echo off
title Bus Simulation Service - SaddaSafar
color 0A

echo ============================================
echo  SaddaSafar - Bus Operations Simulator
echo ============================================
echo.
echo This service continuously simulates:
echo - Passenger boarding/alighting
echo - Real-time earnings updates
echo - Bus alerts and notifications
echo.
echo Data is saved to database every 10 seconds
echo.
echo Press Ctrl+C to stop the simulation
echo ============================================
echo.

cd /d "%~dp0saddasafar"

python manage.py simulate_bus_operations

pause
