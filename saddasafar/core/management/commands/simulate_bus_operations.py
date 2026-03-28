"""
Django management command to simulate real-time bus operations
Continuously generates passenger activity, earnings, and alerts for all active buses
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import time
import random
from core.models import Bus, PassengerCount, Earning, Alert, RouteStop
from core.dashboard_utils import update_passenger_count, update_daily_earnings


class Command(BaseCommand):
    help = 'Simulate real-time passenger activity for all buses (runs continuously)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--interval',
            type=int,
            default=10,
            help='Seconds between simulation cycles (default: 10)'
        )
        parser.add_argument(
            '--buses',
            type=str,
            help='Comma-separated bus IDs to simulate (default: all active buses)'
        )

    def handle(self, *args, **options):
        interval = options['interval']
        bus_ids = options.get('buses')
        
        self.stdout.write(self.style.SUCCESS('='*60))
        self.stdout.write(self.style.SUCCESS('🚌 BUS SIMULATION SERVICE STARTED'))
        self.stdout.write(self.style.SUCCESS('='*60))
        self.stdout.write(f'⏱️  Simulation interval: {interval} seconds')
        self.stdout.write(f'🔄 Press Ctrl+C to stop\n')
        
        cycle = 0
        
        try:
            while True:
                cycle += 1
                self.stdout.write(f'\n{self.style.WARNING(f"[Cycle {cycle}]")} {timezone.now().strftime("%H:%M:%S")}')
                
                # Get buses to simulate
                if bus_ids:
                    bus_id_list = [int(x.strip()) for x in bus_ids.split(',')]
                    buses = Bus.objects.filter(id__in=bus_id_list)
                else:
                    buses = Bus.objects.filter(status='ACTIVE')
                
                if not buses.exists():
                    self.stdout.write(self.style.ERROR('❌ No active buses found!'))
                    break
                
                self.stdout.write(f'🚌 Simulating {buses.count()} buses...')
                
                for bus in buses:
                    self.simulate_bus_activity(bus)
                
                self.stdout.write(self.style.SUCCESS(f'✅ Cycle {cycle} complete'))
                
                # Wait for next cycle
                time.sleep(interval)
                
        except KeyboardInterrupt:
            self.stdout.write('\n' + self.style.WARNING('⏸️  Simulation stopped by user'))
            self.stdout.write(self.style.SUCCESS(f'📊 Total cycles completed: {cycle}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'\n❌ Error: {str(e)}'))
            import traceback
            traceback.print_exc()

    def simulate_bus_activity(self, bus):
        """Simulate activity for a single bus"""
        
        # Get current passenger count
        latest_count = PassengerCount.objects.filter(bus=bus).order_by('-timestamp').first()
        current_passengers = latest_count.count if latest_count else 0
        
        # Determine if this is a stop event (50% chance)
        is_stop_event = random.random() < 0.5
        
        if is_stop_event:
            # Simulate passengers boarding and alighting at a stop
            boarding = random.randint(0, 12)  # 0-12 passengers board
            max_alighting = min(current_passengers, 15)  # Can't alight more than on bus
            alighting = random.randint(0, max_alighting) if max_alighting > 0 else 0
            
            if boarding > 0 or alighting > 0:
                # Get a random stop from bus route
                stop = None
                if bus.route:
                    stops = bus.route.stops.all()
                    if stops.exists():
                        stop = random.choice(stops)
                
                # Update passenger count
                try:
                    new_count = update_passenger_count(bus, boarding, alighting, stop)
                    
                    self.stdout.write(
                        f'  🚍 {bus.bus_number}: '
                        f'+{boarding} boarded, -{alighting} alighted → '
                        f'{self.style.SUCCESS(str(new_count))} passengers'
                        f'{f" at {stop.stop_name}" if stop else ""}'
                    )
                    
                    # Create arrival alert (20% chance)
                    if stop and random.random() < 0.2:
                        self.create_arrival_alert(bus, stop)
                    
                    # Create departure alert (15% chance)
                    if stop and random.random() < 0.15:
                        self.create_departure_alert(bus, stop)
                    
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'  ❌ {bus.bus_number}: Error - {str(e)}'))
            else:
                self.stdout.write(f'  ⚪ {bus.bus_number}: No activity this cycle')
        else:
            # Bus in transit, no passenger changes
            self.stdout.write(f'  🚌 {bus.bus_number}: In transit ({current_passengers} passengers)')
        
        # Randomly create delay alerts (10% chance)
        if random.random() < 0.1:
            self.create_delay_alert(bus)

    def create_arrival_alert(self, bus, stop):
        """Create arrival notification"""
        message = f"Bus {bus.bus_number} has arrived at {stop.stop_name}"
        
        Alert.objects.create(
            bus=bus,
            alert_type='ARRIVAL',
            priority='MEDIUM',
            message=message,
            stop=stop,
            expires_at=timezone.now() + timedelta(minutes=30)
        )
        
        self.stdout.write(f'    📍 Alert: Arrived at {stop.stop_name}')

    def create_departure_alert(self, bus, stop):
        """Create departure notification"""
        message = f"Bus {bus.bus_number} departed from {stop.stop_name} at {timezone.now().strftime('%I:%M %p')}"
        
        Alert.objects.create(
            bus=bus,
            alert_type='DEPARTURE',
            priority='LOW',
            message=message,
            stop=stop,
            expires_at=timezone.now() + timedelta(hours=1)
        )
        
        self.stdout.write(f'    🚀 Alert: Departed from {stop.stop_name}')

    def create_delay_alert(self, bus):
        """Create delay notification"""
        delay_minutes = random.randint(5, 20)
        reasons = ['heavy traffic', 'road construction', 'weather conditions', 'high passenger volume']
        reason = random.choice(reasons)
        
        message = f"Bus {bus.bus_number} is running {delay_minutes} minutes late due to {reason}"
        
        priority = 'HIGH' if delay_minutes > 15 else 'MEDIUM'
        
        Alert.objects.create(
            bus=bus,
            alert_type='DELAY',
            priority=priority,
            message=message,
            delay_minutes=delay_minutes,
            expires_at=timezone.now() + timedelta(hours=1)
        )
        
        self.stdout.write(f'    ⏰ Alert: {delay_minutes}min delay - {reason}')
