# On-Demand SMS Location Request System

## Overview
The new SMS system is **user-requested** instead of automatic monitoring. Passengers can request bus location via SMS by clicking a button in the tracking interface.

## How It Works

### For Passengers:
1. Open the live tracking page for any bus
2. See the "📱 Request Location via SMS" button in the status panel
3. Click to send current bus location to configured phone number
4. Receive SMS with:
   - GPS coordinates
   - Current speed
   - Google Maps link
   - Driver status (online/offline)

### Driver Status Handling:

#### When Driver is Online (Tracking Active):
- ✅ SMS shows **"Driver ONLINE - Live tracking"**
- Location is real-time current position
- Speed and coordinates are up-to-date

#### When Driver is Offline (No Internet):
- ⚠️ SMS shows **"Last known location (X min ago)"**
- Location is the most recent GPS data in database
- Shows how old the location is
- Still provides Google Maps link

#### When Driver has Stopped Tracking:
- 🔴 SMS shows **"Last known location (X min ago)"**
- Uses last coordinate before tracking was stopped
- Passenger knows it's not real-time

## Key Features

✅ **User-Controlled**: No automatic SMS spam  
✅ **Cost-Effective**: Only sends when requested  
✅ **Smart Status**: Shows driver online/offline state  
✅ **Timestamp Aware**: Tells user how old the location is  
✅ **10-Second Cooldown**: Prevents SMS spam/abuse  
✅ **Error Handling**: Graceful fallback if SMS fails  
✅ **No Background Process**: No need for start_sms_monitor.bat

## Configuration

### 1. Set Subscriber Phone in Django Admin
```
Bus → Edit → Subscriber Phone: +1234567890
```

### 2. Configure Twilio in settings.py
```python
TWILIO_ACCOUNT_SID = 'your_account_sid'
TWILIO_AUTH_TOKEN = 'your_auth_token'
TWILIO_PHONE_NUMBER = '+1234567890'
```

### 3. Disable Old Automatic SMS Monitor

**Delete or don't run:**
- `start_sms_monitor.bat`
- `check_offline_drivers.py` (no longer needed)

The new system has **no background processes** - it only sends SMS when the user clicks the button.

## API Endpoint

```
POST /api/bus/<bus_id>/request-location-sms/
```

**Response (Success):**
```json
{
  "success": true,
  "message": "Location sent via SMS to +1234567890",
  "sms_id": "SM...",
  "status": "online",
  "location": {
    "latitude": 30.7333,
    "longitude": 76.7794,
    "speed": 45.5,
    "timestamp": "2025-12-09T14:30:00Z"
  }
}
```

**Response (Error):**
```json
{
  "success": false,
  "error": "No subscriber phone configured for this bus"
}
```

## Benefits Over Old System

| Feature | Old System (Automatic) | New System (On-Demand) |
|---------|----------------------|----------------------|
| Sends SMS | Every 10 seconds when offline | Only when requested |
| Twilio Cost | High (many SMS) | Low (minimal SMS) |
| User Control | None | Full control |
| Background Process | Required | Not needed |
| Reliability | Can fail silently | User sees status |
| Battery Impact | High (constant monitoring) | None |
| Daily Limit Issue | Hits 50 SMS quickly | Rarely hits limit |

## Testing

1. **Test Online Status:**
   - Start driver tracking
   - Open passenger view
   - Click "Request Location via SMS"
   - Should receive SMS with "Driver ONLINE"

2. **Test Offline Status:**
   - Stop driver tracking or turn off internet
   - Wait 2+ minutes
   - Click "Request Location via SMS"
   - Should receive SMS with "Last known location"

3. **Test No GPS Data:**
   - Use a bus with no GPS history
   - Click button
   - Should show error: "No GPS data available"

4. **Test Cooldown:**
   - Click button
   - Try clicking again immediately
   - Button should be disabled for 10 seconds

## Troubleshooting

### "SMS service not configured"
→ Add Twilio credentials to `settings.py`

### "No subscriber phone configured"
→ Set phone number in Django admin for the bus

### "No GPS data available"
→ Driver needs to start tracking at least once

### "Failed to send SMS: [Twilio error]"
→ Check Twilio account balance/status
→ Verify phone number format (+country code)

## Migration from Old System

1. ✅ Stop running `start_sms_monitor.bat`
2. ✅ The new button is already in `live_track.html`
3. ✅ The new API endpoint is already in `urls.py`
4. ✅ The new view function is already in `views.py`
5. ✅ No database changes needed
6. ✅ Test with a bus that has subscriber phone set

## Summary

**Old way:** Automatic background monitoring → Unreliable, expensive, battery drain  
**New way:** User clicks button → Reliable, cheap, user-friendly

The system is now **simpler, cheaper, and more reliable**! 🎉
