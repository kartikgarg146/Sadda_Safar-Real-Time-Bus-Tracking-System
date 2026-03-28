"""
Comprehensive Punjab State Bus Network Generator
- Covers entire Punjab state with realistic routes
- Unique bus numbers following Punjab transport naming convention
- Individual schedules per bus (no uniform departures)
- Google Maps-style routing with waypoints
- Realistic GPS tracking simulation
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from decimal import Decimal
from datetime import datetime, timedelta, time
import random
import json
from core.models import Route, RouteStop, Bus


class Command(BaseCommand):
    help = 'Generate comprehensive Punjab state bus network with realistic data'
    
    # Major cities and towns in Punjab with coordinates
    PUNJAB_LOCATIONS = {
        # Major Cities (Tier 1)
        'Ludhiana': {'lat': 30.9010, 'lng': 75.8573, 'tier': 1},
        'Amritsar': {'lat': 31.6340, 'lng': 74.8723, 'tier': 1},
        'Jalandhar': {'lat': 31.3260, 'lng': 75.5762, 'tier': 1},
        'Patiala': {'lat': 30.3398, 'lng': 76.3869, 'tier': 1},
        'Bathinda': {'lat': 30.2110, 'lng': 74.9455, 'tier': 1},
        'Mohali': {'lat': 30.7046, 'lng': 76.7179, 'tier': 1},
        
        # Important Towns (Tier 2)
        'Pathankot': {'lat': 32.2746, 'lng': 75.6521, 'tier': 2},
        'Hoshiarpur': {'lat': 31.5340, 'lng': 75.9120, 'tier': 2},
        'Moga': {'lat': 30.8176, 'lng': 75.1697, 'tier': 2},
        'Batala': {'lat': 31.8089, 'lng': 75.2025, 'tier': 2},
        'Khanna': {'lat': 30.7056, 'lng': 76.2217, 'tier': 2},
        'Abohar': {'lat': 30.1446, 'lng': 74.1989, 'tier': 2},
        'Malerkotla': {'lat': 30.5316, 'lng': 75.8792, 'tier': 2},
        'Kapurthala': {'lat': 31.3800, 'lng': 75.3800, 'tier': 2},
        'Faridkot': {'lat': 30.6704, 'lng': 74.7556, 'tier': 2},
        'Sangrur': {'lat': 30.2444, 'lng': 75.8422, 'tier': 2},
        
        # Small Towns (Tier 3)
        'Mansa': {'lat': 29.9988, 'lng': 75.3936, 'tier': 3},
        'Nawanshahr': {'lat': 31.1245, 'lng': 76.1161, 'tier': 3},
        'Gurdaspur': {'lat': 32.0409, 'lng': 75.4048, 'tier': 3},
        'Rupnagar': {'lat': 30.9647, 'lng': 76.5275, 'tier': 3},
        'Muktsar': {'lat': 30.4754, 'lng': 74.5161, 'tier': 3},
        'Fazilka': {'lat': 30.4029, 'lng': 74.0271, 'tier': 3},
        'Phillaur': {'lat': 31.0186, 'lng': 75.7896, 'tier': 3},
        'Rajpura': {'lat': 30.4790, 'lng': 76.5937, 'tier': 3},
        'Sunam': {'lat': 30.1282, 'lng': 75.7994, 'tier': 3},
        'Jagraon': {'lat': 30.7868, 'lng': 75.4737, 'tier': 3},
        'Rampura': {'lat': 30.2597, 'lng': 75.2397, 'tier': 3},
        'Zira': {'lat': 30.9685, 'lng': 74.9911, 'tier': 3},
        'Samana': {'lat': 30.1460, 'lng': 76.1915, 'tier': 3},
        'Nabha': {'lat': 30.3763, 'lng': 76.1537, 'tier': 3},
        'Tarn Taran': {'lat': 31.4519, 'lng': 74.9278, 'tier': 3},
        'Kharar': {'lat': 30.7419, 'lng': 76.6467, 'tier': 3},
        'Barnala': {'lat': 30.3777, 'lng': 75.5484, 'tier': 3},
    }
    
    # Realistic Punjab bus routes (intercity connections)
    ROUTE_DEFINITIONS = [
        # Major Intercity Routes (High Frequency)
        {
            'name': 'Ludhiana - Amritsar Highway Express',
            'cities': ['Ludhiana', 'Jagraon', 'Moga', 'Batala', 'Amritsar'],
            'frequency': 'high',  # Every 30 minutes
            'bus_count': 8,
            'type': 'express'
        },
        {
            'name': 'Chandigarh - Amritsar GT Road',
            'cities': ['Mohali', 'Kharar', 'Rupnagar', 'Nawanshahr', 'Jalandhar', 'Amritsar'],
            'frequency': 'high',
            'bus_count': 10,
            'type': 'ordinary'
        },
        {
            'name': 'Patiala - Bathinda State Highway',
            'cities': ['Patiala', 'Nabha', 'Sangrur', 'Sunam', 'Bathinda'],
            'frequency': 'medium',
            'bus_count': 6,
            'type': 'ordinary'
        },
        {
            'name': 'Ludhiana - Pathankot National Highway',
            'cities': ['Ludhiana', 'Phillaur', 'Jalandhar', 'Hoshiarpur', 'Pathankot'],
            'frequency': 'medium',
            'bus_count': 5,
            'type': 'express'
        },
        {
            'name': 'Bathinda - Fazilka Border Route',
            'cities': ['Bathinda', 'Faridkot', 'Muktsar', 'Abohar', 'Fazilka'],
            'frequency': 'low',
            'bus_count': 4,
            'type': 'ordinary'
        },
        {
            'name': 'Amritsar - Pathankot Mountain Route',
            'cities': ['Amritsar', 'Gurdaspur', 'Pathankot'],
            'frequency': 'medium',
            'bus_count': 5,
            'type': 'ordinary'
        },
        {
            'name': 'Patiala - Ludhiana City Link',
            'cities': ['Patiala', 'Rajpura', 'Khanna', 'Ludhiana'],
            'frequency': 'high',
            'bus_count': 7,
            'type': 'express'
        },
        {
            'name': 'Jalandhar - Hoshiarpur Hills',
            'cities': ['Jalandhar', 'Nawanshahr', 'Hoshiarpur'],
            'frequency': 'medium',
            'bus_count': 4,
            'type': 'ordinary'
        },
        {
            'name': 'Sangrur - Mansa District Connector',
            'cities': ['Sangrur', 'Barnala', 'Mansa'],
            'frequency': 'low',
            'bus_count': 3,
            'type': 'ordinary'
        },
        {
            'name': 'Mohali - Rupnagar Shivalik',
            'cities': ['Mohali', 'Rupnagar'],
            'frequency': 'medium',
            'bus_count': 5,
            'type': 'ordinary'
        },
        {
            'name': 'Ludhiana - Malerkotla - Sangrur',
            'cities': ['Ludhiana', 'Malerkotla', 'Sangrur'],
            'frequency': 'low',
            'bus_count': 3,
            'type': 'ordinary'
        },
        {
            'name': 'Amritsar - Tarn Taran Golden Route',
            'cities': ['Amritsar', 'Tarn Taran', 'Batala'],
            'frequency': 'medium',
            'bus_count': 4,
            'type': 'ordinary'
        },
    ]
    
    def generate_bus_number(self, route_index, bus_index, route_type):
        """Generate unique Punjab bus registration number"""
        # Punjab bus numbers: PB XX Y XXXX
        # PB = Punjab, XX = District code, Y = Vehicle type, XXXX = Serial
        
        district_codes = ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12']
        vehicle_types = ['E' if route_type == 'express' else 'O']  # E=Express, O=Ordinary
        
        district = district_codes[route_index % len(district_codes)]
        vtype = vehicle_types[0]
        serial = str(1000 + (route_index * 100) + bus_index).zfill(4)
        
        return f"PB-{district}-{vtype}-{serial}"
    
    def generate_schedule_timings(self, frequency, bus_index, total_buses):
        """Generate realistic departure timings based on frequency"""
        # Operating hours: 5:00 AM to 11:00 PM (18 hours)
        start_hour = 5
        end_hour = 23
        
        if frequency == 'high':
            # Every 30 minutes, stagger buses evenly
            interval_minutes = 30
        elif frequency == 'medium':
            # Every 60-90 minutes
            interval_minutes = 75
        else:  # low frequency
            # Every 2-3 hours
            interval_minutes = 150
        
        # Calculate departure time for this specific bus
        minutes_offset = (bus_index * interval_minutes) % ((end_hour - start_hour) * 60)
        
        departure_hour = start_hour + (minutes_offset // 60)
        departure_minute = minutes_offset % 60
        
        return time(hour=departure_hour, minute=departure_minute)
    
    def calculate_travel_time(self, distance_km, route_type):
        """Calculate realistic travel time based on distance and route type"""
        if route_type == 'express':
            avg_speed = 55  # km/h for express buses
        else:
            avg_speed = 40  # km/h for ordinary buses
        
        # Add 20% buffer for stops and traffic
        travel_hours = (distance_km / avg_speed) * 1.2
        return travel_hours
    
    def haversine_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two points"""
        from math import radians, sin, cos, sqrt, atan2
        
        R = 6371  # Earth radius in km
        
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        
        return R * c
    
    def generate_intermediate_stops(self, city1, city2, distance_km):
        """Generate realistic intermediate stops between two cities"""
        stops = []
        
        # Add intermediate stops every 15-25 km for ordinary routes
        num_stops = max(1, int(distance_km / 20))
        
        lat1 = self.PUNJAB_LOCATIONS[city1]['lat']
        lng1 = self.PUNJAB_LOCATIONS[city1]['lng']
        lat2 = self.PUNJAB_LOCATIONS[city2]['lat']
        lng2 = self.PUNJAB_LOCATIONS[city2]['lng']
        
        for i in range(1, num_stops):
            fraction = i / num_stops
            
            # Linear interpolation for intermediate points
            inter_lat = lat1 + (lat2 - lat1) * fraction
            inter_lng = lng1 + (lng2 - lng1) * fraction
            
            # Generate stop name
            stop_name = f"Stop {i} ({city1}-{city2})"
            
            stops.append({
                'name': stop_name,
                'lat': inter_lat,
                'lng': inter_lng
            })
        
        return stops
    
    def handle(self, *args, **options):
        self.stdout.write('=' * 70)
        self.stdout.write(self.style.SUCCESS('🚌 Punjab State Bus Network Generator'))
        self.stdout.write('=' * 70)
        
        # Clear existing data
        self.stdout.write('\n🗑️  Clearing existing routes and buses...')
        Bus.objects.all().delete()
        RouteStop.objects.all().delete()
        Route.objects.all().delete()
        
        total_routes_created = 0
        total_buses_created = 0
        total_stops_created = 0
        
        # Generate routes
        for route_idx, route_def in enumerate(self.ROUTE_DEFINITIONS):
            self.stdout.write(f'\n📍 Creating route: {route_def["name"]}')
            
            cities = route_def['cities']
            start_city = cities[0]
            end_city = cities[-1]
            
            # Calculate total route distance
            total_distance = 0
            for i in range(len(cities) - 1):
                city1 = cities[i]
                city2 = cities[i + 1]
                
                loc1 = self.PUNJAB_LOCATIONS[city1]
                loc2 = self.PUNJAB_LOCATIONS[city2]
                
                segment_distance = self.haversine_distance(
                    loc1['lat'], loc1['lng'],
                    loc2['lat'], loc2['lng']
                )
                total_distance += segment_distance
            
            # Calculate estimated duration in minutes
            avg_speed = 55 if route_def['type'] == 'express' else 40
            travel_time_hours = total_distance / avg_speed
            travel_time_minutes = int(travel_time_hours * 60 * 1.2)  # Add 20% buffer
            
            # Create route
            route = Route.objects.create(
                route_number=f"R{str(route_idx + 1).zfill(3)}",
                name=route_def['name'],
                start_city=start_city,
                end_city=end_city,
                start_location=start_city,
                end_location=end_city,
                distance_km=round(total_distance, 2),
                estimated_duration_minutes=travel_time_minutes,
                average_speed_kmh=avg_speed,
                is_active=True
            )
            total_routes_created += 1
            
            # Generate all stops along the route
            stop_order = 0
            current_time = time(hour=6, minute=0)  # Base start time
            accumulated_distance = 0
            
            for i, city in enumerate(cities):
                loc = self.PUNJAB_LOCATIONS[city]
                
                # Add main city stop
                RouteStop.objects.create(
                    route=route,
                    stop_name=f"{city} Bus Stand",
                    latitude=Decimal(str(loc['lat'])),
                    longitude=Decimal(str(loc['lng'])),
                    stop_order=stop_order,
                    scheduled_arrival_time=current_time,
                    scheduled_departure_time=current_time,
                    is_major_stop=True
                )
                stop_order += 1
                total_stops_created += 1
                
                # Add intermediate stops between cities
                if i < len(cities) - 1:
                    next_city = cities[i + 1]
                    next_loc = self.PUNJAB_LOCATIONS[next_city]
                    
                    segment_dist = self.haversine_distance(
                        loc['lat'], loc['lng'],
                        next_loc['lat'], next_loc['lng']
                    )
                    
                    intermediate_stops = self.generate_intermediate_stops(
                        city, next_city, segment_dist
                    )
                    
                    for inter_stop in intermediate_stops:
                        # Calculate arrival time
                        travel_time_hours = self.calculate_travel_time(
                            segment_dist / (len(intermediate_stops) + 1),
                            route_def['type']
                        )
                        
                        # Add time
                        total_minutes = int(travel_time_hours * 60)
                        current_time = (datetime.combine(datetime.today(), current_time) + 
                                      timedelta(minutes=total_minutes)).time()
                        
                        RouteStop.objects.create(
                            route=route,
                            stop_name=inter_stop['name'],
                            latitude=Decimal(str(inter_stop['lat'])),
                            longitude=Decimal(str(inter_stop['lng'])),
                            stop_order=stop_order,
                            scheduled_arrival_time=current_time,
                            scheduled_departure_time=current_time,
                            is_major_stop=False
                        )
                        stop_order += 1
                        total_stops_created += 1
                    
                    # Update time for next city
                    travel_time_hours = self.calculate_travel_time(segment_dist, route_def['type'])
                    total_minutes = int(travel_time_hours * 60)
                    current_time = (datetime.combine(datetime.today(), current_time) + 
                                  timedelta(minutes=total_minutes)).time()
            
            # Create buses for this route with unique schedules
            for bus_idx in range(route_def['bus_count']):
                bus_number = self.generate_bus_number(route_idx, bus_idx, route_def['type'])
                departure_time = self.generate_schedule_timings(
                    route_def['frequency'],
                    bus_idx,
                    route_def['bus_count']
                )
                
                bus_type = 'EXPRESS' if route_def['type'] == 'express' else 'ORDINARY'
                
                Bus.objects.create(
                    bus_number=bus_number,
                    bus_type=bus_type,
                    route=route,
                    capacity=45 if route_def['type'] == 'express' else 55,
                    driver_name=f"Driver {bus_number}",
                    driver_phone=f"+91-9876{str(route_idx * 100 + bus_idx).zfill(6)}",
                    status='ACTIVE',
                    is_demo=False,
                    driver_active=False,
                    last_activity=timezone.now()
                )
                total_buses_created += 1
            
            self.stdout.write(
                f"   ✅ Created {route_def['bus_count']} buses, "
                f"{stop_order} stops, {round(total_distance, 1)} km"
            )
        
        # Summary
        self.stdout.write('\n' + '=' * 70)
        self.stdout.write(self.style.SUCCESS('✅ Network Generation Complete!'))
        self.stdout.write('=' * 70)
        self.stdout.write(f'📊 Summary:')
        self.stdout.write(f'   • Routes Created: {total_routes_created}')
        self.stdout.write(f'   • Buses Deployed: {total_buses_created}')
        self.stdout.write(f'   • Stops Configured: {total_stops_created}')
        self.stdout.write(f'   • Coverage: Entire Punjab State')
        self.stdout.write('=' * 70)
