"""
SMS Service for sending bus location updates via Twilio when driver is offline
"""
import threading
import time
from django.conf import settings
from django.utils import timezone
from .models import Bus, GPSLog


# Global dictionary to track active SMS threads for each bus
active_sms_threads = {}


class SMSTracker:
    """Background SMS tracker that sends location updates when driver is offline"""
    
    def __init__(self, bus_id):
        self.bus_id = bus_id
        self.running = False
        self.thread = None
    
    def send_location_sms(self, bus, location):
        """Send SMS with current bus location using Twilio trial account"""
        import sys
        try:
            # Import here to avoid circular imports and handle missing twilio
            try:
                from twilio.rest import Client
            except ImportError:
                msg = "⚠️ Twilio not installed. Run: pip install twilio"
                print(msg, flush=True)
                sys.stdout.flush()
                return False
            
            # Check if Twilio is configured
            if not hasattr(settings, 'TWILIO_ACCOUNT_SID') or settings.TWILIO_ACCOUNT_SID == 'your_account_sid_here':
                msg = "⚠️ Twilio not configured in settings.py"
                print(msg, flush=True)
                sys.stdout.flush()
                return False
            
            # Check if subscriber phone is set
            if not bus.subscriber_phone:
                msg = f"⚠️ No subscriber phone set for bus {bus.bus_number}"
                print(msg, flush=True)
                sys.stdout.flush()
                return False
            
            # Initialize Twilio client
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            
            # Format location message
            lat = location.latitude
            lng = location.longitude
            speed = location.speed_kmh if location.speed_kmh else 0
            
            # Google Maps link
            maps_link = f"https://maps.google.com/?q={lat},{lng}"
            
            message_body = (
                f"Bus {bus.bus_number} Location\n"
                f"GPS: {lat:.6f}, {lng:.6f}\n"
                f"Speed: {speed:.1f} km/h\n"
                f"Maps: {maps_link}\n"
                f"Driver OFFLINE - Auto tracking"
            )
            
            # Send SMS using Twilio
            message = client.messages.create(
                body=message_body,
                from_=settings.TWILIO_PHONE_NUMBER,
                to=bus.subscriber_phone
            )
            
            msg = f"✅ SMS sent to {bus.subscriber_phone}: {message.sid}"
            print(msg, flush=True)
            sys.stdout.flush()
            return True
            
        except Exception as e:
            msg = f"❌ SMS Error for bus {bus.bus_number}: {str(e)}"
            print(msg, flush=True)
            sys.stdout.flush()
            # Fallback: Print to console
            print(f"\n{'='*50}", flush=True)
            print(f"📍 OFFLINE TRACKING - Bus {bus.bus_number}", flush=True)
            print(f"Location: {location.latitude}, {location.longitude}", flush=True)
            print(f"Speed: {location.speed_kmh} km/h", flush=True)
            print(f"View: https://maps.google.com/?q={location.latitude},{location.longitude}", flush=True)
            print(f"{'='*50}\n", flush=True)
            sys.stdout.flush()
            return False
    
    def run(self):
        """Background thread that sends SMS every 10 seconds"""
        import sys
        self.running = True
        print(f"🔄 SMS Tracker started for bus ID {self.bus_id}", flush=True)
        sys.stdout.flush()
        
        while self.running:
            try:
                # Get bus and latest location
                bus = Bus.objects.get(id=self.bus_id)
                latest_location = bus.get_current_location()
                
                if latest_location:
                    print(f"📤 Attempting to send SMS for bus {bus.bus_number}...", flush=True)
                    sys.stdout.flush()
                    # Send SMS with location
                    success = self.send_location_sms(bus, latest_location)
                    if success:
                        print(f"✅ SMS sent successfully at {timezone.now()}", flush=True)
                    else:
                        print(f"❌ SMS failed at {timezone.now()}", flush=True)
                    sys.stdout.flush()
                else:
                    print(f"⚠️ No GPS location for bus {bus.bus_number}", flush=True)
                    sys.stdout.flush()
                
                # Wait for interval (default 10 seconds)
                interval = getattr(settings, 'SMS_TRACKING_INTERVAL', 10)
                print(f"⏳ Waiting {interval} seconds before next SMS...", flush=True)
                sys.stdout.flush()
                time.sleep(interval)
                
            except Bus.DoesNotExist:
                print(f"❌ Bus {self.bus_id} not found, stopping SMS tracker", flush=True)
                sys.stdout.flush()
                break
            except Exception as e:
                print(f"❌ SMS Tracker error: {str(e)}", flush=True)
                sys.stdout.flush()
                import traceback
                traceback.print_exc()
                time.sleep(5)  # Wait a bit before retrying
        
        print(f"🛑 SMS Tracker stopped for bus ID {self.bus_id}", flush=True)
        sys.stdout.flush()
    
    def start(self):
        """Start the background SMS tracking thread"""
        if not self.running:
            self.thread = threading.Thread(target=self.run, daemon=True)
            self.thread.start()
            return True
        return False
    
    def stop(self):
        """Stop the background SMS tracking thread"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)


def start_sms_tracking(bus_id):
    """
    Start SMS tracking for a bus when driver goes offline
    Only one SMS tracker can run per bus at a time
    """
    global active_sms_threads
    
    # Check if already tracking
    if bus_id in active_sms_threads:
        tracker = active_sms_threads[bus_id]
        if tracker.running:
            print(f"ℹ️ SMS tracking already active for bus {bus_id}")
            return False
    
    # Create and start new tracker
    tracker = SMSTracker(bus_id)
    active_sms_threads[bus_id] = tracker
    tracker.start()
    print(f"✅ Started SMS tracking for bus {bus_id}")
    return True


def stop_sms_tracking(bus_id):
    """
    Stop SMS tracking for a bus when driver comes back online
    """
    global active_sms_threads
    
    if bus_id in active_sms_threads:
        tracker = active_sms_threads[bus_id]
        tracker.stop()
        del active_sms_threads[bus_id]
        print(f"✅ Stopped SMS tracking for bus {bus_id}")
        return True
    
    return False


def is_sms_tracking_active(bus_id):
    """Check if SMS tracking is currently active for a bus"""
    global active_sms_threads
    
    if bus_id in active_sms_threads:
        return active_sms_threads[bus_id].running
    
    return False
