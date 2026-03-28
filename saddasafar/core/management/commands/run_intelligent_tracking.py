"""
Google Maps-Style Real-Time Bus Tracking Simulation
- Individual bus schedules (not synchronized)
- Realistic GPS tracking with route adherence
- Traffic-aware speed adjustments
- Stop-based timing system
- Real-time position interpolation
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from decimal import Decimal
import math
import random
import time
from datetime import datetime, timedelta
from core.models import Bus, Route, RouteStop, GPSLog, SimulatedBusTrip


class RouteOptimizer:
    """Google Maps-style routing and navigation"""
    
    def __init__(self):
        self.EARTH_RADIUS_KM = 6371
    
    def haversine_distance(self, lat1, lon1, lat2, lon2):
        """Calculate great-circle distance"""
        lat1, lon1, lat2, lon2 = map(float, [lat1, lon1, lat2, lon2])
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = (math.sin(dlat/2)**2 + 
             math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return self.EARTH_RADIUS_KM * c
    
    def calculate_bearing(self, lat1, lon1, lat2, lon2):
        """Calculate compass bearing between two points"""
        lat1, lon1, lat2, lon2 = map(float, [lat1, lon1, lat2, lon2])
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        dlon = math.radians(lon2 - lon1)
        
        y = math.sin(dlon) * math.cos(lat2_rad)
        x = (math.cos(lat1_rad) * math.sin(lat2_rad) - 
             math.sin(lat1_rad) * math.cos(lat2_rad) * math.cos(dlon))
        
        bearing = math.degrees(math.atan2(y, x))
        return (bearing + 360) % 360
    
    def interpolate_position(self, lat1, lon1, lat2, lon2, fraction):
        """Linear interpolation between two GPS coordinates"""
        lat1, lon1, lat2, lon2 = map(float, [lat1, lon1, lat2, lon2])
        
        new_lat = lat1 + (lat2 - lat1) * fraction
        new_lon = lon1 + (lon2 - lon1) * fraction
        
        return new_lat, new_lon
    
    def get_traffic_factor(self, current_time):
        """Simulate traffic conditions based on time of day"""
        hour = current_time.hour
        
        # Peak hours: 8-10 AM and 5-7 PM
        if (8 <= hour <= 10) or (17 <= hour <= 19):
            return random.uniform(0.6, 0.8)  # 20-40% slower
        # Late night: 11 PM - 5 AM
        elif hour >= 23 or hour <= 5:
            return random.uniform(1.1, 1.2)  # 10-20% faster
        # Normal hours
        else:
            return random.uniform(0.9, 1.05)  # Normal speed
    
    def calculate_eta(self, distance_km, base_speed_kmh, traffic_factor):
        """Calculate estimated time of arrival"""
        adjusted_speed = base_speed_kmh * traffic_factor
        hours = distance_km / adjusted_speed
        return hours * 60  # Return minutes


class BusNavigator:
    """Individual bus navigation and tracking"""
    
    def __init__(self, bus, optimizer):
        self.bus = bus
        self.route = bus.route
        self.optimizer = optimizer
        self.stops = list(bus.route.stops.all().order_by('stop_order'))
        
        # Unique schedule for this bus
        self.scheduled_start = self.get_bus_schedule()
    
    def get_bus_schedule(self):
        """Get unique schedule for this bus based on bus number"""
        # Extract bus index from registration number
        try:
            # Format: PB-XX-Y-XXXX, extract last 4 digits
            serial = int(self.bus.bus_number.split('-')[-1])
            
            # Create staggered schedule based on serial number
            # Spread buses throughout the day
            minutes_offset = (serial % 360)  # Max 6 hours spread
            
            base_time = timezone.now().replace(hour=6, minute=0, second=0, microsecond=0)
            scheduled_time = base_time + timedelta(minutes=minutes_offset)
            
            return scheduled_time
        except:
            return timezone.now()
    
    def should_start_trip(self):
        """Check if bus should start its trip based on schedule"""
        current_time = timezone.now()
        return current_time >= self.scheduled_start
    
    def initialize_trip(self):
        """Start a new trip"""
        trip, created = SimulatedBusTrip.objects.get_or_create(bus=self.bus)
        
        if not self.should_start_trip():
            return None, "Waiting for scheduled departure"
        
        if created or not trip.is_active or trip.current_stop_index >= len(self.stops):
            # Reset trip
            first_stop = self.stops[0]
            
            trip.current_latitude = first_stop.latitude
            trip.current_longitude = first_stop.longitude
            trip.current_stop_index = 0
            trip.current_speed_kmh = Decimal('0')
            trip.direction = Decimal('0')
            trip.is_active = True
            trip.at_stop = True
            trip.stop_arrival_time = timezone.now()
            trip.trip_started_at = timezone.now()
            trip.trip_completed_at = None
            trip.scheduled_departure = self.scheduled_start
            trip.save()
            
            return trip, "Trip initialized - waiting at first stop"
        
        return trip, "Trip in progress"
    
    def update_position(self, trip, interval_seconds=30):
        """Update bus position using route optimization"""
        # Check if waiting at stop
        if trip.at_stop:
            wait_duration = (timezone.now() - trip.stop_arrival_time).total_seconds()
            
            # Stop for 30 seconds at intermediate stops, 60 at major stops
            current_stop = self.stops[trip.current_stop_index]
            required_wait = 60 if current_stop.is_major_stop else 30
            
            if wait_duration < required_wait:
                return trip, f"At {current_stop.stop_name} (waiting {int(wait_duration)}s/{required_wait}s)"
            else:
                # Depart from stop
                trip.at_stop = False
                trip.save()
        
        # Get next stop
        if trip.current_stop_index >= len(self.stops) - 1:
            # Reached final destination
            trip.is_active = False
            trip.trip_completed_at = timezone.now()
            trip.save()
            return trip, f"✅ Trip completed at {self.stops[-1].stop_name}"
        
        next_stop = self.stops[trip.current_stop_index + 1]
        
        # Calculate distance to next stop
        distance_to_stop = self.optimizer.haversine_distance(
            trip.current_latitude, trip.current_longitude,
            next_stop.latitude, next_stop.longitude
        )
        
        # Get traffic-adjusted speed
        base_speed = float(self.route.average_speed_kmh) if self.route.average_speed_kmh else 40.0
        traffic_factor = self.optimizer.get_traffic_factor(timezone.now())
        current_speed = base_speed * traffic_factor
        
        # Apply speed variations near stops (slow down within 1 km)
        if distance_to_stop < 1.0:
            deceleration_factor = max(0.3, distance_to_stop)
            current_speed *= deceleration_factor
        
        # Random micro-variations (±10%)
        current_speed *= random.uniform(0.9, 1.1)
        
        # Calculate movement
        hours_elapsed = interval_seconds / 3600.0
        movement_distance = current_speed * hours_elapsed
        
        # Check if reached next stop
        if movement_distance >= distance_to_stop:
            # Arrived at stop
            trip.current_latitude = next_stop.latitude
            trip.current_longitude = next_stop.longitude
            trip.current_stop_index += 1
            trip.at_stop = True
            trip.stop_arrival_time = timezone.now()
            trip.current_speed_kmh = Decimal('0')
            
            # Check if final stop
            if trip.current_stop_index >= len(self.stops) - 1:
                trip.is_active = False
                trip.trip_completed_at = timezone.now()
            
            trip.save()
            
            # Log arrival
            GPSLog.objects.create(
                bus=self.bus,
                latitude=next_stop.latitude,
                longitude=next_stop.longitude,
                speed_kmh=Decimal('0'),
                timestamp=timezone.now()
            )
            
            return trip, f"📍 Arrived at {next_stop.stop_name}"
        else:
            # Move along route
            fraction = movement_distance / distance_to_stop
            new_lat, new_lon = self.optimizer.interpolate_position(
                float(trip.current_latitude),
                float(trip.current_longitude),
                float(next_stop.latitude),
                float(next_stop.longitude),
                fraction
            )
            
            # Calculate bearing
            bearing = self.optimizer.calculate_bearing(
                trip.current_latitude, trip.current_longitude,
                new_lat, new_lon
            )
            
            # Update trip
            trip.current_latitude = Decimal(str(new_lat))
            trip.current_longitude = Decimal(str(new_lon))
            trip.current_speed_kmh = Decimal(str(round(current_speed, 2)))
            trip.direction = Decimal(str(round(bearing, 2)))
            trip.save()
            
            # Update bus status
            self.bus.last_activity = timezone.now()
            self.bus.driver_active = True
            self.bus.save(update_fields=['last_activity', 'driver_active'])
            
            # Log position
            GPSLog.objects.create(
                bus=self.bus,
                latitude=Decimal(str(new_lat)),
                longitude=Decimal(str(new_lon)),
                speed_kmh=Decimal(str(round(current_speed, 2))),
                timestamp=timezone.now()
            )
            
            # Calculate progress
            total_stops = len(self.stops)
            progress = (trip.current_stop_index / (total_stops - 1)) * 100
            
            return trip, (f"{progress:.1f}% | {current_speed:.1f} km/h | "
                         f"{distance_to_stop:.1f} km to {next_stop.stop_name}")


class Command(BaseCommand):
    help = 'Run intelligent bus tracking simulation with individual schedules'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--interval',
            type=int,
            default=30,
            help='Update interval in seconds'
        )
    
    def handle(self, *args, **options):
        interval = options['interval']
        
        self.stdout.write('=' * 80)
        self.stdout.write(self.style.SUCCESS('🚌 Real-Time Bus Tracking System'))
        self.stdout.write('=' * 80)
        self.stdout.write(f'⏱️  Update Interval: {interval} seconds')
        self.stdout.write(f'🕐 Started at: {timezone.now().strftime("%H:%M:%S")}')
        self.stdout.write('=' * 80)
        
        # Initialize components
        optimizer = RouteOptimizer()
        buses = Bus.objects.filter(status='ACTIVE').select_related('route')
        
        if not buses.exists():
            self.stdout.write(self.style.ERROR('❌ No active buses found!'))
            self.stdout.write('Run: python manage.py create_punjab_network')
            return
        
        self.stdout.write(f'\n📊 Tracking {buses.count()} buses across Punjab\n')
        self.stdout.write('▶️  System running! Press Ctrl+C to stop\n')
        
        # Create navigators for each bus
        navigators = {bus.id: BusNavigator(bus, optimizer) for bus in buses}
        
        update_count = 0
        
        try:
            while True:
                update_count += 1
                current_time = timezone.now().strftime("%H:%M:%S")
                
                self.stdout.write(f'\n[{current_time}] 🔄 Update #{update_count}')
                self.stdout.write('-' * 80)
                
                active_count = 0
                waiting_count = 0
                completed_count = 0
                
                for bus in buses:
                    navigator = navigators[bus.id]
                    
                    # Initialize or get trip
                    trip = SimulatedBusTrip.objects.filter(bus=bus).first()
                    
                    if not trip or not trip.is_active:
                        trip, status = navigator.initialize_trip()
                        
                        if trip is None:
                            waiting_count += 1
                            # Show only first 5 waiting buses to avoid clutter
                            if waiting_count <= 5:
                                self.stdout.write(f"  ⏳ {bus.bus_number}: {status}")
                            continue
                        
                        if "waiting at first stop" in status:
                            active_count += 1
                            self.stdout.write(f"  🆕 {bus.bus_number}: {status}")
                            continue
                    
                    # Update position
                    trip, status = navigator.update_position(trip, interval)
                    
                    if "completed" in status.lower():
                        completed_count += 1
                        self.stdout.write(f"  {status} ({bus.bus_number})")
                    else:
                        active_count += 1
                        
                        # Get current and next stop names
                        current_stop_idx = trip.current_stop_index
                        stops = list(bus.route.stops.all().order_by('stop_order'))
                        
                        if current_stop_idx < len(stops):
                            current_stop = stops[current_stop_idx].stop_name
                            if current_stop_idx + 1 < len(stops):
                                next_stop = stops[current_stop_idx + 1].stop_name
                                self.stdout.write(
                                    f"  🚌 {bus.bus_number}: {current_stop} → {next_stop} ({status})"
                                )
                            else:
                                self.stdout.write(f"  🚌 {bus.bus_number}: {status}")
                
                # Summary
                if waiting_count > 5:
                    self.stdout.write(f"  ⏳ ... and {waiting_count - 5} more buses waiting for departure")
                
                self.stdout.write(f'\n  📊 Active: {active_count} | Waiting: {waiting_count} | Completed: {completed_count}')
                self.stdout.write(f'⏸️  Next update in {interval} seconds...')
                
                time.sleep(interval)
                
        except KeyboardInterrupt:
            self.stdout.write('\n\n⏹️  Simulation stopped by user')
            self.stdout.write('✅ All data saved. Goodbye!')
