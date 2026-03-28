@echo off
echo ============================================
echo  SaddaSafar - Offline Driver SMS Monitor
echo ============================================
echo.
echo Checking driver status every 12 seconds
echo Sending SMS immediately when offline
echo.
echo Press Ctrl+C to stop
echo.
echo ============================================
echo.

cd "c:\Users\91772\Desktop\My Work and Projects\SIH25\SaddaSafar\saddasafar"

:loop
echo.
echo [%TIME%] Checking driver status...
python manage.py shell -c "from core.models import Bus; bus = Bus.objects.get(id=1); online = bus.is_driver_online(); print(f'Driver: {\"ONLINE\" if online else \"OFFLINE\"}'); exit(0 if online else 1)"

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
