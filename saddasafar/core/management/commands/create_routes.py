"""
Management command to create sample Punjab bus routes with realistic data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import time, timedelta
from decimal import Decimal
from core.models import Route, RouteStop, Bus

class Command(BaseCommand):
    help = 'Create sample bus routes across Punjab with stops and timings'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Creating Punjab bus routes...'))
        
        # Define major Punjab cities with coordinates
        cities = {
            'Chandigarh': (30.7333, 76.7794),
            'Ludhiana': (30.9010, 75.8573),
            'Amritsar': (31.6340, 74.8723),
            'Jalandhar': (31.3260, 75.5762),
            'Patiala': (30.3398, 76.3869),
            'Bathinda': (30.2110, 74.9455),
            'Mohali': (30.7046, 76.7179),
            'Pathankot': (32.2646, 75.6521),
            'Hoshiarpur': (31.5334, 75.9111),
            'Moga': (30.8156, 75.1698),
        }
        
        # Define routes with intermediate stops
        routes_data = [
            {
                'route_number': 'PB-001',
                'name': 'Ludhiana to Chandigarh Express',
                'start_city': 'Ludhiana',
                'end_city': 'Chandigarh',
                'stops': [
                    ('Ludhiana Bus Stand', 30.9010, 75.8573, '06:00', '06:05'),
                    ('Khanna', 30.7049, 76.2185, '06:45', '06:50'),
                    ('Rajpura', 30.4816, 76.5906, '07:20', '07:25'),
                    ('Chandigarh ISBT', 30.7333, 76.7794, '08:00', '08:00'),
                ],
                'distance': 105,
                'duration': 120,
                'bus_type': 'EXPRESS',
            },
            {
                'route_number': 'PB-002',
                'name': 'Amritsar to Jalandhar AC',
                'start_city': 'Amritsar',
                'end_city': 'Jalandhar',
                'stops': [
                    ('Amritsar Bus Stand', 31.6340, 74.8723, '07:00', '07:05'),
                    ('Tarn Taran', 31.4518, 74.9278, '07:35', '07:40'),
                    ('Beas', 31.3802, 75.2978, '08:10', '08:15'),
                    ('Jalandhar City', 31.3260, 75.5762, '08:45', '08:45'),
                ],
                'distance': 85,
                'duration': 105,
                'bus_type': 'AC',
            },
            {
                'route_number': 'PB-003',
                'name': 'Patiala to Bathinda Deluxe',
                'start_city': 'Patiala',
                'end_city': 'Bathinda',
                'stops': [
                    ('Patiala Bus Stand', 30.3398, 76.3869, '06:30', '06:35'),
                    ('Sangrur', 30.2460, 75.8398, '07:20', '07:25'),
                    ('Barnala', 30.3788, 75.5489, '08:10', '08:15'),
                    ('Bathinda Bus Stand', 30.2110, 74.9455, '09:30', '09:30'),
                ],
                'distance': 145,
                'duration': 180,
                'bus_type': 'DELUXE',
            },
            {
                'route_number': 'PB-004',
                'name': 'Mohali to Ludhiana Ordinary',
                'start_city': 'Mohali',
                'end_city': 'Ludhiana',
                'stops': [
                    ('Mohali Phase 11', 30.7046, 76.7179, '05:30', '05:35'),
                    ('Kharar', 30.7452, 76.6466, '06:00', '06:05'),
                    ('Kurali', 30.8756, 76.5241, '06:30', '06:35'),
                    ('Ludhiana Junction', 30.9010, 75.8573, '07:30', '07:30'),
                ],
                'distance': 95,
                'duration': 120,
                'bus_type': 'ORDINARY',
            },
            {
                'route_number': 'PB-005',
                'name': 'Jalandhar to Amritsar Express',
                'start_city': 'Jalandhar',
                'end_city': 'Amritsar',
                'stops': [
                    ('Jalandhar Cantt', 31.3260, 75.5762, '09:00', '09:05'),
                    ('Phillaur', 31.0189, 75.7928, '09:30', '09:35'),
                    ('Nakodar', 31.1258, 75.4763, '10:00', '10:05'),
                    ('Amritsar Railway Station', 31.6340, 74.8723, '11:00', '11:00'),
                ],
                'distance': 85,
                'duration': 120,
                'bus_type': 'EXPRESS',
            },
            {
                'route_number': 'PB-006',
                'name': 'Chandigarh to Pathankot AC',
                'start_city': 'Chandigarh',
                'end_city': 'Pathankot',
                'stops': [
                    ('Chandigarh Sector 43', 30.7333, 76.7794, '06:00', '06:05'),
                    ('Rupnagar', 30.9647, 76.5275, '06:50', '06:55'),
                    ('Hoshiarpur', 31.5334, 75.9111, '08:00', '08:10'),
                    ('Pathankot Bus Stand', 32.2646, 75.6521, '10:00', '10:00'),
                ],
                'distance': 230,
                'duration': 240,
                'bus_type': 'AC',
            },
            {
                'route_number': 'PB-007',
                'name': 'Bathinda to Ludhiana Deluxe',
                'start_city': 'Bathinda',
                'end_city': 'Ludhiana',
                'stops': [
                    ('Bathinda Station', 30.2110, 74.9455, '07:00', '07:05'),
                    ('Mansa', 29.9988, 75.3933, '07:50', '07:55'),
                    ('Budhlada', 30.0392, 75.5638, '08:30', '08:35'),
                    ('Ludhiana Central', 30.9010, 75.8573, '10:30', '10:30'),
                ],
                'distance': 165,
                'duration': 210,
                'bus_type': 'DELUXE',
            },
            {
                'route_number': 'PB-008',
                'name': 'Patiala to Chandigarh Express',
                'start_city': 'Patiala',
                'end_city': 'Chandigarh',
                'stops': [
                    ('Patiala Court', 30.3398, 76.3869, '08:00', '08:05'),
                    ('Rajpura Junction', 30.4816, 76.5906, '08:40', '08:45'),
                    ('Zirakpur', 30.6425, 76.8173, '09:10', '09:15'),
                    ('Chandigarh Bus Stand', 30.7333, 76.7794, '09:45', '09:45'),
                ],
                'distance': 65,
                'duration': 105,
                'bus_type': 'EXPRESS',
            },
        ]
        
        created_routes = 0
        created_buses = 0
        
        for route_data in routes_data:
            # Create route
            route, created = Route.objects.get_or_create(
                route_number=route_data['route_number'],
                defaults={
                    'name': route_data['name'],
                    'start_city': route_data['start_city'],
                    'end_city': route_data['end_city'],
                    'start_location': route_data['stops'][0][0],
                    'end_location': route_data['stops'][-1][0],
                    'distance_km': Decimal(str(route_data['distance'])),
                    'estimated_duration_minutes': route_data['duration'],
                    'average_speed_kmh': Decimal(str(route_data['distance'] / (route_data['duration'] / 60))),
                    'trips_per_day': 3,
                    'is_active': True,
                }
            )
            
            if created:
                created_routes += 1
                self.stdout.write(self.style.SUCCESS(f'✓ Created route: {route.name}'))
                
                # Create stops
                for idx, stop_data in enumerate(route_data['stops']):
                    stop_name, lat, lng, arrival, departure = stop_data
                    
                    RouteStop.objects.create(
                        route=route,
                        stop_name=stop_name,
                        latitude=Decimal(str(lat)),
                        longitude=Decimal(str(lng)),
                        stop_order=idx,
                        scheduled_arrival_time=time.fromisoformat(arrival),
                        scheduled_departure_time=time.fromisoformat(departure),
                        is_major_stop=(idx == 0 or idx == len(route_data['stops']) - 1)
                    )
                
                # Create 2-3 buses for each route
                bus_count = 2 if route_data['bus_type'] == 'ORDINARY' else 3
                for i in range(bus_count):
                    bus_number = f"PB{route_data['route_number'][-3:]}-{chr(65+i)}"
                    
                    bus, bus_created = Bus.objects.get_or_create(
                        bus_number=bus_number,
                        defaults={
                            'bus_type': route_data['bus_type'],
                            'route': route,
                            'driver_name': f'Driver {chr(65+i)} {route_data["start_city"][:3].upper()}',
                            'driver_phone': f'+91{7000000000 + created_buses + i}',
                            'capacity': 40 if route_data['bus_type'] == 'ORDINARY' else 35,
                            'status': 'ACTIVE',
                            'is_demo': False,
                        }
                    )
                    
                    if bus_created:
                        created_buses += 1
            else:
                self.stdout.write(self.style.WARNING(f'⚠ Route {route.route_number} already exists'))
        
        self.stdout.write(self.style.SUCCESS(f'\n✅ Summary:'))
        self.stdout.write(self.style.SUCCESS(f'   Routes created: {created_routes}'))
        self.stdout.write(self.style.SUCCESS(f'   Buses created: {created_buses}'))
        self.stdout.write(self.style.SUCCESS(f'\n🚀 Ready to simulate bus movement!'))
