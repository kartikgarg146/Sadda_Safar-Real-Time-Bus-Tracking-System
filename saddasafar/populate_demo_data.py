"""
Test script to populate demo data for driver dashboard
Run this to add sample passengers, earnings, and alerts
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saddasafar.settings')
django.setup()

from django.utils import timezone
from datetime import timedelta, date
from core.models import Bus, PassengerCount, Earning, Alert, RouteStop
from core.dashboard_utils import update_passenger_count, update_daily_earnings

def populate_demo_data():
    """Populate demo data for DEMO-001 bus"""
    
    try:
        # Get demo bus
        bus = Bus.objects.get(bus_number='DEMO-001')
        print(f"✅ Found bus: {bus.bus_number}")
        
        # Get first stop if route exists
        stop = None
        if bus.route:
            stop = bus.route.stops.first()
            print(f"✅ Using stop: {stop.stop_name if stop else 'None'}")
        
        # Add passenger counts for today
        print("\n📊 Adding passenger data...")
        location = bus.get_current_location()
        
        # Morning passengers
        PassengerCount.objects.create(
            bus=bus,
            count=25,
            boarding=25,
            alighting=0,
            stop=stop,
            location_latitude=location.latitude if location else None,
            location_longitude=location.longitude if location else None,
            timestamp=timezone.now() - timedelta(hours=3)
        )
        
        # Afternoon passengers
        PassengerCount.objects.create(
            bus=bus,
            count=38,
            boarding=18,
            alighting=5,
            stop=stop,
            location_latitude=location.latitude if location else None,
            location_longitude=location.longitude if location else None,
            timestamp=timezone.now() - timedelta(hours=1)
        )
        
        # Current passengers
        PassengerCount.objects.create(
            bus=bus,
            count=32,
            boarding=12,
            alighting=18,
            stop=stop,
            location_latitude=location.latitude if location else None,
            location_longitude=location.longitude if location else None
        )
        
        print("✅ Added 3 passenger count records")
        
        # Add today's earnings
        print("\n💰 Adding earnings data...")
        today = timezone.now().date()
        
        earning, created = Earning.objects.get_or_create(
            bus=bus,
            date=today,
            defaults={
                'total_passengers': 156,
                'total_revenue': 7800,  # 156 * 50 rupees
                'fare_collected': 7800,
                'trip_count': 12,
                'average_fare': 50,
                'fuel_cost': 1200,
                'maintenance_cost': 300,
                'net_earning': 6300
            }
        )
        
        if created:
            print(f"✅ Created earning record: ₹{earning.total_revenue}")
        else:
            earning.total_passengers = 156
            earning.total_revenue = 7800
            earning.fare_collected = 7800
            earning.trip_count = 12
            earning.average_fare = 50
            earning.fuel_cost = 1200
            earning.maintenance_cost = 300
            earning.net_earning = 6300
            earning.save()
            print(f"✅ Updated earning record: ₹{earning.total_revenue}")
        
        # Add weekly earnings for chart
        print("\n📈 Adding weekly earnings data...")
        for i in range(1, 7):
            past_date = today - timedelta(days=i)
            Earning.objects.get_or_create(
                bus=bus,
                date=past_date,
                defaults={
                    'total_passengers': 140 + (i * 5),
                    'total_revenue': 7000 + (i * 250),
                    'fare_collected': 7000 + (i * 250),
                    'trip_count': 10 + i,
                    'average_fare': 50,
                    'fuel_cost': 1100,
                    'maintenance_cost': 200,
                    'net_earning': 5700 + (i * 250)
                }
            )
        print("✅ Added 6 days of historical earnings")
        
        # Add some alerts
        print("\n🔔 Adding alerts...")
        
        # Delay alert
        Alert.objects.create(
            bus=bus,
            alert_type='DELAY',
            priority='MEDIUM',
            message=f'Bus {bus.bus_number} is running 8 minutes late due to moderate traffic. Expected arrival soon.',
            stop=stop,
            delay_minutes=8,
            expires_at=timezone.now() + timedelta(hours=1)
        )
        
        # Traffic alert
        Alert.objects.create(
            bus=bus,
            alert_type='TRAFFIC',
            priority='LOW',
            message='Heavy traffic ahead on GT Road. Expect slight delays.',
            expires_at=timezone.now() + timedelta(hours=2)
        )
        
        # Info alert
        Alert.objects.create(
            bus=bus,
            alert_type='INFO',
            priority='LOW',
            message='Next stop has 15 waiting passengers. Prepare for boarding.',
            stop=stop,
            expires_at=timezone.now() + timedelta(minutes=30)
        )
        
        print("✅ Added 3 alerts")
        
        print("\n" + "="*50)
        print("✅ DEMO DATA POPULATED SUCCESSFULLY!")
        print("="*50)
        print(f"\n🚌 Bus: {bus.bus_number}")
        print(f"👥 Current Passengers: 32")
        print(f"💰 Today's Earnings: ₹7,800")
        print(f"🔄 Trips Today: 12")
        print(f"🔔 Active Alerts: 3")
        print(f"\n📍 Access dashboard at: http://localhost:8000/driver/dashboard/{bus.id}/")
        print("\n")
        
    except Bus.DoesNotExist:
        print("❌ DEMO-001 bus not found!")
        print("Run 'python manage.py shell' and create demo bus first")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    populate_demo_data()
