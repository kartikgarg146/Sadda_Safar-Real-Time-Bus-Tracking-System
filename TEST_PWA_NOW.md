# 🎉 PWA CROWD TRACKING - READY TO TEST!

## ✅ What's Installed:

### Core Files:
- ✅ `crowd-tracker.js` - Main tracking engine (450+ lines)
- ✅ `sw.js` - Service worker for offline support
- ✅ `manifest.json` - PWA configuration
- ✅ `crowd_track.html` - User interface
- ✅ `icon.svg` - Scalable bus icon

### Backend APIs:
- ✅ `/crowd-track/` - Main page
- ✅ `/api/crowd-location/` - Single location upload
- ✅ `/api/crowd-location/bulk/` - Bulk sync
- ✅ `/api/match-route/` - Route matching

---

## 🚀 HOW TO TEST RIGHT NOW

### Step 1: Start Server (if not running)
```bash
cd "c:\Users\91772\Desktop\My Work and Projects\SIH25\SaddaSafar\saddasafar"
python manage.py runserver
```

### Step 2: Open in Browser
```
http://localhost:8000/crowd-track/
```

### Step 3: Test on Your Phone (Best Experience!)

#### Method 1 - Same WiFi Network:
1. Find your computer's IP address:
   ```cmd
   ipconfig
   ```
   Look for "IPv4 Address" (e.g., 192.168.1.100)

2. On phone browser, go to:
   ```
   http://YOUR_IP:8000/crowd-track/
   ```
   Example: `http://192.168.1.100:8000/crowd-track/`

#### Method 2 - USB Debugging (Android):
1. Enable USB debugging on phone
2. Connect USB cable
3. Chrome → chrome://inspect → Port forwarding
4. Add 8000 → localhost:8000
5. On phone: `http://localhost:8000/crowd-track/`

---

## 📱 Installation & Features

### Install as PWA:
1. Open page in browser
2. Look for "Install App" banner (or browser menu)
3. Tap "Install" / "Add to Home Screen"
4. Icon appears on home screen like native app!

### Test Features:

#### 1. Basic Tracking ✅
```
1. Click "Start Tracking"
2. Allow location permission
3. Watch stats update:
   - Speed
   - Update count
   - Accuracy
```

#### 2. Bus Detection ✅
```
Automatically detects when you're in a bus:
- Speed > 15 km/h
- Consistent movement > 2 minutes
- Status changes to "Detected in bus"
```

#### 3. Offline Mode ✅
```
1. Start tracking
2. Turn off WiFi/mobile data
3. Move around
4. Watch "Queued" count increase
5. Turn internet back on
6. Data syncs automatically!
```

#### 4. Route Matching ✅
```
When near a bus route:
- Automatically matches to route
- Shows route name
- Identifies bus ID
```

---

## 🧪 Testing Without Moving

### Simulate GPS in Browser:
```
1. Press F12 (DevTools)
2. Click ⋮ menu → More tools → Sensors
3. Location: Select custom
4. Enter coordinates near a route:
   - Lat: 30.9010
   - Lng: 75.8573
5. Check "Override geolocation"
```

### Test Speed Detection:
```javascript
// In browser console (F12 → Console):
crowdTracker.lastPosition = {
    latitude: 30.9010,
    longitude: 75.8573,
    speed: 30,  // 30 km/h
    detectedInBus: true
};
```

---

## 📊 Check Data Collection

### View Crowd Data in Database:
```bash
python manage.py shell

from core.models import GPSLog, Bus

# Check crowd tracking logs
crowd_logs = GPSLog.objects.filter(source='crowd')
print(f"Total crowd logs: {crowd_logs.count()}")

# View recent logs
for log in crowd_logs.order_by('-timestamp')[:5]:
    print(f"{log.bus.bus_number}: {log.latitude}, {log.longitude} @ {log.speed} km/h")
```

---

## 🎨 What You'll See

### Main Interface:
```
┌─────────────────────────────┐
│  🚌 Crowd Tracking         │
│  Help track buses          │
├─────────────────────────────┤
│  📱 Install App (banner)   │
├─────────────────────────────┤
│  ● Not Tracking            │
│                             │
│  ┌──────┐  ┌──────┐       │
│  │ 0    │  │ 0    │       │
│  │ Speed│  │Update│       │
│  └──────┘  └──────┘       │
│  ┌──────┐  ┌──────┐       │
│  │ -    │  │ 0    │       │
│  │ Accur│  │Queue │       │
│  └──────┘  └──────┘       │
│                             │
│  [Start Tracking]          │
├─────────────────────────────┤
│  📍 Current Status          │
│  🚌 Not detected           │
│  🗺️ No route matched       │
│  ⚡ Online                 │
├─────────────────────────────┤
│  📊 Activity Log           │
│  Waiting to start...       │
└─────────────────────────────┘
```

### When Tracking:
```
● Tracking Active (green pulse)

┌──────┐  
│ 35   │  ← Speed in km/h
│ Speed│
└──────┘

[Stop Tracking] ← Button changes
```

---

## 🔥 Cool Features to Try

### 1. Offline Queue
Walk around with internet off → Watch queue count → Go online → See sync!

### 2. Live Stats
Real-time speed, accuracy, update count

### 3. Activity Log
Scrollable history of all events

### 4. Auto Bus Detection
No manual button - it knows when you're in a bus!

### 5. Install to Home
Works like native app

---

## 🐛 Quick Fixes

### "Location not working"
- Check browser location permission
- Try HTTPS or localhost only
- Enable high accuracy in phone settings

### "Install not showing"
- Use Chrome/Edge/Safari (not Firefox)
- Must be localhost or HTTPS
- Check manifest.json loaded (F12 → Application tab)

### "Nothing happens when tracking"
- Check console (F12) for errors
- Verify service worker registered (F12 → Application → Service Workers)
- Try hard refresh (Ctrl+Shift+R)

---

## 🎯 Expected Behavior

### Desktop Testing:
```
1. Start tracking → ● Active
2. Speed stays 0 (not moving)
3. Accuracy shows GPS precision
4. Update count increments
5. "Not in bus" (speed < 15 km/h)
```

### Mobile Testing (Walking):
```
1. Start tracking
2. Speed: 3-5 km/h
3. "Not in bus" (too slow)
4. Location updates every 5s
```

### Mobile Testing (In Bus):
```
1. Start tracking
2. Speed: 20-60 km/h
3. After 2 min: "Detected in bus" ✅
4. If near route: "Route matched" ✅
5. Data sent to server every 5s
```

---

## 📞 Test URLs

### Main App:
```
http://localhost:8000/crowd-track/
```

### API Test (Postman/curl):
```bash
# Send location
curl -X POST http://localhost:8000/api/crowd-location/ \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 30.9010,
    "longitude": 75.8573,
    "speed": 35,
    "heading": 180,
    "accuracy": 10,
    "detected_in_bus": true,
    "route_id": 1
  }'
```

---

## 🎉 SUCCESS CRITERIA

Your PWA is working if you see:

✅ Page loads with dark theme
✅ "Start Tracking" button works
✅ Browser asks for location permission
✅ Stats update in real-time
✅ Activity log shows events
✅ Service worker registered (F12 → Application)
✅ Can install to home screen
✅ Works offline (queues data)

---

## 🚀 NEXT: Test It Now!

1. **Open**: `http://localhost:8000/crowd-track/`
2. **Click**: Start Tracking
3. **Allow**: Location permission
4. **Watch**: Stats update live!

**IT'S READY! GO TEST IT! 🎉**

---

Read full documentation: `CROWD_TRACKING_PWA.md`
