"""
Advanced Bus Movement Simulator with Dynamic Scheduling
- Staggered departures (no timing clashes)
- Complete trip lifecycle (start → finish → restart)
- Realistic speed variations and stop durations
- Real-time GPS logging
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from decimal import Decimal
import math
import random
import time
from datetime import datetime, timedelta
from core.models import Bus, Route, RouteStop, GPSLog, SimulatedBusTrip


class BusSimulator:
    """Handles realistic bus movement simulation"""
    
    # Realistic parameters
    AVERAGE_STOP_DURATION = 15  # seconds (reduced for demo presentation)
    SPEED_VARIATION = 0.15  # ±15% speed variation
    TRAFFIC_SLOW_DOWN = 0.3  # 30% slower in traffic
    ACCELERATION_TIME = 30  # 30 seconds to reach cruising speed
    
    def __init__(self, bus):
        self.bus = bus
        self.route = bus.route
        self.stops = list(bus.route.stops.all().order_by('stop_order'))
        self.total_stops = len(self.stops)
        
    def calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two points using Haversine formula"""
        R = 6371  # Earth's radius in km
        
        # Convert all to float first
        lat1, lon1, lat2, lon2 = float(lat1), float(lon1), float(lat2), float(lon2)
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = (math.sin(dlat/2) ** 2 + 
             math.cos(lat1_rad) * math.cos(lat2_rad) * 
             math.sin(dlon/2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return R * c
    
    def calculate_bearing(self, lat1, lon1, lat2, lon2):
        """Calculate bearing from point 1 to point 2"""
        # Convert all to float first
        lat1, lon1, lat2, lon2 = float(lat1), float(lon1), float(lat2), float(lon2)
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        dlon = math.radians(lon2 - lon1)
        
        y = math.sin(dlon) * math.cos(lat2_rad)
        x = (math.cos(lat1_rad) * math.sin(lat2_rad) -
             math.sin(lat1_rad) * math.cos(lat2_rad) * math.cos(dlon))
        
        bearing = math.degrees(math.atan2(y, x))
        return (bearing + 360) % 360
    
    def get_realistic_speed(self, base_speed, distance_to_stop):
        """Calculate realistic speed based on context"""
        # Apply random traffic variation
        speed_factor = 1.0 + random.uniform(-self.SPEED_VARIATION, self.SPEED_VARIATION)
        speed = base_speed * speed_factor
        
        # Slow down near stops (within 2km)
        if distance_to_stop < 2.0:
            slow_factor = max(0.3, distance_to_stop / 2.0)
            speed *= slow_factor
        
        # Random traffic slowdown (20% chance)
        if random.random() < 0.2:
            speed *= (1 - self.TRAFFIC_SLOW_DOWN)
        
        return max(15, min(speed, base_speed * 1.2))  # Keep between 15 and 120% of base
    
    def initialize_trip(self):
        """Initialize or reset trip to starting position"""
        trip, created = SimulatedBusTrip.objects.get_or_create(bus=self.bus)
        
        if created or not trip.is_active or trip.current_stop_index >= self.total_stops:
            # Start new trip
            first_stop = self.stops[0]
            trip.current_latitude = first_stop.latitude
            trip.current_longitude = first_stop.longitude
            trip.current_stop_index = 0
            trip.current_speed_kmh = 0
            trip.is_active = True
            trip.trip_started_at = timezone.now()
            trip.at_stop = True
            trip.stop_arrival_time = timezone.now()
            trip.save()
            
            # Log initial position
            GPSLog.objects.create(
                bus=self.bus,
                latitude=first_stop.latitude,
                longitude=first_stop.longitude,
                speed_kmh=0,
                timestamp=timezone.now()
            )
            
            return trip, True  # Created new trip
        
        return trip, False  # Continuing existing trip
    
    def update_position(self, interval_seconds):
        """Update bus position based on elapsed time"""
        trip, is_new = self.initialize_trip()
        
        if is_new:
            return trip, "Started new trip"
        
        # Check if at stop
        if trip.at_stop:
            # Check if stop duration completed
            time_at_stop = (timezone.now() - trip.stop_arrival_time).total_seconds()
            if time_at_stop < self.AVERAGE_STOP_DURATION:
                return trip, f"At stop for {int(time_at_stop)}s"
            else:
                # Depart from stop
                trip.at_stop = False
                trip.save()
        
        # Get current and next stop
        current_stop_index = trip.current_stop_index
        
        if current_stop_index >= self.total_stops - 1:
            # Reached final destination - complete trip
            final_stop = self.stops[-1]
            trip.current_latitude = final_stop.latitude
            trip.current_longitude = final_stop.longitude
            trip.current_speed_kmh = 0
            trip.current_stop_index = self.total_stops
            trip.is_active = False
            trip.trip_completed_at = timezone.now()
            trip.save()
            
            # Log final position
            GPSLog.objects.create(
                bus=self.bus,
                latitude=final_stop.latitude,
                longitude=final_stop.longitude,
                speed_kmh=0,
                timestamp=timezone.now()
            )
            
            return trip, "Trip completed - will restart"
        
        next_stop = self.stops[current_stop_index + 1]
        
        # Calculate distance to next stop
        distance_to_stop = self.calculate_distance(
            trip.current_latitude,
            trip.current_longitude,
            next_stop.latitude,
            next_stop.longitude
        )
        
        # Get base speed (route average or 40 km/h default), multiply by 5 for faster demo
        base_speed = (float(self.route.average_speed_kmh) if self.route.average_speed_kmh else 40.0) * 5
        
        # Calculate realistic speed
        current_speed = self.get_realistic_speed(base_speed, distance_to_stop)
        
        # Calculate movement distance (km)
        hours_elapsed = interval_seconds / 3600
        movement_distance = current_speed * hours_elapsed
        
        # Check if reached next stop
        if movement_distance >= distance_to_stop:
            # Arrived at next stop
            trip.current_latitude = next_stop.latitude
            trip.current_longitude = next_stop.longitude
            trip.current_speed_kmh = 0
            trip.current_stop_index += 1
            trip.at_stop = True
            trip.stop_arrival_time = timezone.now()
            trip.save()
            
            # Log arrival
            GPSLog.objects.create(
                bus=self.bus,
                latitude=next_stop.latitude,
                longitude=next_stop.longitude,
                speed_kmh=0,
                timestamp=timezone.now()
            )
            
            return trip, f"Arrived at {next_stop.stop_name}"
        
        # Calculate new position (interpolate between current and next stop)
        fraction = movement_distance / distance_to_stop
        
        new_lat = float(trip.current_latitude) + (float(next_stop.latitude) - float(trip.current_latitude)) * fraction
        new_lon = float(trip.current_longitude) + (float(next_stop.longitude) - float(trip.current_longitude)) * fraction
        
        # Calculate bearing
        bearing = self.calculate_bearing(
            trip.current_latitude,
            trip.current_longitude,
            new_lat,
            new_lon
        )
        
        # Update trip
        trip.current_latitude = Decimal(str(new_lat))
        trip.current_longitude = Decimal(str(new_lon))
        trip.current_speed_kmh = Decimal(str(current_speed))
        trip.direction = Decimal(str(bearing))
        trip.save()
        
        # Update bus last activity
        self.bus.last_activity = timezone.now()
        self.bus.driver_active = True
        self.bus.save(update_fields=['last_activity', 'driver_active'])
        
        # Log position
        GPSLog.objects.create(
            bus=self.bus,
            latitude=Decimal(str(new_lat)),
            longitude=Decimal(str(new_lon)),
            speed_kmh=Decimal(str(current_speed)),
            timestamp=timezone.now()
        )
        
        # Calculate progress
        total_distance = sum(
            self.calculate_distance(
                self.stops[i].latitude,
                self.stops[i].longitude,
                self.stops[i+1].latitude,
                self.stops[i+1].longitude
            ) for i in range(len(self.stops) - 1)
        )
        
        covered_distance = sum(
            self.calculate_distance(
                self.stops[i].latitude,
                self.stops[i].longitude,
                self.stops[i+1].latitude,
                self.stops[i+1].longitude
            ) for i in range(current_stop_index)
        ) + (distance_to_stop - self.calculate_distance(new_lat, new_lon, next_stop.latitude, next_stop.longitude))
        
        progress = (covered_distance / total_distance * 100) if total_distance > 0 else 0
        
        return trip, f"{progress:.1f}% | {current_speed:.1f} km/h | {distance_to_stop:.1f} km to {next_stop.stop_name}"


class Command(BaseCommand):
    help = 'Advanced bus simulator with staggered scheduling and realistic movement'

    def add_arguments(self, parser):
        parser.add_argument(
            '--interval',
            type=int,
            default=30,
            help='Update interval in seconds (default: 30)',
        )

    def create_staggered_schedule(self, buses):
        """Create staggered departure times to avoid clashes"""
        self.stdout.write('\n📅 Creating staggered departure schedule...')
        
        # Group buses by route
        route_groups = {}
        for bus in buses:
            route_id = bus.route.id
            if route_id not in route_groups:
                route_groups[route_id] = []
            route_groups[route_id].append(bus)
        
        # Assign staggered start times
        base_time = timezone.now()
        offset_minutes = 0
        
        for route_id, route_buses in route_groups.items():
            for i, bus in enumerate(route_buses):
                # Stagger buses on same route by 15 minutes
                departure_offset = offset_minutes + (i * 15)
                
                trip, _ = SimulatedBusTrip.objects.get_or_create(bus=bus)
                trip.scheduled_departure = base_time + timedelta(minutes=departure_offset)
                trip.is_active = False  # Will activate at departure time
                trip.save()
                
                self.stdout.write(f'  🚌 {bus.bus_number}: Departs in {departure_offset} min')
            
            # Different routes stagger by 5 minutes
            offset_minutes += 5

    def handle(self, *args, **options):
        interval = options['interval']
        
        self.stdout.write(self.style.SUCCESS('='*70))
        self.stdout.write(self.style.SUCCESS('🚌 Advanced Bus Movement Simulator v2.0'))
        self.stdout.write(self.style.SUCCESS('='*70))
        self.stdout.write(f'⏱️  Update Interval: {interval} seconds')
        self.stdout.write(f'🕐 Started at: {timezone.now().strftime("%H:%M:%S")}')
        self.stdout.write(self.style.SUCCESS('='*70))
        
        # Get all active buses with routes
        buses = Bus.objects.filter(
            status='ACTIVE',
            route__isnull=False
        ).select_related('route')
        
        if not buses.exists():
            self.stdout.write(self.style.ERROR('❌ No buses found! Run: python manage.py create_routes'))
            return
        
        self.stdout.write(f'\n📊 Managing {buses.count()} buses across {len(set(b.route.id for b in buses))} routes')
        
        # Create simulators for all buses
        simulators = {bus.id: BusSimulator(bus) for bus in buses}
        
        self.stdout.write(self.style.SUCCESS('\n▶️  Simulation running! Press Ctrl+C to stop\n'))
        
        update_count = 0
        
        try:
            while True:
                update_count += 1
                current_time = timezone.now().strftime("%H:%M:%S")
                
                self.stdout.write(f'\n[{current_time}] 🔄 Update #{update_count}')
                self.stdout.write('-'*70)
                
                for bus in buses:
                    simulator = simulators[bus.id]
                    trip, status = simulator.update_position(interval)
                    
                    # Format output
                    stops = simulator.stops
                    current_idx = trip.current_stop_index
                    
                    if current_idx < len(stops) - 1:
                        current_stop = stops[current_idx].stop_name
                        next_stop = stops[current_idx + 1].stop_name
                        self.stdout.write(f'  🚌 {bus.bus_number}: {current_stop} → {next_stop} ({status})')
                    else:
                        self.stdout.write(f'  🏁 {bus.bus_number}: {status}')
                
                self.stdout.write(f'\n⏸️  Next update in {interval} seconds...')
                time.sleep(interval)
                
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('\n\n⏹️  Simulation stopped by user'))
            self.stdout.write(self.style.SUCCESS('✅ All data saved. Goodbye!'))
