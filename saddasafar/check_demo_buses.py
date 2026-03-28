import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saddasafar.settings')
django.setup()

from core.models import Bus

demo_buses = Bus.objects.filter(is_demo=True)
print(f"\n=== Demo Buses in Database ===")
print(f"Total count: {demo_buses.count()}\n")

if demo_buses.exists():
    for bus in demo_buses:
        print(f"Bus Number: {bus.bus_number}")
        print(f"  Route: {bus.route}")
        print(f"  Driver Active: {bus.driver_active}")
        print(f"  Status: {bus.status}")
        print(f"  Is Demo: {bus.is_demo}")
        print()
else:
    print("❌ No demo buses found!")
    print("\nAll buses:")
    all_buses = Bus.objects.all()[:5]
    for bus in all_buses:
        print(f"  {bus.bus_number} - is_demo={bus.is_demo}")
