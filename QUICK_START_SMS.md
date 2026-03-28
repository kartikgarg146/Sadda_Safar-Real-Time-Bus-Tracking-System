# 🚀 Quick Start Guide - SMS Tracking Setup

## Step-by-Step Setup

### Step 1: Install Twilio
```bash
pip install twilio
```

### Step 2: Get Twilio Account
1. Go to https://www.twilio.com/try-twilio
2. Sign up for a free trial account
3. Get a free phone number with SMS capability
4. Note down:
   - Account SID (starts with AC...)
   - Auth Token
   - Your Twilio phone number (e.g., +1234567890)

### Step 3: Configure Twilio in Settings
Open `saddasafar/settings.py` and update these lines (around line 136):

```python
# Twilio Settings for SMS tracking when driver is offline
TWILIO_ACCOUNT_SID = ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx  # Replace with your Account SID
TWILIO_AUTH_TOKEN = 'your_32_character_auth_token_here'    # Replace with your Auth Token  
TWILIO_PHONE_NUMBER = '+1234567890'                        # Replace with your Twilio number
SMS_TRACKING_INTERVAL = 10  # Send SMS every 10 seconds
```

### Step 4: Set Your Phone Number (to receive SMS)
```bash
python manage.py set_subscriber_phone --phone +919876543210
```
Replace `+919876543210` with your phone number (include country code)

### Step 5: Test SMS (Optional but Recommended)
```bash
python manage.py test_sms
```
You should receive a test SMS with bus location!

### Step 6: Start Automatic Monitoring
To automatically check for offline drivers and send SMS:

**Option A: Run manually when needed**
```bash
python manage.py check_offline_drivers
```

**Option B: Run automatically every minute (Windows)**
Create a batch file `check_drivers.bat`:
```batch
cd "C:\Users\91772\Desktop\My Work and Projects\SIH25\SaddaSafar\saddasafar"
python manage.py check_offline_drivers
timeout /t 60
goto :loop
```
Run this batch file to continuously monitor.

## 📋 Complete Workflow

### Normal Operation
1. Driver opens http://localhost:8000/driver/track/1/
2. Clicks "Start Tracking"
3. GPS updates sent every 30 seconds → **No SMS sent**

### When Driver Goes Offline
1. Driver closes app or loses connection
2. After 60 seconds of no GPS updates, driver is marked "offline"
3. Run `python manage.py check_offline_drivers`
4. System detects offline status
5. **SMS starts sending every 10 seconds** with location
6. Subscriber receives SMS with:
   - Bus number
   - GPS coordinates  
   - Speed
   - Google Maps link

### When Driver Comes Back Online
1. Driver opens app and clicks "Start Tracking"
2. GPS update sent to server
3. **SMS tracking stops automatically**

## 🧪 Testing the Feature

### Test 1: Send Test SMS
```bash
python manage.py test_sms
```
✅ You should receive 1 SMS immediately

### Test 2: Simulate Offline → SMS Tracking
1. **Don't start** the driver tracking (or stop it if running)
2. Wait 60 seconds
3. Run: `python manage.py check_offline_drivers`
4. You should see: `🔴 Bus PB00-DEMO-001 - Driver OFFLINE, started SMS tracking`
5. **SMS will arrive every 10 seconds**
6. To stop: Start driver tracking or run `Ctrl+C` on the check command

### Test 3: Automatic Stop When Online
1. While SMS is sending (from Test 2)
2. Open http://localhost:8000/driver/track/1/
3. Click "Start Tracking"
4. SMS should stop within seconds

## 📱 SMS Message Format

You'll receive SMS like this:
```
🚌 Bus PB00-DEMO-001 Location Update
📍 30.210833, 74.945556
⚡ Speed: 0.0 km/h
🗺️ View: https://maps.google.com/?q=30.210833,74.945556
⏰ Driver OFFLINE - Auto tracking
```

## ⚙️ Configuration Options

### Change SMS Frequency
Edit `settings.py`:
```python
SMS_TRACKING_INTERVAL = 30  # Send every 30 seconds instead of 10
```

### Add Multiple Phone Numbers
Currently supports 1 phone per bus. To add more subscribers, update the `subscriber_phone` field in admin or database.

## 🔍 Monitoring & Logs

### Check Current Status
```bash
python manage.py check_offline_drivers
```

### View Console Logs
When driver goes offline:
```
🔴 Bus PB00-DEMO-001 - Driver OFFLINE, started SMS tracking to +919876543210
✅ SMS sent to +919876543210: SM1234567890abcdef
```

When driver comes back online:
```
🟢 Bus PB00-DEMO-001 - Driver ONLINE, stopped SMS tracking
```

## 💰 Twilio Costs

- **Trial Account**: Free credits (~$15)
- **SMS Cost**: ~$0.0075 per SMS (India)
- **10 second interval**: 360 SMS per hour = ~$2.70/hour
- **30 second interval**: 120 SMS per hour = ~$0.90/hour

**Recommendation**: Use 30-60 second intervals to reduce costs.

## ❌ Troubleshooting

### "Twilio not installed"
```bash
pip install twilio
```

### "Twilio not configured"
Make sure you replaced the placeholder values in `settings.py` with your real Twilio credentials.

### "No subscriber phone"
```bash
python manage.py set_subscriber_phone --phone +919876543210
```

### SMS Not Received
1. Check Twilio phone number is correct (include +)
2. Check your phone number is correct (include country code)
3. Check Twilio balance (trial has limited credits)
4. Check phone number is verified (trial accounts can only send to verified numbers)

### "Unable to create record"
Your trial Twilio account can only send SMS to verified phone numbers. Either:
1. Verify your phone number in Twilio console
2. Upgrade to a paid Twilio account

## 🎯 Next Steps

1. ✅ Set up Twilio account
2. ✅ Configure credentials in settings
3. ✅ Set subscriber phone
4. ✅ Test with `python manage.py test_sms`
5. ✅ Test offline tracking with `check_offline_drivers`
6. 🚀 Deploy to production!

## 📞 Support

For issues or questions, check:
- Twilio Documentation: https://www.twilio.com/docs/sms
- Console logs for error messages
- `SMS_TRACKING_README.md` for detailed documentation
