@echo off
echo ============================================
echo  SaddaSafar - Offline Driver SMS Monitor
echo ============================================
echo.
echo ⚠️  TWILIO DAILY LIMIT REACHED!
echo    Please wait 24 hours or upgrade Twilio account
echo.
echo This monitor checks every 30 seconds
echo SMS will only be sent when driver truly offline
echo (No GPS update for 2+ minutes)
echo.
echo Press Ctrl+C to stop
echo.
echo ============================================
echo.

cd "c:\Users\91772\Desktop\My Work and Projects\SIH25\SaddaSafar\saddasafar"

:loop
echo.
echo [%TIME%] Checking driver status...
python manage.py check_offline_drivers

REM Wait 30 seconds before next check (reduced frequency)
timeout /t 30 /nobreak >nul
goto loop

if errorlevel 1 (
    echo [%TIME%] ^🔴 Driver OFFLINE - Sending SMS...
    python manage.py test_sms_manual
) else (
    echo [%TIME%] ^🟢 Driver ONLINE - No SMS needed
)

echo.
echo Waiting 12 seconds before next check...
timeout /t 12 /nobreak >nul
goto loop
