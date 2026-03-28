"""
Test SMS Tracking Functionality
This script tests the SMS tracking system that sends location updates when driver is offline
"""
import os
import django
import time

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saddasafar.settings')
django.setup()

from core.models import Bus, GPSLog
from core import sms_service
from django.utils import timezone

print("="*60)
print("SMS TRACKING TEST")
print("="*60)

# Get the demo bus
demo_bus = Bus.objects.filter(is_demo=True).first()

if not demo_bus:
    print("❌ No demo bus found!")
    print("Creating demo bus...")
    from core.models import Route
    route = Route.objects.first()
    demo_bus = Bus.objects.create(
        bus_number='DEMO-001',
        bus_type='DELUXE',
        route=route,
        driver_name='Demo Driver',
        driver_phone='+919876543210',
        subscriber_phone='+916398384440',  # Your phone number
        capacity=50,
        status='ACTIVE',
        is_demo=True,
        driver_active=False
    )
    print(f"✅ Created demo bus: {demo_bus.bus_number}")

print(f"\n📋 Bus Details:")
print(f"   Bus Number: {demo_bus.bus_number}")
print(f"   Driver: {demo_bus.driver_name}")
print(f"   Driver Phone: {demo_bus.driver_phone}")
print(f"   Subscriber Phone: {demo_bus.subscriber_phone}")
print(f"   Driver Active: {demo_bus.driver_active}")
print(f"   Is Demo: {demo_bus.is_demo}")

# Check if bus has a location
latest_location = demo_bus.get_current_location()

if not latest_location:
    print("\n⚠️ No GPS location found for bus!")
    print("Creating a test GPS location...")
    
    # Create a test GPS location (Chandigarh)
    gps_log = GPSLog.objects.create(
        bus=demo_bus,
        latitude=30.7333,
        longitude=76.7794,
        speed_kmh=45.5,
        timestamp=timezone.now()
    )
    demo_bus.last_activity = timezone.now()
    demo_bus.save()
    
    print(f"✅ Created GPS location: {gps_log.latitude}, {gps_log.longitude}")
    latest_location = gps_log
else:
    print(f"\n✅ Latest GPS Location:")
    print(f"   Lat: {latest_location.latitude}")
    print(f"   Lng: {latest_location.longitude}")
    print(f"   Speed: {latest_location.speed_kmh} km/h")
    print(f"   Time: {latest_location.timestamp}")

# Set subscriber phone if not set
if not demo_bus.subscriber_phone:
    print("\n⚠️ No subscriber phone set!")
    print("Please set subscriber phone using:")
    print(f"   python manage.py set_subscriber_phone --phone +916398384440")
else:
    print(f"\n✅ Subscriber phone set: {demo_bus.subscriber_phone}")

# Check if SMS tracking is already active
if sms_service.is_sms_tracking_active(demo_bus.id):
    print(f"\n⚠️ SMS tracking is already active for bus {demo_bus.bus_number}")
    print("Stopping existing tracker...")
    sms_service.stop_sms_tracking(demo_bus.id)
    time.sleep(2)

# Test SMS tracking
print("\n" + "="*60)
print("TESTING SMS TRACKING")
print("="*60)

print(f"\n🚀 Starting SMS tracking for bus {demo_bus.bus_number}...")
print("   This will send SMS every 10 seconds for 30 seconds (3 messages)")
print("   You should receive SMS at: " + demo_bus.subscriber_phone)

# Start SMS tracking
success = sms_service.start_sms_tracking(demo_bus.id)

if success:
    print("✅ SMS tracking started!")
    print("\n⏳ Waiting 30 seconds (will send 3 SMS)...")
    print("   Check your phone for SMS messages!")
    print("   Check console for fallback messages if Twilio not configured")
    
    # Wait for 30 seconds to let it send a few messages
    for i in range(30):
        print(f"   {30-i} seconds remaining...", end='\r')
        time.sleep(1)
    
    print("\n\n🛑 Stopping SMS tracking...")
    sms_service.stop_sms_tracking(demo_bus.id)
    print("✅ SMS tracking stopped")
else:
    print("❌ Failed to start SMS tracking!")

print("\n" + "="*60)
print("TEST COMPLETE")
print("="*60)

print("\n📝 Notes:")
print("   1. If Twilio is configured, you should receive SMS messages")
print("   2. If Twilio is not configured, check console output for location data")
print("   3. In production, SMS tracking starts when driver clicks 'Stop Tracking'")
print("   4. SMS tracking stops when driver clicks 'Start Tracking'")
