"""
Test command to manually send one SMS from the tracker
"""
from django.core.management.base import BaseCommand
from core.models import Bus
from core import sms_service


class Command(BaseCommand):
    help = 'Manually send one SMS to test the tracker'

    def handle(self, *args, **options):
        try:
            bus = Bus.objects.get(bus_number='PB00-DEMO-001')
            location = bus.get_current_location()
            
            if not location:
                self.stdout.write(self.style.ERROR('❌ No GPS location found'))
                return
            
            if not bus.subscriber_phone:
                self.stdout.write(self.style.ERROR('❌ No subscriber phone set'))
                return
            
            self.stdout.write(f'📍 Bus: {bus.bus_number}')
            self.stdout.write(f'📱 Phone: {bus.subscriber_phone}')
            self.stdout.write(f'🗺️  Location: {location.latitude}, {location.longitude}')
            self.stdout.write('\n📤 Sending SMS via tracker...\n')
            
            # Create tracker and send one SMS
            tracker = sms_service.SMSTracker(bus.id)
            success = tracker.send_location_sms(bus, location)
            
            if success:
                self.stdout.write(self.style.SUCCESS('\n✅ SMS sent successfully!'))
            else:
                self.stdout.write(self.style.ERROR('\n❌ SMS failed'))
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Error: {str(e)}'))
            import traceback
            traceback.print_exc()
