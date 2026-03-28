"""
Test SMS functionality by sending a test message
"""
from django.core.management.base import BaseCommand
from core.models import Bus
from core import sms_service


class Command(BaseCommand):
    help = 'Send a test SMS to verify Twilio configuration'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('📱 Testing SMS functionality...\n'))
        
        try:
            # Get demo bus
            bus = Bus.objects.get(bus_number='PB00-DEMO-001')
            
            if not bus.subscriber_phone:
                self.stdout.write(
                    self.style.ERROR('❌ No subscriber phone configured for demo bus')
                )
                self.stdout.write(
                    self.style.WARNING('Run: python manage.py set_subscriber_phone --phone +919876543210')
                )
                return
            
            # Get latest location
            location = bus.get_current_location()
            
            if not location:
                self.stdout.write(
                    self.style.ERROR('❌ No GPS location found for demo bus')
                )
                self.stdout.write(
                    self.style.WARNING('Run: python manage.py create_demo_bus')
                )
                return
            
            # Create tracker instance just for testing
            tracker = sms_service.SMSTracker(bus.id)
            
            self.stdout.write(f'📍 Bus: {bus.bus_number}')
            self.stdout.write(f'📱 Phone: {bus.subscriber_phone}')
            self.stdout.write(f'🗺️  Location: {location.latitude}, {location.longitude}')
            self.stdout.write('\n📤 Sending test SMS...\n')
            
            # Send test SMS
            success = tracker.send_location_sms(bus, location)
            
            if success:
                self.stdout.write(
                    self.style.SUCCESS('\n✅ Test SMS sent successfully!')
                )
                self.stdout.write(
                    self.style.SUCCESS('Check your phone for the message.')
                )
            else:
                self.stdout.write(
                    self.style.ERROR('\n❌ Failed to send SMS')
                )
                self.stdout.write(
                    self.style.WARNING('Check the console output above for error details')
                )
                self.stdout.write(
                    self.style.WARNING('Verify Twilio credentials in settings.py')
                )
                
        except Bus.DoesNotExist:
            self.stdout.write(
                self.style.ERROR('❌ Demo bus PB00-DEMO-001 not found')
            )
            self.stdout.write(
                self.style.WARNING('Run: python manage.py create_demo_bus')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Error: {str(e)}')
            )
