from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import time
from decimal import Decimal
from core.models import Bus, Route, RouteStop, GPSLog


class Command(BaseCommand):
    help = 'Update demo bus with Baba Farid College campus route'

    def handle(self, *args, **kwargs):
        self.stdout.write('Updating demo bus configuration...')
        
        # Get or create demo route for college campus
        demo_route, created = Route.objects.update_or_create(
            route_number='DEMO-CAMPUS',
            defaults={
                'name': 'Baba Farid College Campus Tour',
                'route_type': 'CIRCULAR',
                'start_location': 'Main Gate - Baba Farid College',
                'end_location': 'Main Gate - Baba Farid College',
                'distance_km': Decimal('2.5'),
                'estimated_duration_minutes': 30,
                'trips_per_day': 1,
                'is_active': True
            }
        )
        
        self.stdout.write(f'Demo route: {demo_route.name}')
        
        # Get demo bus
        demo_bus = Bus.objects.filter(is_demo=True).first()
        
        if demo_bus:
            demo_bus.route = demo_route
            demo_bus.save()
            self.stdout.write(f'Updated demo bus: {demo_bus.bus_number}')
        else:
            # Create demo bus if it doesn't exist
            demo_bus = Bus.objects.create(
                bus_number='DEMO-001',
                bus_type='EXPRESS',
                route=demo_route,
                driver_name='Demo Driver',
                driver_phone='0000000000',
                capacity=40,
                status='ACTIVE',
                is_demo=True
            )
            self.stdout.write(f'Created demo bus: {demo_bus.bus_number}')
        
        # Delete existing stops for demo route
        RouteStop.objects.filter(route=demo_route).delete()
        
        # Baba Farid College of Engineering, Bathinda coordinates
        # Approximate coordinates for different points within campus
        college_stops = [
            {
                'stop_name': 'Main Gate',
                'latitude': Decimal('30.2085'),
                'longitude': Decimal('74.9464'),
                'stop_order': 1,
                'scheduled_arrival_time': time(9, 0),
                'scheduled_departure_time': time(9, 0),
                'is_major_stop': True
            },
            {
                'stop_name': 'Administrative Block',
                'latitude': Decimal('30.2088'),
                'longitude': Decimal('74.9468'),
                'stop_order': 2,
                'scheduled_arrival_time': time(9, 5),
                'scheduled_departure_time': time(9, 6),
                'is_major_stop': True
            },
            {
                'stop_name': 'Engineering Department',
                'latitude': Decimal('30.2092'),
                'longitude': Decimal('74.9472'),
                'stop_order': 3,
                'scheduled_arrival_time': time(9, 10),
                'scheduled_departure_time': time(9, 11),
                'is_major_stop': False
            },
            {
                'stop_name': 'Library',
                'latitude': Decimal('30.2095'),
                'longitude': Decimal('74.9476'),
                'stop_order': 4,
                'scheduled_arrival_time': time(9, 15),
                'scheduled_departure_time': time(9, 16),
                'is_major_stop': True
            },
            {
                'stop_name': 'Sports Complex',
                'latitude': Decimal('30.2098'),
                'longitude': Decimal('74.9480'),
                'stop_order': 5,
                'scheduled_arrival_time': time(9, 20),
                'scheduled_departure_time': time(9, 21),
                'is_major_stop': False
            },
            {
                'stop_name': 'Cafeteria',
                'latitude': Decimal('30.2093'),
                'longitude': Decimal('74.9478'),
                'stop_order': 6,
                'scheduled_arrival_time': time(9, 25),
                'scheduled_departure_time': time(9, 26),
                'is_major_stop': True
            },
            {
                'stop_name': 'Main Gate (Final)',
                'latitude': Decimal('30.2085'),
                'longitude': Decimal('74.9464'),
                'stop_order': 7,
                'scheduled_arrival_time': time(9, 30),
                'scheduled_departure_time': time(9, 30),
                'is_major_stop': True
            },
        ]
        
        # Create stops
        for stop_data in college_stops:
            RouteStop.objects.create(
                route=demo_route,
                **stop_data
            )
        
        self.stdout.write(self.style.SUCCESS(f'Created {len(college_stops)} campus stops'))
        
        # Update GPS log to start at Main Gate
        GPSLog.objects.filter(bus=demo_bus).delete()
        
        initial_gps = GPSLog.objects.create(
            bus=demo_bus,
            latitude=Decimal('30.2085'),
            longitude=Decimal('74.9464'),
            speed_kmh=Decimal('0.00'),
            accuracy_meters=Decimal('5.00'),
            timestamp=timezone.now(),
            is_synced=True
        )
        
        self.stdout.write(self.style.SUCCESS('Set demo bus initial location at Main Gate'))
        self.stdout.write(self.style.SUCCESS('Demo bus configuration complete!'))
