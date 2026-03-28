from django.core.management.base import BaseCommand
from core.models import Bus, Route, RouteStop, GPSLog

class Command(BaseCommand):
    help = 'Remove all route stops and buses except the demo bus'

    def handle(self, *args, **kwargs):
        # Get the demo bus
        demo_bus = Bus.objects.filter(bus_number='PB00-DEMO-001').first()
        
        if not demo_bus:
            self.stdout.write(self.style.ERROR('Demo bus not found!'))
            return
        
        # Delete all GPS logs except for demo bus
        deleted_gps = GPSLog.objects.exclude(bus=demo_bus).delete()
        self.stdout.write(self.style.SUCCESS(f'Deleted {deleted_gps[0]} GPS logs from other buses'))
        
        # Delete all route stops
        deleted_stops = RouteStop.objects.all().delete()
        self.stdout.write(self.style.SUCCESS(f'Deleted {deleted_stops[0]} route stops'))
        
        # Delete all routes
        deleted_routes = Route.objects.all().delete()
        self.stdout.write(self.style.SUCCESS(f'Deleted {deleted_routes[0]} routes'))
        
        # Set demo bus route to None
        demo_bus.route = None
        demo_bus.save()
        self.stdout.write(self.style.SUCCESS(f'Removed route from demo bus'))
        
        # Delete all buses except demo bus
        deleted_buses = Bus.objects.exclude(bus_number='PB00-DEMO-001').delete()
        self.stdout.write(self.style.SUCCESS(f'Deleted {deleted_buses[0]} other buses'))
        
        self.stdout.write(self.style.SUCCESS('\n✅ Database cleanup complete!'))
        self.stdout.write(self.style.SUCCESS(f'Only {demo_bus.bus_number} remains'))
