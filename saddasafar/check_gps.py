import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saddasafar.settings')
django.setup()

from core.models import GPSLog, Bus
from django.utils import timezone
from datetime import timedelta

# Get recent GPS logs (last 10 minutes)
recent_time = timezone.now() - timedelta(minutes=10)
recent_logs = GPSLog.objects.filter(timestamp__gte=recent_time).order_by('-timestamp')[:10]

total_count = GPSLog.objects.filter(timestamp__gte=recent_time).count()
print(f"\n{'='*60}")
print(f"GPS LOG DATABASE CHECK")
print(f"{'='*60}")
print(f"Total GPS logs (last 10 min): {total_count}\n")

if recent_logs:
    print("Latest 10 GPS logs:")
    for log in recent_logs:
        print(f"  {log.bus.bus_number}: {log.latitude:.4f}, {log.longitude:.4f}")
        print(f"    Speed: {log.speed_kmh} km/h, Time: {log.timestamp.strftime('%H:%M:%S')}\n")
else:
    print("❌ No GPS logs found in last 10 minutes!")

# Check specific bus
bus = Bus.objects.filter(bus_number='PB001-A').first()
if bus:
    location = bus.get_current_location()
    print(f"\n{'='*60}")
    print(f"Bus PB001-A Current Location:")
    print(f"{'='*60}")
    if location:
        print(f"  Latitude: {location.latitude}")
        print(f"  Longitude: {location.longitude}")
        print(f"  Speed: {location.speed_kmh} km/h")
        print(f"  Timestamp: {location.timestamp}")
    else:
        print("  No location data available")
else:
    print("\n❌ Bus PB001-A not found!")
