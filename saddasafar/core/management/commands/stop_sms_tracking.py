"""
Management command to stop all active SMS tracking sessions
Useful for resetting the SMS tracking state
"""
from django.core.management.base import BaseCommand
from core import sms_service


class Command(BaseCommand):
    help = 'Stop all active SMS tracking sessions'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('🛑 Stopping all SMS tracking sessions...'))
        
        # Stop all active SMS tracking
        active_sessions = list(sms_service.active_tracking.keys())
        
        if not active_sessions:
            self.stdout.write(self.style.SUCCESS('✅ No active SMS tracking sessions'))
            return
        
        stopped_count = 0
        for bus_id in active_sessions:
            sms_service.stop_sms_tracking(bus_id)
            stopped_count += 1
            self.stdout.write(self.style.SUCCESS(f'✅ Stopped SMS tracking for bus ID: {bus_id}'))
        
        self.stdout.write(
            self.style.SUCCESS(f'\n🎉 Stopped {stopped_count} SMS tracking session(s)')
        )
