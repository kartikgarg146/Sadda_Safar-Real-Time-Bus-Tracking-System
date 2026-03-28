"""
Test script to debug graph edge creation
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saddasafar.settings')
django.setup()

from core.models import Route, RouteStop
from core.routing_engine import RouteGraph

print("Testing graph edge creation...")

# Get a sample route
route = Route.objects.filter(start_location='Chandigarh', end_location='Ludhiana').first()

if not route:
    print("No Chandigarh-Ludhiana route found!")
else:
    print(f"\nRoute: {route.name} ({route.route_number})")
    stops = list(route.stops.all().order_by('stop_order'))
    print(f"Stops: {len(stops)}")
    
    # Create a small test graph
    graph = RouteGraph()
    
    for i, stop in enumerate(stops):
        print(f"\n{i+1}. Adding stop: {stop.stop_name} (ID={stop.id})")
        graph.add_node(stop.id, stop.stop_name, float(stop.latitude), float(stop.longitude))
        
        if i < len(stops) - 1:
            next_stop = stops[i + 1]
            distance = graph.calculate_distance(
                float(stop.latitude),
                float(stop.longitude),
                float(next_stop.latitude),
                float(next_stop.longitude)
            )
            
            print(f"   → Connecting to {next_stop.stop_name} (ID={next_stop.id}), distance={distance:.2f}km")
            graph.add_edge(stop.id, next_stop.id, distance, route.id, [])
            
            # Check if edge was added
            if stop.id in graph.nodes:
                node = graph.nodes[stop.id]
                print(f"   ✓ Node {stop.id} now has {len(node.connections)} connections")
                if node.connections:
                    conn_node, conn_dist, conn_route, conn_buses = node.connections[-1]
                    print(f"     Last connection: → {conn_node.name} (ID={conn_node.stop_id})")
            else:
                print(f"   ✗ Node {stop.id} not found in graph!")
    
    print("\n" + "="*60)
    print("Final graph state:")
    print(f"Total nodes: {len(graph.nodes)}")
    
    # Check connections for first few stops
    for i, stop in enumerate(stops[:3]):
        if stop.id in graph.nodes:
            node = graph.nodes[stop.id]
            print(f"{i+1}. {node.name} (ID={node.stop_id}): {len(node.connections)} connections")
