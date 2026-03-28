"""
Update demo bus with subscriber phone for SMS tracking
"""
from django.core.management.base import BaseCommand
from core.models import Bus


class Command(BaseCommand):
    help = 'Configure subscriber phone for demo bus (must be verified in Twilio Console)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--phone',
            type=str,
            help='Phone number to receive SMS (with country code, e.g., +917289939775) - must be verified in Twilio',
            required=True
        )

    def handle(self, *args, **options):
        phone = options['phone']
        
        try:
            # Get demo bus
            bus = Bus.objects.get(bus_number='PB00-DEMO-001')
            
            # Update subscriber phone
            bus.subscriber_phone = phone
            bus.save()
            
            self.stdout.write(
                self.style.SUCCESS(f'✅ Updated demo bus {bus.bus_number} with subscriber phone: {phone}')
            )
            self.stdout.write(
                self.style.WARNING(f'\n📱 SMS will be sent to this number when driver goes offline')
            )
            self.stdout.write(
                self.style.WARNING(f'⚠️  Make sure {phone} is verified in Twilio Console (trial account requirement)')
            )
            self.stdout.write(
                self.style.WARNING(f'🔗 Verify at: https://console.twilio.com/us1/develop/phone-numbers/manage/verified')
            )
            
        except Bus.DoesNotExist:
            self.stdout.write(
                self.style.ERROR('❌ Demo bus PB00-DEMO-001 not found. Run create_demo_bus first.')
            )
