"""
Management command to monitor driver status and start SMS tracking when they go offline
Run this periodically (e.g., every minute) using a cron job or task scheduler
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from core.models import Bus
from core import sms_service


class Command(BaseCommand):
    help = 'Check for offline drivers and start SMS tracking for their buses'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('🔍 Checking for offline drivers...'))
        
        try:
            # Get all active buses with subscriber phones (skip demo buses without subscribers)
            active_buses = Bus.objects.filter(
                status='ACTIVE',
                subscriber_phone__isnull=False
            ).exclude(subscriber_phone='')
            
            if not active_buses.exists():
                self.stdout.write(self.style.WARNING('⚠️  No active buses with subscriber phones found'))
                return
            
            offline_count = 0
            online_count = 0
            
            for bus in active_buses:
                try:
                    # Check if driver is online (sent update within last 2 minutes - increased tolerance)
                    is_online = bus.is_driver_online()
                    
                    # Get last activity time for logging
                    latest_log = bus.get_current_location()
                    time_since_update = "Never"
                    if latest_log:
                        seconds = (timezone.now() - latest_log.timestamp).total_seconds()
                        time_since_update = f"{int(seconds)}s ago"
                    
                    if not is_online:
                        # Driver is offline
                        if not sms_service.is_sms_tracking_active(bus.id):
                            # Start SMS tracking
                            sms_service.start_sms_tracking(bus.id)
                            self.stdout.write(
                                self.style.ERROR(
                                    f'🔴 Bus {bus.bus_number} - Driver OFFLINE (last update: {time_since_update}), '
                                    f'started SMS tracking to {bus.subscriber_phone}'
                                )
                            )
                            offline_count += 1
                        else:
                            self.stdout.write(
                                self.style.WARNING(f'⚠️  Bus {bus.bus_number} - Already tracking via SMS (last update: {time_since_update})')
                            )
                    else:
                        # Driver is online
                        if sms_service.is_sms_tracking_active(bus.id):
                            # Stop SMS tracking if it's running
                            sms_service.stop_sms_tracking(bus.id)
                            self.stdout.write(
                                self.style.SUCCESS(f'🟢 Bus {bus.bus_number} - Driver ONLINE (last update: {time_since_update}), stopped SMS tracking')
                            )
                        online_count += 1
                        
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'❌ Error checking bus {bus.bus_number}: {str(e)}')
                    )
                    continue
            
            # Summary
            self.stdout.write(
                self.style.SUCCESS(
                    f'\n✅ Check complete - Online: {online_count}, Offline (SMS tracking): {offline_count}'
                )
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Fatal error in offline driver check: {str(e)}')
            )
