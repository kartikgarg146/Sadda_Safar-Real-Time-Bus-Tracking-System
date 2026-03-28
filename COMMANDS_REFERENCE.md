# 📋 SMS Tracking Commands Reference

## Setup Commands

### Install Twilio SDK
```bash
pip install twilio
```

### Configure Subscriber Phone
```bash
python manage.py set_subscriber_phone --phone +919876543210
```

## Testing Commands

### Send Test SMS
```bash
python manage.py test_sms
```
Sends a single test SMS to verify configuration.

### Check for Offline Drivers
```bash
python manage.py check_offline_drivers
```
Checks all buses, starts SMS for offline drivers, stops SMS for online drivers.

## Monitoring Commands

### Start Continuous Monitoring (Windows)
```bash
start_sms_monitor.bat
```
Runs `check_offline_drivers` every 60 seconds automatically.

### Manual Loop (PowerShell)
```powershell
while($true) {
    python manage.py check_offline_drivers
    Start-Sleep -Seconds 60
}
```

## Database Commands

### Create Demo Bus
```bash
python manage.py create_demo_bus
```

### Cleanup Database
```bash
python manage.py cleanup_database
```

### Make Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

## Server Commands

### Run Development Server
```bash
python manage.py runserver
```

### Run on Network (accessible from phone)
```bash
python manage.py runserver 0.0.0.0:8000
```

## Python Shell Commands

### Check SMS Status
```python
python manage.py shell

from core import sms_service
from core.models import Bus

# Check if SMS tracking is active for bus 1
sms_service.is_sms_tracking_active(1)

# Start SMS tracking manually
sms_service.start_sms_tracking(1)

# Stop SMS tracking manually
sms_service.stop_sms_tracking(1)

# Get bus info
bus = Bus.objects.get(id=1)
print(f"Driver online: {bus.is_driver_online()}")
print(f"Subscriber: {bus.subscriber_phone}")
```

### Update Subscriber Phone via Shell
```python
python manage.py shell

from core.models import Bus

bus = Bus.objects.get(bus_number='PB00-DEMO-001')
bus.subscriber_phone = '+919876543210'
bus.save()
```

## Troubleshooting Commands

### Check Bus Status
```bash
python manage.py shell
```
```python
from core.models import Bus
bus = Bus.objects.get(id=1)
print(f"Bus: {bus.bus_number}")
print(f"Driver online: {bus.is_driver_online()}")
print(f"Last activity: {bus.last_activity}")
print(f"Subscriber phone: {bus.subscriber_phone}")
print(f"Current location: {bus.get_current_location()}")
```

### View SMS Tracker Status
```bash
python manage.py shell
```
```python
from core import sms_service
print(sms_service.active_sms_threads)
```

### Clear All SMS Trackers
```bash
python manage.py shell
```
```python
from core import sms_service
for bus_id in list(sms_service.active_sms_threads.keys()):
    sms_service.stop_sms_tracking(bus_id)
```

## URLs

### Driver View
```
http://localhost:8000/driver/track/1/
http://172.17.5.203:8000/driver/track/1/  # Network access
```

### Passenger View
```
http://localhost:8000/track/1/
http://172.17.5.203:8000/track/1/  # Network access
```

### Admin Panel
```
http://localhost:8000/admin/
```

## Configuration Files

### Twilio Settings
`saddasafar/settings.py` (around line 136)
```python
TWILIO_ACCOUNT_SID = 'your_account_sid'
TWILIO_AUTH_TOKEN = 'your_auth_token'
TWILIO_PHONE_NUMBER = '+1234567890'
SMS_TRACKING_INTERVAL = 10
```

### SMS Service
`core/sms_service.py` - Contains SMS sending logic

### Models
`core/models.py` - Bus model with `subscriber_phone` field

### Views
`core/views.py` - Imports sms_service and stops tracking when driver comes online

## Quick Workflow

### Initial Setup
```bash
# 1. Install Twilio
pip install twilio

# 2. Configure settings.py with Twilio credentials

# 3. Set subscriber phone
python manage.py set_subscriber_phone --phone +919876543210

# 4. Test SMS
python manage.py test_sms
```

### Daily Operation
```bash
# Terminal 1: Run server
python manage.py runserver 0.0.0.0:8000

# Terminal 2: Monitor offline drivers (optional)
start_sms_monitor.bat
```

### Simulate Offline → SMS
```bash
# 1. Don't start driver tracking (or stop it)
# 2. Wait 60 seconds
# 3. Run:
python manage.py check_offline_drivers

# 4. SMS should start arriving every 10 seconds
```

### Stop SMS
```bash
# Option 1: Start driver tracking (automatic)
# Open http://localhost:8000/driver/track/1/ and click "Start Tracking"

# Option 2: Manual stop
python manage.py shell
from core import sms_service
sms_service.stop_sms_tracking(1)
```
