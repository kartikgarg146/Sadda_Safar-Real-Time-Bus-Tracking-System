from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.db.models import Q
from datetime import datetime, timedelta
import json
from decimal import Decimal

from .models import Bus, Route, RouteStop, GPSLog, BusSchedule
from . import sms_service
from . import routing_engine


def home(request):
    """
    New home page - Journey Planner
    Allows users to search for routes from point A to point B
    """
    # Get all stops for autocomplete
    all_stops = RouteStop.objects.all()
    
    stops_data = []
    for stop in all_stops:
        stops_data.append({
            'id': stop.id,
            'name': stop.stop_name,
            'lat': float(stop.latitude),
            'lng': float(stop.longitude),
            'address': getattr(stop, 'address', '')
        })
    
    # Get demo buses for live tracking
    demo_buses = Bus.objects.filter(is_demo=True).select_related('route')[:5]
    
    context = {
        'page_title': 'Journey Planner - SaddaSafar',
        'all_stops_json': json.dumps(stops_data),
        'demo_buses': demo_buses,
    }
    return render(request, 'core/journey_planner.html', context)


def driver_track_bus(request, bus_id):
    """
    Driver-only view with GPS tracking controls  
    Updates location every 30 seconds, no route stops needed
    """
    bus = get_object_or_404(Bus.objects.select_related('route'), id=bus_id)
    
    # No route stops for simple tracking
    stops_data = []
    
    # Current location
    current_location = bus.get_current_location()
    current_loc_data = None
    if current_location:
        current_loc_data = {
            'latitude': float(current_location.latitude),
            'longitude': float(current_location.longitude),
            'speed_kmh': float(current_location.speed_kmh) if current_location.speed_kmh else 0,
            'timestamp': current_location.timestamp.isoformat()
        }
    
    context = {
        'bus': bus,
        'route': bus.route,
        'route_stops': json.dumps(stops_data),
        'gps_path': json.dumps([]),
        'current_location': json.dumps(current_loc_data),
    }
    return render(request, 'core/driver_track_simple.html', context)


def track_bus(request, bus_id):
    """
    Passenger view - Shows live bus location from server only
    No GPS tracking, auto-refreshes every 10 seconds, no route stops
    """
    bus = get_object_or_404(Bus.objects.select_related('route'), id=bus_id)
    
    # No route stops for simple tracking
    stops_data = []
    
    # Current location only (no GPS path for passengers)
    current_location = bus.get_current_location()
    current_loc_data = None
    if current_location:
        current_loc_data = {
            'latitude': float(current_location.latitude),
            'longitude': float(current_location.longitude),
            'speed_kmh': float(current_location.speed_kmh) if current_location.speed_kmh else 0,
            'timestamp': current_location.timestamp.isoformat()
        }
    
    context = {
        'bus': bus,
        'route': bus.route,
        'route_stops': json.dumps(stops_data),
        'current_location': json.dumps(current_loc_data),
    }
    return render(request, 'core/passenger_track_simple.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def update_gps_location(request):
    """
    API endpoint for drivers to update GPS coordinates
    Accepts JSON data with bus_number, latitude, longitude, timestamp
    """
    try:
        data = json.loads(request.body)
        
        print(f"📍 Received location update: {data}")  # Debug logging
        
        bus_number = data.get('bus_number')
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        
        # Handle both 'speed' and 'speed_kmh' for backward compatibility
        speed = data.get('speed') or data.get('speed_kmh', 0)
        
        # Handle both 'accuracy' and 'accuracy_meters' for backward compatibility  
        accuracy = data.get('accuracy') or data.get('accuracy_meters', 0)
        
        # Validate required fields
        if not all([bus_number, latitude, longitude]):
            return JsonResponse({
                'success': False,
                'error': 'Missing required fields: bus_number, latitude, longitude'
            }, status=400)
        
        # Get the bus
        try:
            bus = Bus.objects.get(bus_number=bus_number)
        except Bus.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': f'Bus {bus_number} not found'
            }, status=404)
        
        # Create GPS log
        gps_log = GPSLog.objects.create(
            bus=bus,
            latitude=Decimal(str(latitude)),
            longitude=Decimal(str(longitude)),
            speed_kmh=Decimal(str(speed)) if speed else None,
            accuracy_meters=Decimal(str(accuracy)) if accuracy else None,
            timestamp=timezone.now()
        )
        
        # Update driver activity status
        bus.driver_active = True
        bus.last_activity = timezone.now()
        
        # Stop SMS tracking when driver comes back online
        if sms_service.is_sms_tracking_active(bus.id):
            sms_service.stop_sms_tracking(bus.id)
            print(f"🟢 Driver {bus.bus_number} back ONLINE - SMS tracking stopped")
        
        # Calculate delay only if bus has a route
        delay_minutes = 0
        if bus.route:
            delay_minutes = bus.get_delay_minutes()
            
            # Update bus status based on delay
            if delay_minutes > 15:
                bus.status = 'DELAYED'
            elif bus.status == 'DELAYED' and delay_minutes <= 5:
                bus.status = 'ACTIVE'
        
        bus.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Location updated successfully',
            'data': {
                'bus_number': bus.bus_number,
                'latitude': float(gps_log.latitude),
                'longitude': float(gps_log.longitude),
                'timestamp': gps_log.timestamp.isoformat(),
                'delay_minutes': delay_minutes,
                'status': bus.status,
                'driver_online': bus.is_driver_online()
            }
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        print(f"❌ Error in update_gps_location: {str(e)}")  # Debug logging
        import traceback
        traceback.print_exc()  # Print full traceback
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@require_http_methods(["GET"])
def get_bus_location(request, bus_id):
    """
    API endpoint to get current location of a specific bus
    """
    try:
        bus = Bus.objects.select_related('route').get(id=bus_id)
        current_location = bus.get_current_location()
        
        if not current_location:
            return JsonResponse({
                'success': False,
                'error': 'No GPS data available for this bus'
            }, status=404)
        
        # Calculate route progress
        progress = 0
        current_stop_index = 0
        next_stop = None
        distance_covered = 0
        distance_remaining = 0
        direction = 0
        
        if bus.route:
            route_stops = list(bus.route.stops.all().order_by('stop_order'))
            
            if route_stops:
                # Find nearest stop to current location
                min_distance = float('inf')
                for idx, stop in enumerate(route_stops):
                    import math
                    lat1, lon1 = float(current_location.latitude), float(current_location.longitude)
                    lat2, lon2 = float(stop.latitude), float(stop.longitude)
                    
                    # Simple distance calculation
                    dist = math.sqrt((lat2 - lat1)**2 + (lon2 - lon1)**2) * 111  # Rough km
                    if dist < min_distance:
                        min_distance = dist
                        current_stop_index = idx
                
                # Calculate progress percentage
                total_stops = len(route_stops) - 1
                if total_stops > 0:
                    progress = (current_stop_index / total_stops) * 100
                
                # Get next stop
                if current_stop_index < len(route_stops) - 1:
                    next_stop_obj = route_stops[current_stop_index + 1]
                    next_stop = {
                        'name': next_stop_obj.stop_name,
                        'latitude': float(next_stop_obj.latitude),
                        'longitude': float(next_stop_obj.longitude),
                        'scheduled_arrival': next_stop_obj.scheduled_arrival_time.strftime('%H:%M')
                    }
                
                # Calculate distance covered and remaining
                distance_covered = (current_stop_index / total_stops) * float(bus.route.distance_km) if total_stops > 0 else 0
                distance_remaining = float(bus.route.distance_km) - distance_covered
                
                # Calculate direction to next stop
                if next_stop:
                    import math
                    lat1 = math.radians(float(current_location.latitude))
                    lon1 = math.radians(float(current_location.longitude))
                    lat2 = math.radians(next_stop['latitude'])
                    lon2 = math.radians(next_stop['longitude'])
                    
                    dlon = lon2 - lon1
                    x = math.sin(dlon) * math.cos(lat2)
                    y = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
                    direction = (math.degrees(math.atan2(x, y)) + 360) % 360
        
        return JsonResponse({
            'success': True,
            'data': {
                'bus_number': bus.bus_number,
                'bus_type': bus.bus_type,
                'route': bus.route.name if bus.route else 'No Route',
                'current_location': {
                    'latitude': float(current_location.latitude),
                    'longitude': float(current_location.longitude),
                    'timestamp': current_location.timestamp.isoformat(),
                    'speed_kmh': float(current_location.speed_kmh) if current_location.speed_kmh else 0
                },
                'progress': round(progress, 2),
                'current_stop': current_stop_index,
                'direction': round(direction, 2),
                'distance_covered': round(distance_covered, 2),
                'distance_remaining': round(distance_remaining, 2),
                'delay_minutes': bus.get_delay_minutes() if bus.route else 0,
                'status': bus.status,
                'driver_online': bus.is_driver_online(),
                'last_activity': bus.last_activity.isoformat() if bus.last_activity else None,
                'next_stop': next_stop,
                'is_demo': bus.is_demo
            }
        })
        
    except Bus.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Bus not found'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@require_http_methods(["GET"])
def get_all_buses_locations(request):
    """
    API endpoint to get current locations of all active buses
    """
    try:
        buses = Bus.objects.filter(status='ACTIVE').select_related('route')
        
        buses_data = []
        for bus in buses:
            current_location = bus.get_current_location()
            if current_location:
                buses_data.append({
                    'id': bus.id,
                    'bus_number': bus.bus_number,
                    'bus_type': bus.bus_type,
                    'route': bus.route.name,
                    'latitude': float(current_location.latitude),
                    'longitude': float(current_location.longitude),
                    'timestamp': current_location.timestamp.isoformat(),
                    'delay_minutes': bus.get_delay_minutes(),
                    'status': bus.status,
                    'is_demo': bus.is_demo
                })
        
        return JsonResponse({
            'success': True,
            'count': len(buses_data),
            'data': buses_data
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def driver_start_tracking(request, bus_id):
    """
    API endpoint for driver to start tracking
    When driver comes online, stop SMS tracking
    """
    try:
        bus = Bus.objects.get(id=bus_id)
        bus.driver_active = True
        bus.last_activity = timezone.now()
        bus.save()
        
        # Stop SMS tracking when driver comes back online
        if sms_service.is_sms_tracking_active(bus_id):
            sms_service.stop_sms_tracking(bus_id)
            print(f"✅ Stopped SMS tracking for bus {bus.bus_number} - driver is back online")
        
        return JsonResponse({
            'success': True,
            'message': 'Tracking started',
            'driver_online': True
        })
    except Bus.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Bus not found'
        }, status=404)


@csrf_exempt
@require_http_methods(["POST"])
def driver_stop_tracking(request, bus_id):
    """
    API endpoint for driver to stop tracking
    When driver goes offline, start SMS tracking to subscriber
    """
    try:
        bus = Bus.objects.get(id=bus_id)
        bus.driver_active = False
        bus.save()
        
        # Start SMS tracking when driver goes offline
        if bus.subscriber_phone:
            sms_service.start_sms_tracking(bus_id)
            print(f"📱 Started SMS tracking for bus {bus.bus_number} to {bus.subscriber_phone}")
        else:
            print(f"⚠️ No subscriber phone set for bus {bus.bus_number} - SMS tracking not started")
        
        return JsonResponse({
            'success': True,
            'message': 'Tracking stopped',
            'driver_online': False,
            'sms_tracking': bus.subscriber_phone is not None
        })
    except Bus.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Bus not found'
        }, status=404)


def route_search(request):
    """
    Route search page - user enters from/to cities
    """
    # Get unique cities from routes
    cities = Route.objects.filter(is_active=True).values_list('start_city', 'end_city')
    city_set = set()
    for start, end in cities:
        if start:
            city_set.add(start)
        if end:
            city_set.add(end)
    
    context = {
        'cities': sorted(city_set)
    }
    return render(request, 'core/route_search.html', context)


def search_results(request):
    """
    Display buses available for selected route
    """
    from_city = request.GET.get('from_city', '')
    to_city = request.GET.get('to_city', '')
    travel_date_str = request.GET.get('travel_date', '')
    
    try:
        travel_date = datetime.strptime(travel_date_str, '%Y-%m-%d').date()
    except:
        travel_date = timezone.now().date()
    
    # Find routes matching the cities
    routes = Route.objects.filter(
        start_city=from_city,
        end_city=to_city,
        is_active=True
    )
    
    buses_data = []
    for route in routes:
        # Get buses on this route
        buses = Bus.objects.filter(route=route, status='ACTIVE')
        
        for bus in buses:
            # Get first and last stops for timing
            first_stop = route.stops.filter(stop_order=0).first()
            last_stop = route.stops.order_by('-stop_order').first()
            
            if first_stop and last_stop:
                # Calculate estimated fare (₹2 per km)
                fare = float(route.distance_km) * 2
                
                buses_data.append({
                    'id': bus.id,
                    'bus_number': bus.bus_number,
                    'bus_type': bus.bus_type,
                    'driver_name': bus.driver_name,
                    'capacity': bus.capacity,
                    'departure_time': first_stop.scheduled_departure_time,
                    'arrival_time': last_stop.scheduled_arrival_time,
                    'duration': route.estimated_duration_minutes,
                    'distance': float(route.distance_km),
                    'average_speed': float(route.average_speed_kmh),
                    'estimated_fare': int(fare)
                })
    
    context = {
        'from_city': from_city,
        'to_city': to_city,
        'travel_date': travel_date,
        'buses': buses_data
    }
    return render(request, 'core/search_results.html', context)


def live_track(request, bus_id):
    """
    Live tracking page - passenger view
    """
    bus = get_object_or_404(Bus, id=bus_id)
    route = bus.route
    
    if not route:
        return render(request, 'core/error.html', {
            'message': 'This bus does not have a route assigned.'
        })
    
    context = {
        'bus': bus,
        'route': route,
    }
    return render(request, 'core/live_track.html', context)


@require_http_methods(["GET"])
def get_route_stops(request, route_id):
    """
    API endpoint to get all stops for a route
    """
    try:
        route = Route.objects.get(id=route_id)
        stops = route.stops.all().order_by('stop_order')
        
        stops_data = [{
            'id': stop.id,
            'name': stop.stop_name,
            'latitude': float(stop.latitude),
            'longitude': float(stop.longitude),
            'scheduled_arrival': stop.scheduled_arrival_time.strftime('%H:%M') if stop.scheduled_arrival_time else None,
            'order': stop.stop_order
        } for stop in stops]
        
        return JsonResponse({
            'success': True,
            'route': {
                'id': route.id,
                'name': route.name,
                'start_city': route.start_city,
                'end_city': route.end_city,
                'distance_km': float(route.distance_km) if route.distance_km else 0,
            },
            'stops': stops_data,
            'total_stops': len(stops_data)
        })
    except Route.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Route not found'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def crowd_location_update(request):
    """
    API endpoint for crowd-sourced location updates from passengers
    """
    from .models import CrowdSourcedLocation
    import math
    
    try:
        data = json.loads(request.body)
        bus_id = data.get('bus_id')
        lat = Decimal(str(data.get('latitude')))
        lng = Decimal(str(data.get('longitude')))
        speed = Decimal(str(data.get('speed_kmh', 0)))
        direction = Decimal(str(data.get('direction', 0)))
        accuracy = Decimal(str(data.get('accuracy_meters', 0)))
        device_id = data.get('device_id', '')
        
        # Detect if user is inside moving bus
        is_inside_bus = False
        confidence = 0.5
        
        # Algorithm: Check if speed > 15 km/h and near route
        if speed > 15:
            is_inside_bus = True
            confidence = 0.7
            
            # Check if near any other passengers (clustering)
            recent_crowd = CrowdSourcedLocation.objects.filter(
                bus_id=bus_id,
                timestamp__gte=timezone.now() - timedelta(seconds=60),
                is_inside_bus=True
            ).exclude(device_id=device_id)
            
            # If multiple people reporting from same area, increase confidence
            for crowd_loc in recent_crowd:
                distance = math.sqrt(
                    (float(lat) - float(crowd_loc.latitude))**2 + 
                    (float(lng) - float(crowd_loc.longitude))**2
                ) * 111000  # Convert to meters
                
                if distance < 50:  # Within 50 meters
                    confidence = min(0.95, confidence + 0.1)
        
        # Save crowd-sourced location
        crowd_loc = CrowdSourcedLocation.objects.create(
            bus_id=bus_id,
            latitude=lat,
            longitude=lng,
            speed_kmh=speed,
            direction=direction,
            accuracy_meters=accuracy,
            device_id=device_id,
            is_inside_bus=is_inside_bus,
            confidence_score=Decimal(str(confidence))
        )
        
        # If high confidence crowd data, use it to update bus location
        if confidence > 0.7:
            # Calculate average location from all high-confidence crowd data
            high_conf_crowd = CrowdSourcedLocation.objects.filter(
                bus_id=bus_id,
                timestamp__gte=timezone.now() - timedelta(seconds=30),
                is_inside_bus=True,
                confidence_score__gte=0.7
            )
            
            if high_conf_crowd.count() >= 2:  # At least 2 people
                avg_lat = sum(float(c.latitude) for c in high_conf_crowd) / high_conf_crowd.count()
                avg_lng = sum(float(c.longitude) for c in high_conf_crowd) / high_conf_crowd.count()
                avg_speed = sum(float(c.speed_kmh or 0) for c in high_conf_crowd) / high_conf_crowd.count()
                
                # Create GPS log from crowd data
                GPSLog.objects.create(
                    bus_id=bus_id,
                    latitude=Decimal(str(avg_lat)),
                    longitude=Decimal(str(avg_lng)),
                    speed_kmh=Decimal(str(avg_speed))
                )
        
        return JsonResponse({
            'success': True,
            'is_inside_bus': is_inside_bus,
            'confidence': float(confidence),
            'crowd_count': recent_crowd.count() if is_inside_bus else 0
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


def crowd_track_page(request, bus_id=None):
    """
    Crowd tracking contributor page - person carries phone and contributes location
    """
    # Get all active buses for selection
    buses = Bus.objects.filter(status='ACTIVE').select_related('route').order_by('bus_number')
    
    # If bus_id provided, get that specific bus
    selected_bus = None
    if bus_id:
        selected_bus = get_object_or_404(Bus, id=bus_id)
    
    return render(request, 'core/crowd_contribute.html', {
        'page_title': 'Contribute Bus Location - SaddaSafar',
        'buses': buses,
        'selected_bus': selected_bus
    })


def crowd_view_page(request, bus_id):
    """
    View crowd-sourced bus tracking for passengers
    Shows live location from contributors
    """
    bus = get_object_or_404(Bus, id=bus_id)
    return render(request, 'core/crowd_view.html', {
        'bus': bus,
        'page_title': f'Live Tracking - {bus.bus_number}'
    })


@csrf_exempt
@require_http_methods(["GET"])
def get_crowd_location(request, bus_id):
    """
    Get latest crowd-sourced location for a bus
    Returns most recent location from crowd contributors
    """
    try:
        bus = get_object_or_404(Bus, id=bus_id)
        
        # Get most recent crowd-sourced GPS log (within last 10 minutes)
        ten_minutes_ago = timezone.now() - timedelta(minutes=10)
        recent_logs = GPSLog.objects.filter(
            bus=bus,
            source='crowd',
            timestamp__gte=ten_minutes_ago
        ).order_by('-timestamp')
        
        if recent_logs.exists():
            latest = recent_logs.first()
            
            # Count active contributors (unique crowd logs in last 5 minutes)
            five_minutes_ago = timezone.now() - timedelta(minutes=5)
            contributor_count = GPSLog.objects.filter(
                bus=bus,
                source='crowd',
                timestamp__gte=five_minutes_ago
            ).values('latitude', 'longitude').distinct().count()
            
            return JsonResponse({
                'success': True,
                'location': {
                    'latitude': float(latest.latitude),
                    'longitude': float(latest.longitude),
                    'speed': float(latest.speed) if latest.speed else 0,
                    'heading': float(latest.heading) if latest.heading else None,
                    'accuracy': float(latest.accuracy) if latest.accuracy else None,
                    'timestamp': latest.timestamp.isoformat(),
                    'source': 'crowd'
                },
                'contributor_count': contributor_count,
                'age_minutes': (timezone.now() - latest.timestamp).total_seconds() / 60
            })
        else:
            return JsonResponse({
                'success': False,
                'message': 'No recent crowd data available',
                'contributor_count': 0
            })
            
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def crowd_location_api(request):
    """
    API endpoint for receiving crowd-sourced location data
    """
    try:
        data = json.loads(request.body)
        
        latitude = Decimal(str(data.get('latitude')))
        longitude = Decimal(str(data.get('longitude')))
        speed = Decimal(str(data.get('speed', 0)))
        heading = Decimal(str(data.get('heading', 0)))
        accuracy = Decimal(str(data.get('accuracy', 0)))
        detected_in_bus = data.get('detected_in_bus', False)
        bus_id = data.get('bus_id')  # Direct bus_id instead of route matching
        
        # Get bus directly
        if bus_id:
            try:
                bus = Bus.objects.get(id=bus_id)
                
                # Log crowd data - save even if not detected in bus for debugging
                GPSLog.objects.create(
                    bus=bus,
                    latitude=latitude,
                    longitude=longitude,
                    speed=speed,
                    heading=heading,
                    accuracy=accuracy,
                    source='crowd'
                )
                
                return JsonResponse({
                    'success': True,
                    'message': 'Location logged',
                    'bus_id': bus.id,
                    'detected_in_bus': detected_in_bus
                })
            except Bus.DoesNotExist:
                return JsonResponse({
                    'success': False,
                    'error': f'Bus {bus_id} not found'
                })
        
        return JsonResponse({
            'success': False,
            'error': 'bus_id required'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def crowd_location_bulk_api(request):
    """
    Bulk upload for offline-queued crowd location data
    """
    try:
        data = json.loads(request.body)
        locations = data.get('locations', [])
        bus_id = data.get('bus_id')  # Get bus_id from request
        
        logged_count = 0
        for loc in locations:
            try:
                latitude = Decimal(str(loc.get('latitude')))
                longitude = Decimal(str(loc.get('longitude')))
                speed = Decimal(str(loc.get('speed', 0)))
                heading = Decimal(str(loc.get('heading', 0)))
                accuracy = Decimal(str(loc.get('accuracy', 0)))
                
                if bus_id:
                    bus = Bus.objects.get(id=bus_id)
                    GPSLog.objects.create(
                        bus=bus,
                        latitude=latitude,
                        longitude=longitude,
                        speed=speed,
                        heading=heading,
                        accuracy=accuracy,
                        source='crowd'
                    )
                    logged_count += 1
            except Exception as e:
                print(f"Error processing location: {e}")
                continue
        
        return JsonResponse({
            'success': True,
            'logged_count': logged_count,
            'total_received': len(locations)
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def match_route_api(request):
    """
    Match GPS coordinates to nearest bus route
    """
    try:
        data = json.loads(request.body)
        latitude = float(data.get('latitude'))
        longitude = float(data.get('longitude'))
        tolerance = float(data.get('tolerance', 50)) / 1000  # Convert meters to km
        
        # Get all active routes
        routes = Route.objects.filter(status='ACTIVE')
        
        matched_route = None
        min_distance = float('inf')
        matched_bus = None
        
        for route in routes:
            # Get route stops
            stops = RouteStop.objects.filter(route=route).order_by('stop_sequence')
            
            # Check distance to route path (simplified - check stops)
            for stop in stops:
                dist = haversine_distance(
                    latitude, longitude,
                    float(stop.latitude), float(stop.longitude)
                )
                
                if dist < tolerance and dist < min_distance:
                    min_distance = dist
                    matched_route = route
                    
                    # Find nearest bus on this route
                    buses = Bus.objects.filter(route=route, status='ACTIVE')
                    if buses.exists():
                        matched_bus = buses.first()
        
        if matched_route:
            return JsonResponse({
                'matched': True,
                'route_id': matched_route.id,
                'route_name': matched_route.name,
                'bus_id': matched_bus.id if matched_bus else None,
                'distance': round(min_distance * 1000, 2)  # meters
            })
        else:
            return JsonResponse({
                'matched': False,
                'message': 'No route within tolerance'
            })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate distance between two GPS points (in km)
    """
    from math import radians, sin, cos, sqrt, atan2
    
    R = 6371  # Earth radius in km
    
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    
    return R * c


def linear_view(request, bus_id):
    """
    Linear train-style view showing bus route progress
    Displays stops in a vertical timeline with current position
    """
    bus = get_object_or_404(Bus.objects.select_related('route'), id=bus_id)
    
    if not bus.route:
        return render(request, 'core/error.html', {
            'error': 'No route assigned to this bus'
        })
    
    # Get all route stops
    route_stops = list(bus.route.stops.all().order_by('stop_order'))
    
    # Get current location
    current_location = bus.get_current_location()
    
    # Initialize variables
    current_speed = 0
    progress = 0
    current_stop_index = 0
    distance_covered = 0
    distance_remaining = bus.route.distance_km
    current_stop_name = route_stops[0].stop_name if route_stops else "Start"
    next_stop_name = route_stops[1].stop_name if len(route_stops) > 1 else "End"
    eta = 0
    
    if current_location and route_stops:
        import math
        
        current_speed = current_location.speed_kmh if current_location.speed_kmh else 0
        
        # Find nearest stop to current location
        min_distance = float('inf')
        for idx, stop in enumerate(route_stops):
            lat1 = float(current_location.latitude)
            lon1 = float(current_location.longitude)
            lat2 = float(stop.latitude)
            lon2 = float(stop.longitude)
            
            # Calculate distance
            dist = math.sqrt((lat2 - lat1)**2 + (lon2 - lon1)**2) * 111
            
            if dist < min_distance:
                min_distance = dist
                current_stop_index = idx
        
        # Calculate progress percentage
        total_stops = len(route_stops) - 1
        if total_stops > 0:
            progress = (current_stop_index / total_stops) * 100
        
        # Calculate distance covered and remaining
        distance_covered = (current_stop_index / total_stops) * float(bus.route.distance_km) if total_stops > 0 else 0
        distance_remaining = float(bus.route.distance_km) - distance_covered
        
        # Get current and next stop names
        current_stop_name = route_stops[current_stop_index].stop_name
        next_stop_name = route_stops[current_stop_index + 1].stop_name if current_stop_index < len(route_stops) - 1 else "Final Stop"
        
        # Calculate ETA to next stop
        if current_stop_index < len(route_stops) - 1 and current_speed > 0:
            next_stop = route_stops[current_stop_index + 1]
            lat1 = float(current_location.latitude)
            lon1 = float(current_location.longitude)
            lat2 = float(next_stop.latitude)
            lon2 = float(next_stop.longitude)
            
            distance_to_next = math.sqrt((lat2 - lat1)**2 + (lon2 - lon1)**2) * 111
            eta = int((distance_to_next / current_speed) * 60)
    
    context = {
        'bus': bus,
        'route_stops': route_stops,
        'current_location': current_location,
        'current_speed': round(current_speed, 1),
        'progress': round(progress, 1),
        'current_stop_index': current_stop_index,
        'distance_covered': round(distance_covered, 1),
        'distance_remaining': round(distance_remaining, 1),
        'current_stop_name': current_stop_name,
        'next_stop_name': next_stop_name,
        'eta': eta
    }
    
    return render(request, 'core/linear_view.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def search_routes(request):
    """
    API endpoint to search for bus routes between two locations
    Uses Dijkstra's algorithm to find optimal paths
    """
    try:
        data = json.loads(request.body)
        from_location = data.get('from')
        to_location = data.get('to')
        
        print(f"=== ROUTE SEARCH DEBUG ===")
        print(f"From: {from_location}")
        print(f"To: {to_location}")
        
        if not from_location or not to_location:
            return JsonResponse({
                'success': False,
                'error': 'Both from and to locations are required'
            }, status=400)
        
        # Build route graph
        graph = routing_engine.build_route_graph()
        print(f"Graph built: {len(graph.nodes)} nodes, {len(graph.routes)} routes")
        
        if not graph.nodes:
            return JsonResponse({
                'success': False,
                'error': 'No bus routes available in the system'
            }, status=404)
        
        # Try to find stops by name first, then by coordinates
        start_stops = []
        end_stops = []
        
        # If 'name' is provided, search by name (returns list of all matching stops)
        if 'name' in from_location:
            start_stops = routing_engine.find_stop_by_name(graph, from_location['name'])
            print(f"Found {len(start_stops)} start stops for '{from_location['name']}'")
            if start_stops:
                print(f"  First start stop has {len(start_stops[0].connections)} connections")
        
        # If not found by name, try coordinates
        if not start_stops and 'lat' in from_location and 'lng' in from_location:
            nearest = routing_engine.find_nearest_stop(
                graph, 
                float(from_location['lat']), 
                float(from_location['lng'])
            )
            if nearest:
                start_stops = [nearest]
                print(f"Found nearest start stop by coords: {nearest.name}")
        
        # Same for destination
        if 'name' in to_location:
            end_stops = routing_engine.find_stop_by_name(graph, to_location['name'])
            print(f"Found {len(end_stops)} end stops for '{to_location['name']}'")
            if end_stops:
                print(f"  First end stop has {len(end_stops[0].connections)} connections")
        
        if not end_stops and 'lat' in to_location and 'lng' in to_location:
            nearest = routing_engine.find_nearest_stop(
                graph,
                float(to_location['lat']),
                float(to_location['lng'])
            )
            if nearest:
                end_stops = [nearest]
                print(f"Found nearest end stop by coords: {nearest.name}")
        
        if not start_stops or not end_stops:
            return JsonResponse({
                'success': False,
                'error': f'No bus stops found for the selected locations. Start: {from_location.get("name", "Unknown")}, End: {to_location.get("name", "Unknown")}'
            }, status=404)
        
        # Try to find routes between ANY combination of start and end stops
        all_route_paths = []
        combinations_tried = 0
        for start_stop in start_stops:
            for end_stop in end_stops:
                if start_stop.stop_id == end_stop.stop_id:
                    continue
                
                combinations_tried += 1
                # Find routes using Dijkstra's algorithm
                route_paths = routing_engine.dijkstra_route_search(graph, start_stop, end_stop)
                print(f"  Tried {start_stop.name}(id={start_stop.stop_id}) -> {end_stop.name}(id={end_stop.stop_id}): {len(route_paths)} paths found")
                all_route_paths.extend(route_paths)
        
        print(f"Tried {combinations_tried} combinations, found {len(all_route_paths)} total paths")
        
        if not all_route_paths:
            return JsonResponse({
                'success': False,
                'error': f'No routes found between {from_location.get("name", "Unknown")} and {to_location.get("name", "Unknown")}. Please try a different route or check back later.'
            }, status=404)
        
        # Sort by best routes (fewest transfers, shortest distance)
        all_route_paths.sort(key=lambda x: (x['num_transfers'], x['distance']))
        
        # Take top 5 unique routes
        unique_routes = []
        seen_routes = set()
        for path in all_route_paths:
            route_signature = tuple(path['routes'])
            if route_signature not in seen_routes:
                seen_routes.add(route_signature)
                unique_routes.append(path)
                if len(unique_routes) >= 5:
                    break
        
        # Format routes for display
        formatted_routes = []
        for route_path in unique_routes:
            formatted = routing_engine.format_route_for_display(route_path, graph)
            
            # Get bus information for each segment
            for segment in formatted['segments']:
                route_id = segment['route']['id']
                bus_schedules = routing_engine.get_bus_schedules(route_id)
                
                segment['buses'] = [{
                    'number': schedule['bus'].bus_number,
                    'is_online': schedule['is_online'],
                    'is_running': schedule['is_running'],
                    'departure_time': schedule['departure_time'].strftime('%H:%M') if schedule['departure_time'] else 'N/A'
                } for schedule in bus_schedules]
                
                # Convert stops to dict
                segment['stops'] = [{
                    'name': stop.name,
                    'lat': stop.latitude,
                    'lng': stop.longitude
                } for stop in segment['stops']]
            
            formatted_routes.append(formatted)
        
        return JsonResponse({
            'success': True,
            'routes': formatted_routes,
            'start_stop': {
                'name': from_location.get('name', 'Unknown'),
                'lat': start_stops[0].latitude if start_stops else 0,
                'lng': start_stops[0].longitude if start_stops else 0
            },
            'end_stop': {
                'name': to_location.get('name', 'Unknown'),
                'lat': end_stops[0].latitude if end_stops else 0,
                'lng': end_stops[0].longitude if end_stops else 0
            }
        })
        
    except Exception as e:
        import traceback
        print(f"Error in search_routes: {str(e)}")
        print(traceback.format_exc())
        return JsonResponse({
            'success': False,
            'error': f'Server error: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def request_location_sms(request, bus_id):
    """
    API endpoint for passengers to request bus location via SMS
    Sends SMS only when explicitly requested by the user
    """
    try:
        bus = Bus.objects.select_related('route').get(id=bus_id)
        
        # Check if subscriber phone is configured
        if not bus.subscriber_phone:
            return JsonResponse({
                'success': False,
                'error': 'No subscriber phone configured for this bus'
            }, status=400)
        
        # Get current or last known location
        current_location = bus.get_current_location()
        
        if not current_location:
            return JsonResponse({
                'success': False,
                'error': 'No GPS data available for this bus'
            }, status=404)
        
        # Check if driver is online (has recent GPS data within 2 minutes)
        is_online = bus.is_driver_online()
        
        # Prepare location data
        lat = current_location.latitude
        lng = current_location.longitude
        speed = current_location.speed_kmh if current_location.speed_kmh else 0
        
        # Google Maps link
        maps_link = f"https://maps.google.com/?q={lat},{lng}"
        
        # Determine status message
        if is_online:
            status_msg = "Driver ONLINE - Live tracking"
        else:
            # Check how old the location is
            age = timezone.now() - current_location.timestamp
            minutes_old = int(age.total_seconds() / 60)
            status_msg = f"Last known location ({minutes_old} min ago)"
        
        # Format SMS message
        message_body = (
            f"Bus {bus.bus_number} Location\n"
            f"GPS: {lat:.6f}, {lng:.6f}\n"
            f"Speed: {speed:.1f} km/h\n"
            f"Maps: {maps_link}\n"
            f"{status_msg}"
        )
        
        # Try to send SMS using Twilio
        try:
            from twilio.rest import Client
            from django.conf import settings
            
            # Check if Twilio is configured
            if not hasattr(settings, 'TWILIO_ACCOUNT_SID') or settings.TWILIO_ACCOUNT_SID == 'your_account_sid_here':
                return JsonResponse({
                    'success': False,
                    'error': 'SMS service not configured. Please contact administrator.'
                })
            
            # Initialize Twilio client
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            
            # Send SMS
            message = client.messages.create(
                body=message_body,
                from_=settings.TWILIO_PHONE_NUMBER,
                to=bus.subscriber_phone
            )
            
            return JsonResponse({
                'success': True,
                'message': f'Location sent via SMS to {bus.subscriber_phone}',
                'sms_id': message.sid,
                'status': 'online' if is_online else 'offline',
                'location': {
                    'latitude': float(lat),
                    'longitude': float(lng),
                    'speed': float(speed),
                    'timestamp': current_location.timestamp.isoformat()
                }
            })
            
        except ImportError:
            return JsonResponse({
                'success': False,
                'error': 'SMS service library not installed'
            }, status=500)
            
        except Exception as e:
            # Log error but return location data
            print(f"SMS Error for bus {bus.bus_number}: {str(e)}")
            
            return JsonResponse({
                'success': False,
                'error': f'Failed to send SMS: {str(e)}',
                'location': {
                    'latitude': float(lat),
                    'longitude': float(lng),
                    'speed': float(speed),
                    'timestamp': current_location.timestamp.isoformat(),
                    'maps_link': maps_link
                }
            }, status=500)
            
    except Bus.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Bus not found'
        }, status=404)
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


def route_visualizer_page(request):
    """
    Route Visualizer - Professional network view showing all routes and crossing points
    """
    context = {
        'page_title': 'Route Network Visualizer - SaddaSafar',
    }
    return render(request, 'core/route_visualizer.html', context)


@csrf_exempt
@require_http_methods(["GET"])
def get_all_routes_network(request):
    """
    API endpoint for route visualizer
    Returns all routes with their stops and active buses
    """
    try:
        # Fetch all routes with their stops and buses
        routes = Route.objects.prefetch_related(
            'routestop_set',
            'bus_set'
        ).all()
        
        routes_data = []
        
        for route in routes:
            # Get all stops for this route, ordered by stop_order
            stops = route.routestop_set.all().order_by('stop_order')
            
            stops_data = []
            for stop in stops:
                stops_data.append({
                    'id': stop.id,
                    'name': stop.stop_name,
                    'lat': float(stop.latitude),
                    'lng': float(stop.longitude),
                    'order': stop.stop_order,
                    'arrival_time': stop.arrival_time.strftime('%H:%M') if stop.arrival_time else None,
                    'departure_time': stop.departure_time.strftime('%H:%M') if stop.departure_time else None,
                })
            
            # Get all buses for this route
            buses = route.bus_set.all()
            
            buses_data = []
            for bus in buses:
                # Get latest GPS log for current position
                latest_gps = GPSLog.objects.filter(bus=bus).order_by('-timestamp').first()
                
                current_location = None
                if latest_gps:
                    current_location = {
                        'lat': float(latest_gps.latitude),
                        'lng': float(latest_gps.longitude),
                        'timestamp': latest_gps.timestamp.isoformat(),
                    }
                
                buses_data.append({
                    'id': bus.id,
                    'number': bus.bus_number,
                    'status': bus.status,
                    'capacity': bus.capacity,
                    'bus_type': bus.bus_type,
                    'current_location': current_location,
                })
            
            routes_data.append({
                'id': route.id,
                'name': route.name,
                'route_number': route.route_number,
                'start_location': route.start_location,
                'end_location': route.end_location,
                'distance': float(route.distance) if route.distance else 0,
                'estimated_duration': route.estimated_duration_minutes,
                'stops': stops_data,
                'buses': buses_data,
            })
        
        return JsonResponse({
            'success': True,
            'routes': routes_data,
            'total_routes': len(routes_data),
        })
        
    except Exception as e:
        print(f"ERROR in get_all_routes_network: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def bus_complete_route(request, bus_number):
    """
    Get complete route details for a specific bus including all stops, timings, and schedule
    """
    try:
        # Get the bus
        bus = Bus.objects.select_related('route').prefetch_related(
            'route__stops'
        ).get(bus_number=bus_number)
        
        if not bus.route:
            return JsonResponse({
                'success': False,
                'error': 'Bus has no assigned route'
            }, status=404)
        
        route = bus.route
        
        # Get all stops in order
        stops = route.stops.all().order_by('stop_order')
        
        stops_data = []
        for stop in stops:
            # Get schedule for this stop
            schedule = BusSchedule.objects.filter(
                bus=bus,
                stop=stop
            ).first()
            
            stops_data.append({
                'id': stop.id,
                'name': stop.stop_name,
                'lat': float(stop.latitude),
                'lng': float(stop.longitude),
                'order': stop.stop_order,
                'arrival_time': schedule.scheduled_arrival_time.strftime('%I:%M %p') if schedule and schedule.scheduled_arrival_time else None,
                'departure_time': schedule.scheduled_departure_time.strftime('%I:%M %p') if schedule and schedule.scheduled_departure_time else None,
                'estimated_duration': stop.estimated_duration_minutes if hasattr(stop, 'estimated_duration_minutes') else None,
            })
        
        # Get bus details
        bus_data = {
            'bus_number': bus.bus_number,
            'bus_type': bus.get_bus_type_display(),
            'capacity': bus.capacity,
            'status': bus.get_status_display(),
            'driver_name': bus.driver_name,
            'driver_phone': bus.driver_phone,
        }
        
        # Get route details
        route_data = {
            'id': route.id,
            'name': route.name,
            'route_number': route.route_number,
            'start_location': route.start_location,
            'end_location': route.end_location,
            'distance_km': float(route.distance_km) if route.distance_km else 0,
            'total_stops': stops.count(),
        }
        
        return JsonResponse({
            'success': True,
            'bus': bus_data,
            'route': route_data,
            'stops': stops_data,
        })
        
    except Bus.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': f'Bus {bus_number} not found'
        }, status=404)
    except Exception as e:
        print(f"ERROR in bus_complete_route: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


# ============================================
# DRIVER DASHBOARD VIEWS
# ============================================

def driver_dashboard(request, bus_id):
    """
    Professional driver dashboard with analytics
    Shows: passengers, earnings, delays, alerts
    """
    from .dashboard_utils import get_dashboard_data
    
    bus = get_object_or_404(Bus.objects.select_related('route'), id=bus_id)
    dashboard_data = get_dashboard_data(bus)
    
    context = {
        'page_title': f'Driver Dashboard - {bus.bus_number}',
        'bus': bus,
        'data': dashboard_data,
    }
    return render(request, 'core/driver_dashboard.html', context)


@csrf_exempt
@require_http_methods(["GET"])
def api_dashboard_data(request, bus_id):
    """API endpoint for dashboard data"""
    from .dashboard_utils import get_dashboard_data
    
    try:
        bus = Bus.objects.get(id=bus_id)
        data = get_dashboard_data(bus)
        
        # Convert to JSON-serializable format
        response_data = {
            'today': data['today'],
            'delay': {
                'minutes': data['delay']['minutes'],
                'traffic_status': data['delay']['traffic_status'],
                'next_stop': data['delay']['next_stop'].stop_name if data['delay']['next_stop'] else None,
                'eta': data['delay']['eta'].isoformat() if data['delay']['eta'] else None
            },
            'performance': data['performance'],
            'alerts': [
                {
                    'type': alert.get_alert_type_display(),
                    'message': alert.message,
                    'priority': alert.priority,
                    'timestamp': alert.timestamp.isoformat()
                }
                for alert in data['alerts']
            ]
        }
        
        return JsonResponse(response_data)
        
    except Bus.DoesNotExist:
        return JsonResponse({'error': 'Bus not found'}, status=404)


@csrf_exempt
@require_http_methods(["POST"])
def api_update_passenger_count(request, bus_id):
    """API endpoint to update passenger count"""
    from .dashboard_utils import update_passenger_count
    
    try:
        bus = Bus.objects.get(id=bus_id)
        data = json.loads(request.body)
        
        boarding = data.get('boarding', 0)
        alighting = data.get('alighting', 0)
        stop_id = data.get('stop_id')
        
        stop = None
        if stop_id:
            stop = RouteStop.objects.get(id=stop_id)
        
        new_count = update_passenger_count(bus, boarding, alighting, stop)
        
        return JsonResponse({
            'success': True,
            'current_count': new_count,
            'message': f'Updated: +{boarding} boarded, -{alighting} alighted'
        })
        
    except Bus.DoesNotExist:
        return JsonResponse({'error': 'Bus not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def api_passenger_alerts(request):
    """API endpoint for passenger alerts"""
    from .dashboard_utils import get_passenger_alerts
    
    route_id = request.GET.get('route_id')
    limit = int(request.GET.get('limit', 10))
    
    route = None
    if route_id:
        try:
            route = Route.objects.get(id=route_id)
        except Route.DoesNotExist:
            pass
    
    alerts = get_passenger_alerts(route, limit)
    
    return JsonResponse({'alerts': alerts})


@csrf_exempt
@require_http_methods(["GET"])
def api_weekly_earnings(request, bus_id):
    """API endpoint for weekly earnings chart"""
    from .dashboard_utils import get_weekly_earnings_chart
    
    try:
        bus = Bus.objects.get(id=bus_id)
        chart_data = get_weekly_earnings_chart(bus)
        
        return JsonResponse({'data': chart_data})
        
    except Bus.DoesNotExist:
        return JsonResponse({'error': 'Bus not found'}, status=404)
