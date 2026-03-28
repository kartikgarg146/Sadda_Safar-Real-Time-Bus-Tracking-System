import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saddasafar.settings')
django.setup()

from core.models import Bus

# Update the first bus to be a demo bus
bus = Bus.objects.first()
if bus:
    bus.is_demo = True
    bus.driver_active = True  # Make it appear as actively tracking
    bus.save()
    print(f"✅ Updated {bus.bus_number} to demo bus")
    print(f"   Route: {bus.route}")
    print(f"   Driver Active: {bus.driver_active}")
else:
    print("❌ No buses found in database")
