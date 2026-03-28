"""
Bus Complete Route API
Provides detailed route visualization with stops, timings, and connections
"""
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from datetime import datetime, timedelta
from decimal import Decimal
from math import radians, sin, cos, sqrt, atan2

from .models import Bus, Route, RouteStop


@csrf_exempt
@require_http_methods(["GET"])
def get_bus_complete_route(request, bus_number):
    """Get complete route information for a specific bus with all stops, timings, and connections"""
    try:
        # Find the bus
        bus = Bus.objects.filter(bus_number=bus_number).first()
        
        if not bus:
            return JsonResponse({
                'status': 'error',
                'message': f'Bus {bus_number} not found'
            })
        
        # Get the route this bus operates on
        route = bus.route
        
        # Get all stops on this route in order with their details
        route_stops = RouteStop.objects.filter(
            route=route
        ).order_by('stop_order')
        
        # Calculate detailed timing for each stop
        stops_data = []
        base_time = datetime.now().replace(hour=6, minute=0, second=0, microsecond=0)
        cumulative_time = base_time
        
        stops_list = list(route_stops)
        
        for i, route_stop in enumerate(stops_list):
            # Calculate arrival time based on distance (assuming 40 km/h average speed)
            if i > 0:
                prev_stop = stops_list[i-1]
                # Calculate distance using Haversine formula
                R = 6371  # Earth radius in km
                
                lat1, lon1 = radians(float(prev_stop.latitude)), radians(float(prev_stop.longitude))
                lat2, lon2 = radians(float(route_stop.latitude)), radians(float(route_stop.longitude))
                
                dlat = lat2 - lat1
                dlon = lon2 - lon1
                a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
                c = 2 * atan2(sqrt(a), sqrt(1-a))
                distance_km = R * c
                
                # Calculate travel time (40 km/h = 1.5 minutes per km)
                travel_minutes = int(distance_km * 1.5)
                cumulative_time += timedelta(minutes=travel_minutes)
                
                # Add 2-minute stop time
                if i < len(stops_list) - 1:  # Not the last stop
                    cumulative_time += timedelta(minutes=2)
            
            # Calculate cumulative distance
            cumulative_distance = 0
            if i > 0:
                for j in range(i):
                    curr = stops_list[j]
                    nxt = stops_list[j+1]
                    R = 6371
                    lat1, lon1 = radians(float(curr.latitude)), radians(float(curr.longitude))
                    lat2, lon2 = radians(float(nxt.latitude)), radians(float(nxt.longitude))
                    dlat = lat2 - lat1
                    dlon = lon2 - lon1
                    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
                    c = 2 * atan2(sqrt(a), sqrt(1-a))
                    cumulative_distance += R * c
            
            is_major_stop = (i == 0 or i == len(stops_list) - 1 or 
                           'Stop' not in route_stop.stop_name)
            
            stop_info = {
                'id': route_stop.id,
                'name': route_stop.stop_name,
                'stop_name': route_stop.stop_name,
                'latitude': float(route_stop.latitude),
                'longitude': float(route_stop.longitude),
                'stop_order': route_stop.stop_order,
                'arrival_time': cumulative_time.strftime('%H:%M'),
                'is_major_stop': is_major_stop,
                'distance_from_start': cumulative_distance
            }
            stops_data.append(stop_info)
        
        # Find connecting routes at each major stop
        connections_data = []
        for stop_info in stops_data:
            if stop_info['is_major_stop']:
                # Find other routes passing through similar location (within 1km)
                nearby_stops = RouteStop.objects.exclude(
                    route=route
                ).filter(
                    latitude__range=(Decimal(str(stop_info['latitude'] - 0.01)), 
                                   Decimal(str(stop_info['latitude'] + 0.01))),
                    longitude__range=(Decimal(str(stop_info['longitude'] - 0.01)), 
                                    Decimal(str(stop_info['longitude'] + 0.01)))
                ).select_related('route').distinct()[:10]
                
                if nearby_stops.exists():
                    connecting_routes = []
                    seen_routes = set()
                    for nearby_stop in nearby_stops:
                        if nearby_stop.route.id not in seen_routes:
                            seen_routes.add(nearby_stop.route.id)
                            connecting_routes.append({
                                'route_id': nearby_stop.route.id,
                                'route_number': nearby_stop.route.route_number,
                                'name': nearby_stop.route.name,
                                'start': nearby_stop.route.start_location,
                                'end': nearby_stop.route.end_location
                            })
                    
                    if connecting_routes:
                        connections_data.append({
                            'stop_id': stop_info['id'],
                            'stop_name': stop_info['name'],
                            'connecting_routes': connecting_routes[:5]
                        })
        
        # Build response
        response_data = {
            'status': 'success',
            'bus': {
                'bus_number': bus.bus_number,
                'bus_type': bus.get_bus_type_display(),
                'capacity': bus.capacity,
                'status': bus.get_status_display(),
                'driver_name': bus.driver_name,
                'driver_phone': bus.driver_phone,
            },
            'route': {
                'id': route.id,
                'name': route.name,
                'route_number': route.route_number,
                'start_location': route.start_location,
                'end_location': route.end_location,
                'distance_km': float(route.distance_km),
                'estimated_duration_minutes': route.estimated_duration_minutes
            },
            'stops': stops_data,
            'connections': connections_data,
            'total_stops': len(stops_data),
            'major_stops': len([s for s in stops_data if s['is_major_stop']]),
            'departure_time': stops_data[0]['arrival_time'] if stops_data else None,
            'arrival_time': stops_data[-1]['arrival_time'] if stops_data else None
        }
        
        return JsonResponse(response_data)
        
    except Exception as e:
        import traceback
        print(f"Error getting bus route: {str(e)}")
        print(traceback.format_exc())
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        })
