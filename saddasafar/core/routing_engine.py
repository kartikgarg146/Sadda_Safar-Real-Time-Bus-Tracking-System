"""
Advanced Bus Routing Engine for SaddaSafar
Uses Dijkstra's algorithm and real-time bus data to find optimal routes
"""
import heapq
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
from django.db.models import Q
import math


class RouteNode:
    """Represents a stop/station in the route graph"""
    def __init__(self, stop_id, name, latitude, longitude):
        self.stop_id = stop_id
        self.name = name
        self.latitude = latitude
        self.longitude = longitude
        self.connections = []  # List of (neighbor_node, distance, route_id, bus_numbers) - instance variable
    
    def __lt__(self, other):
        return self.stop_id < other.stop_id


class RouteGraph:
    """Graph representation of the entire bus network"""
    def __init__(self):
        self.nodes = {}  # stop_id -> RouteNode
        self.routes = {}  # route_id -> route_info
    
    def add_node(self, stop_id, name, latitude, longitude):
        """Add a stop to the graph"""
        if stop_id not in self.nodes:
            self.nodes[stop_id] = RouteNode(stop_id, name, latitude, longitude)
        return self.nodes[stop_id]
    
    def add_edge(self, from_stop_id, to_stop_id, distance, route_id, bus_numbers):
        """Add a connection between two stops"""
        if from_stop_id in self.nodes and to_stop_id in self.nodes:
            from_node = self.nodes[from_stop_id]
            to_node = self.nodes[to_stop_id]
            from_node.connections.append((to_node, distance, route_id, bus_numbers))
    
    def calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculate Haversine distance between two coordinates in km"""
        R = 6371  # Earth's radius in km
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return R * c


def build_route_graph():
    """Build the complete route graph from database"""
    from .models import Route, RouteStop, Bus
    
    graph = RouteGraph()
    
    # Get all routes with their stops
    routes = Route.objects.prefetch_related('stops', 'buses').all()
    
    # FIRST PASS: Add all nodes from all routes
    for route in routes:
        stops = list(route.stops.all().order_by('stop_order'))
        
        for stop in stops:
            # Add each stop as a node (if not already added)
            if stop.id not in graph.nodes:
                graph.add_node(
                    stop.id,
                    stop.stop_name,
                    float(stop.latitude),
                    float(stop.longitude)
                )
    
    # SECOND PASS: Add edges and route info
    for route in routes:
        # Get stops in order
        stops = list(route.stops.all().order_by('stop_order'))
        
        # Get active buses on this route
        active_buses = route.buses.filter(status='ACTIVE')
        bus_numbers = [bus.bus_number for bus in active_buses]
        
        # Store route info
        graph.routes[route.id] = {
            'id': route.id,
            'name': route.name,
            'route_number': route.route_number,
            'distance_km': float(route.distance_km),
            'buses': bus_numbers
        }
        
        # Add edges between consecutive stops
        for i in range(len(stops) - 1):
            current_stop = stops[i]
            next_stop = stops[i + 1]
            
            # Calculate distance between consecutive stops
            distance = graph.calculate_distance(
                float(current_stop.latitude),
                float(current_stop.longitude),
                float(next_stop.latitude),
                float(next_stop.longitude)
            )
            
            # Add edge (directional)
            graph.add_edge(
                current_stop.id,
                next_stop.id,
                    distance,
                    route.id,
                    bus_numbers
                )
    
    return graph


def find_nearest_stop(graph: RouteGraph, latitude: float, longitude: float) -> Optional[RouteNode]:
    """Find the nearest bus stop to given coordinates"""
    if not graph.nodes:
        return None
    
    min_distance = float('inf')
    nearest_node = None
    
    for node in graph.nodes.values():
        distance = graph.calculate_distance(
            latitude, longitude,
            node.latitude, node.longitude
        )
        
        if distance < min_distance:
            min_distance = distance
            nearest_node = node
    
    return nearest_node


def find_stop_by_name(graph: RouteGraph, stop_name: str) -> List[RouteNode]:
    """
    Find all stops matching the name (case-insensitive, partial match)
    Returns list of nodes since same city may appear on multiple routes
    """
    stop_name_lower = stop_name.lower().strip()
    matching_nodes = []
    
    # Find all exact matches first
    for node in graph.nodes.values():
        if node.name.lower() == stop_name_lower:
            matching_nodes.append(node)
    
    # If no exact matches, try partial matches
    if not matching_nodes:
        for node in graph.nodes.values():
            if stop_name_lower in node.name.lower() or node.name.lower() in stop_name_lower:
                matching_nodes.append(node)
    
    return matching_nodes


def dijkstra_route_search(graph: RouteGraph, start_node: RouteNode, end_node: RouteNode):
    """
    Find all possible routes from start to end using Dijkstra's algorithm
    Returns list of route paths with details
    """
    # Priority queue: (total_distance, current_node, path, routes_used, buses_available)
    pq = [(0, start_node, [start_node], [], [])]
    visited = set()
    all_paths = []
    
    while pq:
        current_distance, current_node, path, routes_used, buses = heapq.heappop(pq)
        
        # Found destination
        if current_node.stop_id == end_node.stop_id:
            all_paths.append({
                'distance': current_distance,
                'stops': path,
                'routes': routes_used,
                'buses': buses,
                'num_transfers': len(set(routes_used)) - 1
            })
            continue
        
        # Skip if already visited with shorter path
        if current_node.stop_id in visited:
            continue
        
        visited.add(current_node.stop_id)
        
        # Explore neighbors
        for neighbor, edge_distance, route_id, bus_numbers in current_node.connections:
            if neighbor.stop_id not in visited:
                new_distance = current_distance + edge_distance
                new_path = path + [neighbor]
                new_routes = routes_used + [route_id]
                new_buses = buses + [bus_numbers]
                
                heapq.heappush(pq, (
                    new_distance,
                    neighbor,
                    new_path,
                    new_routes,
                    new_buses
                ))
    
    # Sort by: 1) Number of transfers, 2) Distance
    all_paths.sort(key=lambda x: (x['num_transfers'], x['distance']))
    
    return all_paths[:5]  # Return top 5 routes


def get_bus_schedules(route_id: int, current_time: datetime = None):
    """
    Get bus schedules for a route
    Returns list of buses with their next arrival times
    """
    from .models import Bus, BusSchedule
    
    if current_time is None:
        current_time = datetime.now()
    
    # Get active buses on this route
    buses = Bus.objects.filter(route_id=route_id, status='ACTIVE')
    
    bus_schedules = []
    for bus in buses:
        # Get schedule for this bus
        schedule = BusSchedule.objects.filter(
            bus=bus,
            day_of_week=current_time.weekday()
        ).first()
        
        if schedule:
            # Check if bus is currently running
            is_running = (
                schedule.departure_time <= current_time.time() <= schedule.arrival_time
            )
            
            bus_schedules.append({
                'bus': bus,
                'departure_time': schedule.departure_time,
                'arrival_time': schedule.arrival_time,
                'is_running': is_running,
                'is_online': bus.is_driver_online(),
                'current_location': bus.get_current_location()
            })
        else:
            # No schedule, assume running all day
            bus_schedules.append({
                'bus': bus,
                'departure_time': None,
                'arrival_time': None,
                'is_running': True,
                'is_online': bus.is_driver_online(),
                'current_location': bus.get_current_location()
            })
    
    return bus_schedules


def calculate_eta(route_path, bus_speed_kmh=40):
    """
    Calculate estimated time of arrival based on route distance
    """
    total_distance = route_path['distance']
    eta_hours = total_distance / bus_speed_kmh
    eta_minutes = int(eta_hours * 60)
    
    return eta_minutes


def format_route_for_display(route_path, graph: RouteGraph):
    """
    Format route path for user-friendly display
    """
    stops = route_path['stops']
    routes_used = route_path['routes']
    
    # Group consecutive stops by route
    segments = []
    current_segment = {
        'route': None,
        'stops': [],
        'buses': []
    }
    
    for i, stop in enumerate(stops):
        if i < len(routes_used):
            route_id = routes_used[i]
            
            if current_segment['route'] != route_id:
                # New segment
                if current_segment['stops']:
                    segments.append(current_segment)
                
                current_segment = {
                    'route': graph.routes[route_id],
                    'stops': [stop],
                    'buses': route_path['buses'][i] if i < len(route_path['buses']) else []
                }
            else:
                current_segment['stops'].append(stop)
        else:
            current_segment['stops'].append(stop)
    
    if current_segment['stops']:
        segments.append(current_segment)
    
    return {
        'total_distance': round(route_path['distance'], 2),
        'num_transfers': route_path['num_transfers'],
        'eta_minutes': calculate_eta(route_path),
        'segments': segments
    }


def geocode_location(address: str):
    """
    Convert address to coordinates using geocoding
    For now, returns mock data - integrate with Google Maps Geocoding API
    """
    # TODO: Integrate with Google Maps Geocoding API
    # Example: Use googlemaps library
    # gmaps = googlemaps.Client(key='YOUR_API_KEY')
    # geocode_result = gmaps.geocode(address)
    
    return {
        'latitude': 30.7333,
        'longitude': 76.7794,
        'formatted_address': address
    }
