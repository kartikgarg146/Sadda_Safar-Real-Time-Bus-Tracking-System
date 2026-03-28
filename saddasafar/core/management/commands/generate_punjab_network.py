"""
Intelligent Punjab Bus Network Dataset Generator
Creates realistic bus routes connecting major cities and towns in Punjab
"""
from django.core.management.base import BaseCommand
from core.models import Route, RouteStop, Bus, BusSchedule
from datetime import time, datetime
import random


class Command(BaseCommand):
    help = 'Generate intelligent bus network dataset for Punjab'

    # Major cities and towns in Punjab with real coordinates
    PUNJAB_LOCATIONS = {
        # Major Cities
        'Chandigarh': {'lat': 30.7333, 'lng': 76.7794, 'type': 'major'},
        'Ludhiana': {'lat': 30.9010, 'lng': 75.8573, 'type': 'major'},
        'Amritsar': {'lat': 31.6340, 'lng': 74.8723, 'type': 'major'},
        'Jalandhar': {'lat': 31.3260, 'lng': 75.5762, 'type': 'major'},
        'Patiala': {'lat': 30.3398, 'lng': 76.3869, 'type': 'major'},
        'Bathinda': {'lat': 30.2110, 'lng': 74.9455, 'type': 'major'},
        'Mohali': {'lat': 30.7046, 'lng': 76.7179, 'type': 'major'},
        'Pathankot': {'lat': 32.2746, 'lng': 75.6521, 'type': 'major'},
        'Hoshiarpur': {'lat': 31.5380, 'lng': 75.9110, 'type': 'major'},
        'Batala': {'lat': 31.8089, 'lng': 75.2047, 'type': 'major'},
        
        # Important Towns
        'Moga': {'lat': 30.8158, 'lng': 75.1705, 'type': 'town'},
        'Mansa': {'lat': 29.9988, 'lng': 75.3936, 'type': 'town'},
        'Sangrur': {'lat': 30.2450, 'lng': 75.8425, 'type': 'town'},
        'Firozpur': {'lat': 30.9257, 'lng': 74.6142, 'type': 'town'},
        'Kapurthala': {'lat': 31.3800, 'lng': 75.3800, 'type': 'town'},
        'Faridkot': {'lat': 30.6704, 'lng': 74.7559, 'type': 'town'},
        'Muktsar': {'lat': 30.4756, 'lng': 74.5156, 'type': 'town'},
        'Barnala': {'lat': 30.3738, 'lng': 75.5484, 'type': 'town'},
        'Malerkotla': {'lat': 30.5312, 'lng': 75.8809, 'type': 'town'},
        'Khanna': {'lat': 30.7055, 'lng': 76.2219, 'type': 'town'},
        'Phagwara': {'lat': 31.2249, 'lng': 75.7730, 'type': 'town'},
        'Rajpura': {'lat': 30.4825, 'lng': 76.5939, 'type': 'town'},
        'Nabha': {'lat': 30.3762, 'lng': 76.1530, 'type': 'town'},
        'Abohar': {'lat': 30.1446, 'lng': 74.1989, 'type': 'town'},
        'Fazilka': {'lat': 30.4028, 'lng': 74.0281, 'type': 'town'},
    }

    # Strategic route definitions (connecting major economic/religious centers)
    STRATEGIC_ROUTES = [
        # Major corridors - EXPRESS routes
        {
            'name': 'Chandigarh - Amritsar Express',
            'cities': ['Chandigarh', 'Mohali', 'Rajpura', 'Khanna', 'Ludhiana', 
                      'Jalandhar', 'Phagwara', 'Batala', 'Amritsar'],
            'type': 'EXPRESS',
            'frequency': 'high'
        },
        {
            'name': 'Ludhiana - Bathinda Highway',
            'cities': ['Ludhiana', 'Khanna', 'Sangrur', 'Barnala', 'Mansa', 'Bathinda'],
            'type': 'EXPRESS',
            'frequency': 'high'
        },
        {
            'name': 'Chandigarh - Patiala - Bathinda',
            'cities': ['Chandigarh', 'Mohali', 'Patiala', 'Nabha', 'Sangrur', 'Bathinda'],
            'type': 'DELUXE',
            'frequency': 'high'
        },
        {
            'name': 'Amritsar - Pathankot Border',
            'cities': ['Amritsar', 'Batala', 'Pathankot'],
            'type': 'ORDINARY',
            'frequency': 'medium'
        },
        {
            'name': 'Jalandhar - Hoshiarpur Circuit',
            'cities': ['Jalandhar', 'Phagwara', 'Hoshiarpur'],
            'type': 'ORDINARY',
            'frequency': 'medium'
        },
        {
            'name': 'Bathinda - Fazilka Border',
            'cities': ['Bathinda', 'Faridkot', 'Muktsar', 'Abohar', 'Fazilka'],
            'type': 'ORDINARY',
            'frequency': 'medium'
        },
        {
            'name': 'Patiala - Ludhiana Link',
            'cities': ['Patiala', 'Rajpura', 'Khanna', 'Ludhiana'],
            'type': 'EXPRESS',
            'frequency': 'high'
        },
        {
            'name': 'Mohali - Ludhiana Direct',
            'cities': ['Mohali', 'Chandigarh', 'Rajpura', 'Khanna', 'Ludhiana'],
            'type': 'AC',
            'frequency': 'high'
        },
        {
            'name': 'Amritsar - Jalandhar - Ludhiana',
            'cities': ['Amritsar', 'Batala', 'Jalandhar', 'Phagwara', 'Ludhiana'],
            'type': 'DELUXE',
            'frequency': 'high'
        },
        {
            'name': 'Chandigarh - Bathinda Super Fast',
            'cities': ['Chandigarh', 'Patiala', 'Sangrur', 'Bathinda'],
            'type': 'AC',
            'frequency': 'high'
        },
        
        # Additional comprehensive routes
        {
            'name': 'Chandigarh - Jalandhar Express',
            'cities': ['Chandigarh', 'Mohali', 'Rajpura', 'Ludhiana', 'Jalandhar'],
            'type': 'EXPRESS',
            'frequency': 'high'
        },
        {
            'name': 'Chandigarh - Pathankot',
            'cities': ['Chandigarh', 'Mohali', 'Hoshiarpur', 'Pathankot'],
            'type': 'DELUXE',
            'frequency': 'medium'
        },
        {
            'name': 'Ludhiana - Amritsar Direct',
            'cities': ['Ludhiana', 'Jalandhar', 'Amritsar'],
            'type': 'AC',
            'frequency': 'high'
        },
        {
            'name': 'Ludhiana - Pathankot',
            'cities': ['Ludhiana', 'Jalandhar', 'Hoshiarpur', 'Pathankot'],
            'type': 'EXPRESS',
            'frequency': 'medium'
        },
        {
            'name': 'Patiala - Amritsar',
            'cities': ['Patiala', 'Rajpura', 'Ludhiana', 'Jalandhar', 'Amritsar'],
            'type': 'DELUXE',
            'frequency': 'medium'
        },
        {
            'name': 'Patiala - Bathinda Direct',
            'cities': ['Patiala', 'Sangrur', 'Bathinda'],
            'type': 'EXPRESS',
            'frequency': 'high'
        },
        {
            'name': 'Bathinda - Amritsar',
            'cities': ['Bathinda', 'Mansa', 'Moga', 'Jalandhar', 'Amritsar'],
            'type': 'ORDINARY',
            'frequency': 'medium'
        },
        {
            'name': 'Bathinda - Ludhiana',
            'cities': ['Bathinda', 'Mansa', 'Sangrur', 'Khanna', 'Ludhiana'],
            'type': 'EXPRESS',
            'frequency': 'high'
        },
        {
            'name': 'Bathinda - Chandigarh via Patiala',
            'cities': ['Bathinda', 'Sangrur', 'Patiala', 'Mohali', 'Chandigarh'],
            'type': 'AC',
            'frequency': 'medium'
        },
        {
            'name': 'Amritsar - Batala - Pathankot',
            'cities': ['Amritsar', 'Batala', 'Pathankot'],
            'type': 'ORDINARY',
            'frequency': 'high'
        },
        {
            'name': 'Jalandhar - Pathankot Direct',
            'cities': ['Jalandhar', 'Hoshiarpur', 'Pathankot'],
            'type': 'EXPRESS',
            'frequency': 'medium'
        },
        {
            'name': 'Jalandhar - Bathinda',
            'cities': ['Jalandhar', 'Moga', 'Barnala', 'Bathinda'],
            'type': 'ORDINARY',
            'frequency': 'low'
        },
        {
            'name': 'Moga - Ludhiana - Chandigarh',
            'cities': ['Moga', 'Ludhiana', 'Khanna', 'Rajpura', 'Chandigarh'],
            'type': 'ORDINARY',
            'frequency': 'medium'
        },
        {
            'name': 'Faridkot - Bathinda - Mansa',
            'cities': ['Faridkot', 'Bathinda', 'Mansa'],
            'type': 'ORDINARY',
            'frequency': 'medium'
        },
        {
            'name': 'Barnala - Sangrur - Patiala',
            'cities': ['Barnala', 'Sangrur', 'Patiala'],
            'type': 'ORDINARY',
            'frequency': 'medium'
        },
        {
            'name': 'Khanna - Ludhiana - Jalandhar',
            'cities': ['Khanna', 'Ludhiana', 'Jalandhar'],
            'type': 'EXPRESS',
            'frequency': 'high'
        },
        {
            'name': 'Rajpura - Patiala - Nabha',
            'cities': ['Rajpura', 'Patiala', 'Nabha'],
            'type': 'ORDINARY',
            'frequency': 'medium'
        },
        {
            'name': 'Phagwara - Jalandhar - Amritsar',
            'cities': ['Phagwara', 'Jalandhar', 'Batala', 'Amritsar'],
            'type': 'EXPRESS',
            'frequency': 'high'
        },
        {
            'name': 'Hoshiarpur - Jalandhar - Ludhiana',
            'cities': ['Hoshiarpur', 'Phagwara', 'Jalandhar', 'Ludhiana'],
            'type': 'ORDINARY',
            'frequency': 'medium'
        },
        {
            'name': 'Abohar - Fazilka - Firozpur',
            'cities': ['Abohar', 'Fazilka', 'Firozpur'],
            'type': 'ORDINARY',
            'frequency': 'low'
        },
        {
            'name': 'Firozpur - Bathinda',
            'cities': ['Firozpur', 'Faridkot', 'Bathinda'],
            'type': 'ORDINARY',
            'frequency': 'medium'
        },
        {
            'name': 'Muktsar - Bathinda - Barnala',
            'cities': ['Muktsar', 'Bathinda', 'Barnala'],
            'type': 'ORDINARY',
            'frequency': 'low'
        },
        {
            'name': 'Malerkotla - Sangrur - Bathinda',
            'cities': ['Malerkotla', 'Sangrur', 'Bathinda'],
            'type': 'ORDINARY',
            'frequency': 'medium'
        },
        {
            'name': 'Nabha - Patiala - Chandigarh',
            'cities': ['Nabha', 'Patiala', 'Mohali', 'Chandigarh'],
            'type': 'EXPRESS',
            'frequency': 'medium'
        },
        {
            'name': 'Kapurthala - Jalandhar - Ludhiana',
            'cities': ['Kapurthala', 'Jalandhar', 'Phagwara', 'Ludhiana'],
            'type': 'ORDINARY',
            'frequency': 'medium'
        },
        {
            'name': 'Mohali - Patiala Direct',
            'cities': ['Mohali', 'Patiala'],
            'type': 'EXPRESS',
            'frequency': 'high'
        },
        {
            'name': 'Chandigarh - Ludhiana Express',
            'cities': ['Chandigarh', 'Rajpura', 'Khanna', 'Ludhiana'],
            'type': 'AC',
            'frequency': 'high'
        },
        {
            'name': 'Amritsar - Chandigarh SuperFast',
            'cities': ['Amritsar', 'Jalandhar', 'Ludhiana', 'Rajpura', 'Chandigarh'],
            'type': 'AC',
            'frequency': 'high'
        },
        {
            'name': 'Bathinda - Jalandhar via Mansa',
            'cities': ['Bathinda', 'Mansa', 'Moga', 'Jalandhar'],
            'type': 'ORDINARY',
            'frequency': 'medium'
        },
        {
            'name': 'Patiala - Jalandhar',
            'cities': ['Patiala', 'Rajpura', 'Ludhiana', 'Jalandhar'],
            'type': 'EXPRESS',
            'frequency': 'medium'
        },
        {
            'name': 'Ludhiana - Hoshiarpur',
            'cities': ['Ludhiana', 'Phagwara', 'Hoshiarpur'],
            'type': 'ORDINARY',
            'frequency': 'medium'
        },
    ]

    def calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two points using Haversine formula"""
        import math
        R = 6371  # Earth's radius in km
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return R * c

    def generate_intermediate_stops(self, city1, city2, num_stops=3):
        """Generate intermediate bus stops between two cities"""
        loc1 = self.PUNJAB_LOCATIONS[city1]
        loc2 = self.PUNJAB_LOCATIONS[city2]
        
        stops = []
        for i in range(1, num_stops + 1):
            ratio = i / (num_stops + 1)
            lat = loc1['lat'] + (loc2['lat'] - loc1['lat']) * ratio
            lng = loc1['lng'] + (loc2['lng'] - loc1['lng']) * ratio
            
            stop_name = f"{city1}-{city2} Stop {i}"
            stops.append({
                'name': stop_name,
                'lat': lat,
                'lng': lng
            })
        
        return stops

    def create_route(self, route_def, route_index):
        """Create a route with all stops"""
        cities = route_def['cities']
        route_type = route_def['type']
        
        # Calculate total distance
        total_distance = 0
        for i in range(len(cities) - 1):
            if cities[i] in self.PUNJAB_LOCATIONS and cities[i+1] in self.PUNJAB_LOCATIONS:
                loc1 = self.PUNJAB_LOCATIONS[cities[i]]
                loc2 = self.PUNJAB_LOCATIONS[cities[i+1]]
                total_distance += self.calculate_distance(
                    loc1['lat'], loc1['lng'],
                    loc2['lat'], loc2['lng']
                )
        
        # Create route
        route_number = f"PB-{route_index:03d}"
        # Calculate estimated duration (assuming 40 km/h average speed)
        estimated_duration = int((total_distance / 40) * 60)  # Convert hours to minutes
        
        route = Route.objects.create(
            name=route_def['name'],
            route_number=route_number,
            start_location=cities[0],
            end_location=cities[-1],
            distance_km=round(total_distance, 2),
            estimated_duration_minutes=estimated_duration,
            is_active=True
        )
        
        self.stdout.write(f"  Creating route: {route.name} ({route_number})")
        
        # Create stops
        stop_order = 1
        distance_from_start = 0
        
        for i, city in enumerate(cities):
            if city not in self.PUNJAB_LOCATIONS:
                continue
                
            loc = self.PUNJAB_LOCATIONS[city]
            
            # Calculate arrival time (assuming 40 km/h average speed)
            hours_elapsed = distance_from_start / 40
            arrival_hour = 6 + int(hours_elapsed)
            arrival_minute = int((hours_elapsed % 1) * 60)
            
            # Departure time is 5 minutes after arrival for major stops, 2 minutes for others
            wait_minutes = 5 if loc['type'] == 'major' else 2
            departure_minute = (arrival_minute + wait_minutes) % 60
            departure_hour = arrival_hour + ((arrival_minute + wait_minutes) // 60)
            
            RouteStop.objects.create(
                route=route,
                stop_name=city,
                latitude=loc['lat'],
                longitude=loc['lng'],
                stop_order=stop_order,
                scheduled_arrival_time=time(
                    hour=min(arrival_hour, 23),
                    minute=arrival_minute
                ),
                scheduled_departure_time=time(
                    hour=min(departure_hour, 23),
                    minute=departure_minute
                ),
                is_major_stop=(loc['type'] == 'major')
            )
            
            stop_order += 1
            
            # Add intermediate stops
            if i < len(cities) - 1 and cities[i+1] in self.PUNJAB_LOCATIONS:
                next_loc = self.PUNJAB_LOCATIONS[cities[i+1]]
                segment_distance = self.calculate_distance(
                    loc['lat'], loc['lng'],
                    next_loc['lat'], next_loc['lng']
                )
                
                # Add 2-4 intermediate stops based on distance
                num_intermediate = min(4, max(2, int(segment_distance / 20)))
                intermediate_stops = self.generate_intermediate_stops(
                    city, cities[i+1], num_intermediate
                )
                
                for j, inter_stop in enumerate(intermediate_stops):
                    inter_distance = segment_distance * (j + 1) / (num_intermediate + 1)
                    distance_from_start += inter_distance
                    
                    hours_elapsed = distance_from_start / 40
                    arrival_hour = 6 + int(hours_elapsed)
                    arrival_minute = int((hours_elapsed % 1) * 60)
                    
                    # Intermediate stops have 1 minute wait
                    departure_minute = (arrival_minute + 1) % 60
                    departure_hour = arrival_hour + ((arrival_minute + 1) // 60)
                    
                    RouteStop.objects.create(
                        route=route,
                        stop_name=inter_stop['name'],
                        latitude=inter_stop['lat'],
                        longitude=inter_stop['lng'],
                        stop_order=stop_order,
                        scheduled_arrival_time=time(
                            hour=min(arrival_hour, 23),
                            minute=arrival_minute
                        ),
                        scheduled_departure_time=time(
                            hour=min(departure_hour, 23),
                            minute=departure_minute
                        ),
                        is_major_stop=False
                    )
                    stop_order += 1
                
                distance_from_start += segment_distance - sum(
                    segment_distance * (j + 1) / (num_intermediate + 1) 
                    for j in range(num_intermediate)
                )
        
        return route

    def create_buses_for_route(self, route, route_def):
        """Create buses for a route based on frequency"""
        frequency = route_def['frequency']
        route_type = route_def['type']
        
        # Determine number of buses based on frequency
        num_buses = {
            'high': 4,
            'medium': 2,
            'low': 1
        }.get(frequency, 1)
        
        # Day names mapping
        day_names = ['MONDAY', 'TUESDAY', 'WEDNESDAY', 'THURSDAY', 'FRIDAY', 'SATURDAY', 'SUNDAY']
        
        for i in range(num_buses):
            bus_number = f"PB{route.route_number.split('-')[1]}-{chr(65+i)}-{random.randint(1000,9999)}"
            
            # Random driver names
            driver_names = ['Rajinder Singh', 'Harpreet Kaur', 'Gurpreet Singh', 
                          'Manpreet Kaur', 'Jasvinder Singh', 'Kuldeep Kaur']
            
            bus = Bus.objects.create(
                bus_number=bus_number,
                bus_type=route_type,
                route=route,
                driver_name=random.choice(driver_names),
                driver_phone=f"+91{random.randint(7000000000, 9999999999)}",
                capacity=40 if route_type == 'ORDINARY' else 35,
                status='ACTIVE',
                is_demo=False
            )
            
            # Create schedules for weekdays
            for day_index in range(7):
                # Morning schedule
                start_hour = 6 + i*2  # Stagger departures
                end_hour = min(23, start_hour + int(route.estimated_duration_minutes / 60) + 1)
                
                BusSchedule.objects.create(
                    bus=bus,
                    day_of_week=day_names[day_index],
                    trip_number=1,
                    start_time=time(start_hour, 0),
                    end_time=time(end_hour, 0)
                )
        
        self.stdout.write(f"    Created {num_buses} buses for {route.name}")

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Starting Punjab bus network dataset generation...'))
        
        # Clear existing data
        self.stdout.write('Clearing existing routes and buses...')
        Route.objects.all().delete()
        Bus.objects.all().delete()
        
        # Create routes
        self.stdout.write(self.style.SUCCESS('\nCreating strategic routes:'))
        for i, route_def in enumerate(self.STRATEGIC_ROUTES, 1):
            route = self.create_route(route_def, i)
            self.create_buses_for_route(route, route_def)
        
        # Summary
        total_routes = Route.objects.count()
        total_stops = RouteStop.objects.count()
        total_buses = Bus.objects.count()
        
        self.stdout.write(self.style.SUCCESS('\n' + '='*60))
        self.stdout.write(self.style.SUCCESS('Dataset Generation Complete!'))
        self.stdout.write(self.style.SUCCESS('='*60))
        self.stdout.write(f"Total Routes: {total_routes}")
        self.stdout.write(f"Total Stops: {total_stops}")
        self.stdout.write(f"Total Buses: {total_buses}")
        self.stdout.write(self.style.SUCCESS('='*60))
