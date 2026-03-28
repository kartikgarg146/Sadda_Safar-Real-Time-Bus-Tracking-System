"""
Test script to debug routing engine
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saddasafar.settings')
django.setup()

from core import routing_engine
from core.models import RouteStop

print("=" * 60)
print("ROUTING ENGINE DEBUG TEST")
print("=" * 60)

# Build the graph
print("\n1. Building route graph...")
graph = routing_engine.build_route_graph()
print(f"   ✓ Graph has {len(graph.nodes)} nodes")
print(f"   ✓ Graph has {len(graph.routes)} routes")

# Test finding Chandigarh stops
print("\n2. Finding Chandigarh stops...")
chd_nodes = routing_engine.find_stop_by_name(graph, 'Chandigarh')
print(f"   ✓ Found {len(chd_nodes)} Chandigarh nodes")

if chd_nodes:
    print(f"\n   Sample Chandigarh nodes:")
    for i, node in enumerate(chd_nodes[:3]):
        print(f"   - Node {i+1}: ID={node.stop_id}, Name={node.name}")
        print(f"     Connections: {len(node.connections)}")
        if node.connections:
            print(f"     Sample connections:")
            for j, (neighbor, dist, route_id, buses) in enumerate(node.connections[:2]):
                print(f"       → {neighbor.name} (distance: {dist:.2f}km, route: {route_id})")

# Test finding Ludhiana stops
print("\n3. Finding Ludhiana stops...")
ldh_nodes = routing_engine.find_stop_by_name(graph, 'Ludhiana')
print(f"   ✓ Found {len(ldh_nodes)} Ludhiana nodes")

if ldh_nodes:
    print(f"\n   Sample Ludhiana nodes:")
    for i, node in enumerate(ldh_nodes[:3]):
        print(f"   - Node {i+1}: ID={node.stop_id}, Name={node.name}")
        print(f"     Connections: {len(node.connections)}")
        if node.connections:
            print(f"     Sample connections:")
            for j, (neighbor, dist, route_id, buses) in enumerate(node.connections[:2]):
                print(f"       → {neighbor.name} (distance: {dist:.2f}km, route: {route_id})")

# Try routing
print("\n4. Testing routing from Chandigarh to Ludhiana...")
if chd_nodes and ldh_nodes:
    total_paths = 0
    for i, start in enumerate(chd_nodes[:3]):  # Test first 3
        for j, end in enumerate(ldh_nodes[:3]):  # Test first 3
            if start.stop_id == end.stop_id:
                continue
            
            print(f"\n   Attempt {i*3+j+1}: {start.name}(ID={start.stop_id}) → {end.name}(ID={end.stop_id})")
            paths = routing_engine.dijkstra_route_search(graph, start, end)
            print(f"   → Found {len(paths)} paths")
            total_paths += len(paths)
            
            if paths:
                print(f"      Best path: {paths[0]['num_transfers']} transfers, {paths[0]['distance']:.2f}km")
    
    print(f"\n   ✓ Total paths found across all attempts: {total_paths}")
else:
    print("   ✗ Cannot test - missing start or end nodes")

# Check database stats
print("\n5. Database statistics...")
print(f"   ✓ Total RouteStop objects: {RouteStop.objects.count()}")
print(f"   ✓ Chandigarh stops in DB: {RouteStop.objects.filter(stop_name='Chandigarh').count()}")
print(f"   ✓ Ludhiana stops in DB: {RouteStop.objects.filter(stop_name='Ludhiana').count()}")

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)
