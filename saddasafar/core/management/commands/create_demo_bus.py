from django.core.management.base import BaseCommand
from core.models import Bus, GPSLog
from django.utils import timezone

class Command(BaseCommand):
    help = 'Create a simple demo bus for live location tracking'

    def handle(self, *args, **kwargs):
        # Create demo bus without route
        bus, created = Bus.objects.get_or_create(
            bus_number='PB00-DEMO-001',
            defaults={
                'bus_type': 'ORDINARY',
                'route': None,
                'driver_name': 'Demo Driver',
                'driver_phone': '9876543210',
                'capacity': 40,
                'status': 'ACTIVE',
                'is_demo': True,
                'driver_active': False
            }
        )
        
        if created:
            self.stdout.write(self.style.SUCCESS(f'\n✅ Created demo bus: {bus.bus_number}'))
        else:
            self.stdout.write(self.style.SUCCESS(f'\n✅ Demo bus already exists: {bus.bus_number}'))
        
        # Create initial GPS log at Baba Farid College
        college_lat = 30.210833
        college_lng = 74.945556
        
        gps_log = GPSLog.objects.create(
            bus=bus,
            latitude=college_lat,
            longitude=college_lng,
            speed_kmh=0,
            accuracy_meters=10,
            timestamp=timezone.now()
        )
        
        self.stdout.write(self.style.SUCCESS(f'✅ Created GPS log at Baba Farid College'))
        self.stdout.write(f'   Latitude: {college_lat}')
        self.stdout.write(f'   Longitude: {college_lng}')
        self.stdout.write(f'\n📍 Access tracking at:')
        self.stdout.write(f'   Driver: http://localhost:8000/driver/track/{bus.id}/')
        self.stdout.write(f'   Passenger: http://localhost:8000/track/{bus.id}/')
        self.stdout.write(f'\n🌐 Or on network:')
        self.stdout.write(f'   Driver: http://172.17.5.203:8000/driver/track/{bus.id}/')
        self.stdout.write(f'   Passenger: http://172.17.5.203:8000/track/{bus.id}/')
