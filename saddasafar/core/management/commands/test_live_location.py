"""
Test script to get live coordinates and update demo bus route
with nearby walking-distance locations
"""
from django.core.management.base import BaseCommand
from core.models import Bus, Route, RouteStop
import requests
import json


class Command(BaseCommand):
    help = 'Get live location and create nearby walking route for demo bus'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('\n=== Live Location Test ===\n'))
        
        # Use Baba Farid College of Engineering Punjab coordinates
        # Searched on Google Maps: Baba Farid College of Engineering, Bathinda, Punjab
        college_lat = 30.210833
        college_lng = 74.945556
        
        self.stdout.write(self.style.SUCCESS(f'\n🎓 Baba Farid College of Engineering, Punjab'))
        self.stdout.write(f'   Latitude: {college_lat}')
        self.stdout.write(f'   Longitude: {college_lng}')
        self.stdout.write(f'   Location: Bathinda, Punjab, India')
        self.stdout.write(f'   Google Maps: https://www.google.com/maps?q={college_lat},{college_lng}')
        
        # Generate nearby walking-distance points (within 100-300 meters for campus)
        self.stdout.write(self.style.SUCCESS(f'\n📍 Generating campus walking route...'))
        nearby_points = self.generate_nearby_points(college_lat, college_lng)
        
        # Update demo bus route
        self.update_demo_route(college_lat, college_lng, nearby_points)

    def get_live_location(self):
        """Get live location using IP geolocation services"""
        self.stdout.write('🌐 Fetching location from IP geolocation services...\n')
        
        services = [
            {
                'name': 'ipapi.co',
                'url': 'https://ipapi.co/json/',
                'lat_key': 'latitude',
                'lng_key': 'longitude'
            },
            {
                'name': 'ip-api.com',
                'url': 'http://ip-api.com/json/',
                'lat_key': 'lat',
                'lng_key': 'lon'
            },
            {
                'name': 'geolocation-db.com',
                'url': 'https://geolocation-db.com/json/',
                'lat_key': 'latitude',
                'lng_key': 'longitude'
            }
        ]
        
        for service in services:
            try:
                self.stdout.write(f'   Trying {service["name"]}...')
                response = requests.get(service['url'], timeout=10)
                data = response.json()
                
                lat = data.get(service['lat_key'])
                lng = data.get(service['lng_key'])
                
                if lat and lng:
                    city = data.get('city', data.get('regionName', 'Unknown'))
                    region = data.get('region', data.get('state', ''))
                    country = data.get('country_name', data.get('country', ''))
                    
                    self.stdout.write(self.style.SUCCESS(f'   ✓ Success from {service["name"]}'))
                    self.stdout.write(f'     Location: {city}, {region}, {country}')
                    
                    return {
                        'latitude': float(lat),
                        'longitude': float(lng),
                        'city': city,
                        'region': region,
                        'country': country,
                        'accuracy': '~5km (IP-based)'
                    }
            except Exception as e:
                self.stdout.write(f'   ✗ Failed: {str(e)}')
                continue
        
        return None

    def generate_nearby_points(self, center_lat, center_lng):
        """Generate points within walking distance (100-250m) around center for college campus"""
        import random
        
        # Conversion: 1 degree ≈ 111km
        # For small distances: 0.001 degrees ≈ 111 meters
        
        points = []
        
        # Generate 6 points in a circular pattern around the center
        # Each point 80-250 meters away (typical college campus buildings)
        angles = [0, 60, 120, 180, 240, 300]  # degrees
        
        for i, angle_deg in enumerate(angles):
            import math
            angle_rad = math.radians(angle_deg)
            
            # Random distance between 80-250 meters (campus building distances)
            distance_meters = random.uniform(80, 250)
            distance_degrees = distance_meters / 111000.0
            
            # Calculate offset
            dlat = distance_degrees * math.cos(angle_rad)
            dlng = distance_degrees * math.sin(angle_rad) / math.cos(math.radians(center_lat))
            
            point = {
                'lat': center_lat + dlat,
                'lng': center_lng + dlng,
                'distance': f'{int(distance_meters)}m'
            }
            points.append(point)
            
            self.stdout.write(f'   Point {i+1}: ({point["lat"]:.6f}, {point["lng"]:.6f}) - {point["distance"]} away')
        
        return points

    def update_demo_route(self, start_lat, start_lng, nearby_points):
        """Update demo bus route with actual nearby locations"""
        try:
            # Get demo bus
            demo_bus = Bus.objects.get(is_demo=True)
            route = demo_bus.route
            
            self.stdout.write(self.style.SUCCESS(f'\n🚌 Updating Demo Bus Route: {route.name}'))
            
            # Clear old GPS logs to remove old path
            from core.models import GPSLog
            deleted_count = GPSLog.objects.filter(bus=demo_bus).delete()[0]
            self.stdout.write(f'   Cleared {deleted_count} old GPS logs')
            
            # Delete old stops
            RouteStop.objects.filter(route=route).delete()
            
            # Create new stops based on nearby points
            stop_names = [
                'Main Gate',
                'Administrative Block',
                'Engineering Department',
                'Central Library', 
                'Sports Complex',
                'Student Cafeteria',
                'Hostel Area',
                'Back to Main Gate'
            ]
            
            # Starting point
            RouteStop.objects.create(
                route=route,
                stop_name=stop_names[0],
                latitude=start_lat,
                longitude=start_lng,
                stop_order=1,
                is_major_stop=True,
                scheduled_arrival_time='09:00',
                scheduled_departure_time='09:00'
            )
            
            # Nearby points
            for i, point in enumerate(nearby_points):
                RouteStop.objects.create(
                    route=route,
                    stop_name=stop_names[i + 1],
                    latitude=point['lat'],
                    longitude=point['lng'],
                    stop_order=i + 2,
                    is_major_stop=i % 2 == 0,
                    scheduled_arrival_time=f'09:{5*(i+1):02d}',
                    scheduled_departure_time=f'09:{5*(i+1)+1:02d}'
                )
            
            # Return to start
            RouteStop.objects.create(
                route=route,
                stop_name=stop_names[-1],
                latitude=start_lat,
                longitude=start_lng,
                stop_order=len(nearby_points) + 2,
                is_major_stop=True,
                scheduled_arrival_time='09:35',
                scheduled_departure_time='09:35'
            )
            
            # Update bus starting position
            from core.models import GPSLog
            from django.utils import timezone
            
            GPSLog.objects.create(
                bus=demo_bus,
                latitude=start_lat,
                longitude=start_lng,
                speed_kmh=0,
                accuracy_meters=0,
                timestamp=timezone.now()
            )
            
            self.stdout.write(self.style.SUCCESS(f'\n✅ Demo route updated successfully!'))
            self.stdout.write(f'   Total stops: {len(nearby_points) + 2}')
            self.stdout.write(f'   Walking route around your location')
            self.stdout.write(f'\n🌐 Open tracking page: http://127.0.0.1:8000/track/{demo_bus.id}/')
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'\n❌ Error updating route: {str(e)}'))
            import traceback
            self.stdout.write(traceback.format_exc())

    def try_alternative_location(self):
        """Try alternative location method or use default"""
        self.stdout.write('\nAlternative: Using Baba Farid College as reference')
        self.stdout.write('Latitude: 30.2085')
        self.stdout.write('Longitude: 74.9464')
        self.stdout.write('\nRun the command again or check your internet connection')
