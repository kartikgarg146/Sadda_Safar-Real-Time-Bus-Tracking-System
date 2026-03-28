# 📱 SMS Tracking Feature - SaddaSafar

## Overview
When a bus driver goes **offline** (stops sending GPS updates), the system automatically sends **SMS location updates** every 10 seconds to registered phone numbers using Twilio API.

## 🚀 Setup Instructions

### 1. Install Twilio SDK
```bash
pip install twilio
```

### 2. Get Twilio Credentials
1. Sign up at [Twilio](https://www.twilio.com/)
2. Get a Twilio phone number (with SMS capabilities)
3. Find your **Account SID** and **Auth Token** from the Twilio Console

### 3. Configure Settings
Edit `saddasafar/settings.py` and replace the placeholder values:

```python
# Twilio Settings
TWILIO_ACCOUNT_SID = 'ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'  # Your Account SID
TWILIO_AUTH_TOKEN = 'your_auth_token_here'                  # Your Auth Token
TWILIO_PHONE_NUMBER = '+1234567890'                         # Your Twilio number
SMS_TRACKING_INTERVAL = 10  # Send SMS every 10 seconds
```

### 4. Set Subscriber Phone Number
Configure which phone number should receive SMS for the demo bus:

```bash
python manage.py set_subscriber_phone --phone +919876543210
```

**Note**: Use international format with country code (e.g., +91 for India, +1 for USA)

## 🔄 How It Works

### Automatic SMS Tracking
1. **Driver Online** → GPS updates sent normally, no SMS
2. **Driver Goes Offline** (>60 seconds without GPS update) → SMS tracking starts automatically
3. **SMS Sent Every 10 Seconds** with:
   - Bus number
   - Current GPS coordinates
   - Speed
   - Google Maps link
   - "Driver OFFLINE - Auto tracking" message
4. **Driver Comes Back Online** → SMS tracking stops automatically

### Manual Monitoring
Check for offline drivers and start SMS tracking manually:

```bash
python manage.py check_offline_drivers
```

### Example SMS Message
```
🚌 Bus PB00-DEMO-001 Location Update
📍 30.210833, 74.945556
⚡ Speed: 0.0 km/h
🗺️ View: https://maps.google.com/?q=30.210833,74.945556
⏰ Driver OFFLINE - Auto tracking
```

## 📊 SMS Tracking Status

### Check if SMS Tracking is Active
```python
from core import sms_service

# Check if bus 1 is being tracked via SMS
is_active = sms_service.is_sms_tracking_active(bus_id=1)
```

### Start SMS Tracking Manually
```python
from core import sms_service

# Start SMS tracking for bus 1
sms_service.start_sms_tracking(bus_id=1)
```

### Stop SMS Tracking Manually
```python
from core import sms_service

# Stop SMS tracking for bus 1
sms_service.stop_sms_tracking(bus_id=1)
```

## 🎯 Use Cases

1. **Driver Phone Dies** → Passengers still get location updates via SMS
2. **Network Issues** → SMS works even when data is poor
3. **Emergency Tracking** → Last known location sent every 10 seconds
4. **Rural Areas** → SMS more reliable than internet in remote areas

## ⚙️ Configuration Options

### Change SMS Interval
Edit `settings.py`:
```python
SMS_TRACKING_INTERVAL = 5  # Send SMS every 5 seconds instead of 10
```

### Customize SMS Message
Edit `core/sms_service.py` in the `send_location_sms` method to customize message format.

## 🔧 Troubleshooting

### SMS Not Sending
1. **Check Twilio credentials** are correct in `settings.py`
2. **Verify subscriber phone** is set: `python manage.py set_subscriber_phone --phone +919876543210`
3. **Check Twilio balance** (trial accounts have limited credits)
4. **Verify phone number format** (must include country code like +91)

### Check Console Logs
```
✅ SMS sent to +919876543210: SM1234567890abcdef
🔴 Bus PB00-DEMO-001 - Driver OFFLINE, started SMS tracking
🟢 Bus PB00-DEMO-001 - Driver ONLINE, stopped SMS tracking
```

### Common Errors
- `⚠️ Twilio not installed` → Run `pip install twilio`
- `⚠️ Twilio not configured` → Update settings.py with real credentials
- `⚠️ No subscriber phone` → Run `set_subscriber_phone` command

## 📱 Testing

### Simulate Driver Going Offline
1. Start the server: `python manage.py runserver`
2. Open driver view: http://localhost:8000/driver/track/1/
3. **Don't** click "Start Tracking" (or stop it after starting)
4. Wait 60 seconds
5. Run: `python manage.py check_offline_drivers`
6. SMS should start sending every 10 seconds

### Simulate Driver Coming Back Online
1. While SMS is sending, open driver view
2. Click "Start Tracking"
3. SMS should stop automatically

## 💰 Cost Considerations

- **Twilio Trial**: Free credits for testing
- **SMS Cost**: ~$0.0075 per SMS (varies by country)
- **10 second interval** = 6 SMS per minute = 360 SMS per hour
- **Per hour cost**: ~$2.70 if driver offline continuously

**Recommendation**: Use 30-60 second intervals in production to reduce costs.

## 🔐 Security

- Twilio credentials should be in **environment variables** in production
- Use `.env` file and `python-decouple` package
- Never commit credentials to Git

## 📝 Future Enhancements

- [ ] Multiple subscriber phone numbers per bus
- [ ] SMS opt-in/opt-out system
- [ ] Daily SMS limit to prevent excessive costs
- [ ] WhatsApp integration (cheaper alternative)
- [ ] Email fallback when SMS fails
