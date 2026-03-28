from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import datetime, time, timedelta
from decimal import Decimal
from core.models import Bus, Route, RouteStop, GPSLog, BusSchedule


class Command(BaseCommand):
    help = 'Populate database with sample bus routes and schedules for Punjab'

    def handle(self, *args, **kwargs):
        self.stdout.write('Starting to populate sample data...')
        
        # Create routes
        routes = self.create_routes()
        self.stdout.write(self.style.SUCCESS(f'Created {len(routes)} routes'))
        
        # Create buses
        buses = self.create_buses(routes)
        self.stdout.write(self.style.SUCCESS(f'Created {len(buses)} buses'))
        
        # Create route stops
        self.create_route_stops(routes)
        self.stdout.write(self.style.SUCCESS('Created route stops'))
        
        # Create schedules
        self.create_schedules(buses)
        self.stdout.write(self.style.SUCCESS('Created bus schedules'))
        
        # Create initial GPS logs
        self.create_initial_gps_logs(buses)
        self.stdout.write(self.style.SUCCESS('Created initial GPS logs'))
        
        self.stdout.write(self.style.SUCCESS('Sample data population complete!'))

    def create_routes(self):
        """Create sample routes across Punjab cities"""
        routes_data = [
            {
                'name': 'Chandigarh - Amritsar Express',
                'route_number': 'PB-001',
                'route_type': 'ROUND_TRIP',
                'start_location': 'Chandigarh ISBT',
                'end_location': 'Amritsar Bus Stand',
                'distance_km': Decimal('235.50'),
                'estimated_duration_minutes': 300,
                'trips_per_day': 3,
            },
            {
                'name': 'Ludhiana - Jalandhar Local',
                'route_number': 'PB-002',
                'route_type': 'ROUND_TRIP',
                'start_location': 'Ludhiana Bus Stand',
                'end_location': 'Jalandhar City',
                'distance_km': Decimal('75.00'),
                'estimated_duration_minutes': 120,
                'trips_per_day': 6,
            },
            {
                'name': 'Patiala - Bathinda Route',
                'route_number': 'PB-003',
                'route_type': 'ROUND_TRIP',
                'start_location': 'Patiala Bus Terminal',
                'end_location': 'Bathinda Junction',
                'distance_km': Decimal('105.00'),
                'estimated_duration_minutes': 150,
                'trips_per_day': 4,
            },
            {
                'name': 'Mohali - Pathankot Highway',
                'route_number': 'PB-004',
                'route_type': 'ONE_WAY',
                'start_location': 'Mohali Phase 7',
                'end_location': 'Pathankot Railway Station',
                'distance_km': Decimal('195.00'),
                'estimated_duration_minutes': 270,
                'trips_per_day': 2,
            },
            {
                'name': 'Chandigarh City Circular',
                'route_number': 'PB-005',
                'route_type': 'CIRCULAR',
                'start_location': 'Chandigarh ISBT',
                'end_location': 'Chandigarh ISBT',
                'distance_km': Decimal('45.00'),
                'estimated_duration_minutes': 90,
                'trips_per_day': 8,
            },
        ]
        
        routes = []
        for data in routes_data:
            route, created = Route.objects.get_or_create(
                route_number=data['route_number'],
                defaults=data
            )
            routes.append(route)
        
        return routes

    def create_buses(self, routes):
        """Create sample buses with demo bus"""
        buses_data = [
            # Regular buses
            {'bus_number': 'PB07-AA-1234', 'bus_type': 'EXPRESS', 'route': routes[0], 'driver_name': 'Rajinder Singh', 'driver_phone': '9876543210', 'capacity': 45, 'is_demo': False},
            {'bus_number': 'PB07-BB-5678', 'bus_type': 'DELUXE', 'route': routes[0], 'driver_name': 'Gurpreet Kaur', 'driver_phone': '9876543211', 'capacity': 40, 'is_demo': False},
            {'bus_number': 'PB14-CC-9012', 'bus_type': 'ORDINARY', 'route': routes[1], 'driver_name': 'Harjit Patel', 'driver_phone': '9876543212', 'capacity': 50, 'is_demo': False},
            {'bus_number': 'PB14-DD-3456', 'bus_type': 'AC', 'route': routes[1], 'driver_name': 'Simran Verma', 'driver_phone': '9876543213', 'capacity': 35, 'is_demo': False},
            {'bus_number': 'PB11-EE-7890', 'bus_type': 'EXPRESS', 'route': routes[2], 'driver_name': 'Amarjit Gill', 'driver_phone': '9876543214', 'capacity': 45, 'is_demo': False},
            {'bus_number': 'PB11-FF-2345', 'bus_type': 'ORDINARY', 'route': routes[2], 'driver_name': 'Kulwinder Brar', 'driver_phone': '9876543215', 'capacity': 48, 'is_demo': False},
            {'bus_number': 'PB05-GG-6789', 'bus_type': 'DELUXE', 'route': routes[3], 'driver_name': 'Navjot Sandhu', 'driver_phone': '9876543216', 'capacity': 42, 'is_demo': False},
            {'bus_number': 'PB01-HH-0123', 'bus_type': 'ORDINARY', 'route': routes[4], 'driver_name': 'Jaswinder Dhillon', 'driver_phone': '9876543217', 'capacity': 55, 'is_demo': False},
            {'bus_number': 'PB01-II-4567', 'bus_type': 'AC', 'route': routes[4], 'driver_name': 'Manpreet Bajwa', 'driver_phone': '9876543218', 'capacity': 38, 'is_demo': False},
            # Demo/Toy bus for walking demonstration
            {'bus_number': 'PB00-DEMO-001', 'bus_type': 'EXPRESS', 'route': routes[4], 'driver_name': 'Demo Driver', 'driver_phone': '0000000000', 'capacity': 40, 'is_demo': True},
        ]
        
        buses = []
        for data in buses_data:
            bus, created = Bus.objects.get_or_create(
                bus_number=data['bus_number'],
                defaults=data
            )
            buses.append(bus)
        
        return buses

    def create_route_stops(self, routes):
        """Create stops for each route"""
        
        # Route 1: Chandigarh - Amritsar
        stops_route_1 = [
            {'stop_name': 'Chandigarh ISBT', 'latitude': Decimal('30.7333'), 'longitude': Decimal('76.7794'), 'stop_order': 1, 'scheduled_arrival_time': time(6, 0), 'scheduled_departure_time': time(6, 0), 'is_major_stop': True},
            {'stop_name': 'Mohali Bus Stand', 'latitude': Decimal('30.7046'), 'longitude': Decimal('76.7179'), 'stop_order': 2, 'scheduled_arrival_time': time(6, 20), 'scheduled_departure_time': time(6, 25), 'is_major_stop': False},
            {'stop_name': 'Rajpura Junction', 'latitude': Decimal('30.4781'), 'longitude': Decimal('76.5937'), 'stop_order': 3, 'scheduled_arrival_time': time(6, 55), 'scheduled_departure_time': time(7, 0), 'is_major_stop': False},
            {'stop_name': 'Ludhiana Bypass', 'latitude': Decimal('30.9010'), 'longitude': Decimal('75.8573'), 'stop_order': 4, 'scheduled_arrival_time': time(7, 45), 'scheduled_departure_time': time(7, 55), 'is_major_stop': True},
            {'stop_name': 'Jalandhar City', 'latitude': Decimal('31.3260'), 'longitude': Decimal('75.5762'), 'stop_order': 5, 'scheduled_arrival_time': time(8, 50), 'scheduled_departure_time': time(9, 0), 'is_major_stop': True},
            {'stop_name': 'Amritsar Bus Stand', 'latitude': Decimal('31.6340'), 'longitude': Decimal('74.8723'), 'stop_order': 6, 'scheduled_arrival_time': time(11, 0), 'scheduled_departure_time': time(11, 0), 'is_major_stop': True},
        ]
        
        # Route 2: Ludhiana - Jalandhar
        stops_route_2 = [
            {'stop_name': 'Ludhiana Bus Stand', 'latitude': Decimal('30.9010'), 'longitude': Decimal('75.8573'), 'stop_order': 1, 'scheduled_arrival_time': time(7, 0), 'scheduled_departure_time': time(7, 0), 'is_major_stop': True},
            {'stop_name': 'Phillaur', 'latitude': Decimal('31.0182'), 'longitude': Decimal('75.7917'), 'stop_order': 2, 'scheduled_arrival_time': time(7, 40), 'scheduled_departure_time': time(7, 45), 'is_major_stop': False},
            {'stop_name': 'Jalandhar City', 'latitude': Decimal('31.3260'), 'longitude': Decimal('75.5762'), 'stop_order': 3, 'scheduled_arrival_time': time(9, 0), 'scheduled_departure_time': time(9, 0), 'is_major_stop': True},
        ]
        
        # Route 3: Patiala - Bathinda
        stops_route_3 = [
            {'stop_name': 'Patiala Bus Terminal', 'latitude': Decimal('30.3398'), 'longitude': Decimal('76.3869'), 'stop_order': 1, 'scheduled_arrival_time': time(8, 0), 'scheduled_departure_time': time(8, 0), 'is_major_stop': True},
            {'stop_name': 'Nabha', 'latitude': Decimal('30.3777'), 'longitude': Decimal('76.1527'), 'stop_order': 2, 'scheduled_arrival_time': time(8, 45), 'scheduled_departure_time': time(8, 50), 'is_major_stop': False},
            {'stop_name': 'Sangrur', 'latitude': Decimal('30.2449'), 'longitude': Decimal('75.8428'), 'stop_order': 3, 'scheduled_arrival_time': time(9, 40), 'scheduled_departure_time': time(9, 45), 'is_major_stop': True},
            {'stop_name': 'Bathinda Junction', 'latitude': Decimal('30.2110'), 'longitude': Decimal('74.9455'), 'stop_order': 4, 'scheduled_arrival_time': time(10, 30), 'scheduled_departure_time': time(10, 30), 'is_major_stop': True},
        ]
        
        # Route 4: Mohali - Pathankot
        stops_route_4 = [
            {'stop_name': 'Mohali Phase 7', 'latitude': Decimal('30.7046'), 'longitude': Decimal('76.7179'), 'stop_order': 1, 'scheduled_arrival_time': time(5, 30), 'scheduled_departure_time': time(5, 30), 'is_major_stop': True},
            {'stop_name': 'Rupnagar', 'latitude': Decimal('30.9646'), 'longitude': Decimal('76.5270'), 'stop_order': 2, 'scheduled_arrival_time': time(6, 30), 'scheduled_departure_time': time(6, 35), 'is_major_stop': False},
            {'stop_name': 'Hoshiarpur', 'latitude': Decimal('31.5346'), 'longitude': Decimal('75.9119'), 'stop_order': 3, 'scheduled_arrival_time': time(7, 45), 'scheduled_departure_time': time(7, 55), 'is_major_stop': True},
            {'stop_name': 'Pathankot Railway Station', 'latitude': Decimal('32.2746'), 'longitude': Decimal('75.6521'), 'stop_order': 4, 'scheduled_arrival_time': time(10, 0), 'scheduled_departure_time': time(10, 0), 'is_major_stop': True},
        ]
        
        # Route 5: Chandigarh Circular (Demo route)
        stops_route_5 = [
            {'stop_name': 'Chandigarh ISBT', 'latitude': Decimal('30.7333'), 'longitude': Decimal('76.7794'), 'stop_order': 1, 'scheduled_arrival_time': time(6, 0), 'scheduled_departure_time': time(6, 0), 'is_major_stop': True},
            {'stop_name': 'Sector 17', 'latitude': Decimal('30.7409'), 'longitude': Decimal('76.7828'), 'stop_order': 2, 'scheduled_arrival_time': time(6, 15), 'scheduled_departure_time': time(6, 18), 'is_major_stop': True},
            {'stop_name': 'Sector 43', 'latitude': Decimal('30.7156'), 'longitude': Decimal('76.7494'), 'stop_order': 3, 'scheduled_arrival_time': time(6, 35), 'scheduled_departure_time': time(6, 38), 'is_major_stop': False},
            {'stop_name': 'Panjab University', 'latitude': Decimal('30.7609'), 'longitude': Decimal('76.7683'), 'stop_order': 4, 'scheduled_arrival_time': time(6, 55), 'scheduled_departure_time': time(6, 58), 'is_major_stop': True},
            {'stop_name': 'Chandigarh ISBT', 'latitude': Decimal('30.7333'), 'longitude': Decimal('76.7794'), 'stop_order': 5, 'scheduled_arrival_time': time(7, 30), 'scheduled_departure_time': time(7, 30), 'is_major_stop': True},
        ]
        
        # Create stops for all routes
        route_stops_map = {
            routes[0]: stops_route_1,
            routes[1]: stops_route_2,
            routes[2]: stops_route_3,
            routes[3]: stops_route_4,
            routes[4]: stops_route_5,
        }
        
        for route, stops in route_stops_map.items():
            for stop_data in stops:
                RouteStop.objects.get_or_create(
                    route=route,
                    stop_order=stop_data['stop_order'],
                    defaults=stop_data
                )

    def create_schedules(self, buses):
        """Create bus schedules for all days"""
        days = ['MONDAY', 'TUESDAY', 'WEDNESDAY', 'THURSDAY', 'FRIDAY', 'SATURDAY', 'SUNDAY']
        
        for bus in buses:
            trips_per_day = bus.route.trips_per_day
            
            for day in days:
                for trip in range(1, trips_per_day + 1):
                    start_hour = 6 + (trip - 1) * 3  # Start at 6 AM, then 9 AM, 12 PM, etc.
                    end_hour = start_hour + (bus.route.estimated_duration_minutes // 60)
                    
                    BusSchedule.objects.get_or_create(
                        bus=bus,
                        day_of_week=day,
                        trip_number=trip,
                        defaults={
                            'start_time': time(start_hour % 24, 0),
                            'end_time': time(end_hour % 24, 0),
                            'is_active': True
                        }
                    )

    def create_initial_gps_logs(self, buses):
        """Create initial GPS logs for all buses at their start locations"""
        for bus in buses:
            # Get first stop of route
            first_stop = bus.route.stops.filter(stop_order=1).first()
            
            if first_stop:
                # Create GPS log at first stop
                GPSLog.objects.get_or_create(
                    bus=bus,
                    timestamp=timezone.now(),
                    defaults={
                        'latitude': first_stop.latitude,
                        'longitude': first_stop.longitude,
                        'speed_kmh': Decimal('0.00'),
                        'accuracy_meters': Decimal('5.00'),
                        'is_synced': True
                    }
                )
