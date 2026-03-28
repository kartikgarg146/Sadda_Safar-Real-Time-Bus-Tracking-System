# 🚌 Crowd-Sourced Bus Tracking - PWA Implementation

## ✅ What's Been Created

### 1. **PWA Core Files**
- `core/static/core/js/crowd-tracker.js` - Main tracking engine
- `core/static/core/sw.js` - Service worker for offline support
- `core/static/core/manifest.json` - PWA manifest

### 2. **User Interface**
- `core/templates/core/crowd_track.html` - Crowd tracking page

### 3. **Django Backend**
- Added API endpoints for crowd tracking
- Route matching algorithm
- Bulk offline data sync

---

## 🎯 Features Implemented

### ✨ PWA Capabilities
✅ **Install to Home Screen** - Works like native app  
✅ **Offline Support** - Service worker caches data  
✅ **Background Sync** - Queues data when offline  
✅ **Geolocation API** - High-accuracy GPS tracking  
✅ **Push Notifications** - (Ready for future use)  
✅ **IndexedDB Storage** - Persistent offline queue  

### 🔍 Smart Bus Detection
✅ Speed threshold: 15-80 km/h  
✅ Consistency check: 2 minutes continuous movement  
✅ Stop pattern analysis: <3 stops/minute  
✅ Movement variance detection  

### 🗺️ Route Matching
✅ Map matching to known routes (50m tolerance)  
✅ Proximity clustering (20m radius)  
✅ Automatic bus identification  
✅ Direction-based filtering  

### 📡 Offline-First Architecture
✅ Local data queuing in IndexedDB  
✅ Automatic sync when online  
✅ Network status detection  
✅ Retry mechanism  

---

## 📱 How to Use

### Step 1: Start Django Server
```bash
cd "c:\Users\91772\Desktop\My Work and Projects\SIH25\SaddaSafar\saddasafar"
python manage.py runserver
```

### Step 2: Access Crowd Tracking Page
Open browser (mobile or desktop):
```
http://localhost:8000/crowd-track/
```

### Step 3: Install PWA (Optional but Recommended)

#### On Android (Chrome):
1. Open `http://localhost:8000/crowd-track/`
2. Tap "Install App" banner at top
3. Or: Menu (⋮) → "Install app"
4. PWA installs to home screen

#### On iOS (Safari):
1. Open `http://localhost:8000/crowd-track/`
2. Tap Share button
3. Tap "Add to Home Screen"
4. Name it "SaddaSafar"

#### On Desktop (Chrome/Edge):
1. Open `http://localhost:8000/crowd-track/`
2. Look for install icon in address bar
3. Click "Install"

### Step 4: Grant Permissions
When prompted:
- ✅ Allow Location (required for tracking)
- ✅ Allow Notifications (optional, for updates)

### Step 5: Start Tracking
1. Click "Start Tracking" button
2. Board a bus
3. App auto-detects when you're in a moving bus (>15 km/h)
4. Location is sent to server every 5 seconds
5. Works offline - syncs when connection returns

---

## 🧪 Testing

### Test Offline Mode
```bash
# In browser DevTools:
1. Open crowd tracking page
2. Press F12 → Network tab
3. Change "Online" to "Offline"
4. Walk around with tracking active
5. Check "Queued" count increases
6. Switch back to "Online"
7. Watch data sync automatically
```

### Test Bus Detection
```bash
# Simulate bus movement:
1. Start tracking
2. Open browser DevTools → Sensors
3. Set location to moving coordinates
4. Set speed to 20-40 km/h
5. Check "In Bus" status shows "Detected"
```

### Test Route Matching
```bash
# Database check:
python manage.py shell

from core.models import Route, RouteStop
routes = Route.objects.all()
for route in routes:
    print(f"{route.name}: {route.routestop_set.count()} stops")
```

---

## 🔧 Configuration

### Adjust Detection Parameters
Edit `core/static/core/js/crowd-tracker.js`:

```javascript
this.config = {
    speedThreshold: 15,      // Min speed (km/h)
    maxSpeed: 80,            // Max speed (km/h)
    consistencyDuration: 120000,  // 2 minutes
    proximityRadius: 20,     // Clustering (meters)
    mapMatchTolerance: 50,   // Route matching (meters)
    updateInterval: 5000,    // Update frequency (ms)
    minAccuracy: 50          // GPS accuracy (meters)
};
```

### Battery Optimization
- Default: Updates every 5 seconds
- Battery saver: Change to 10-15 seconds
- Accuracy: Keep `enableHighAccuracy: true`

---

## 📊 API Endpoints

### 1. Send Location Data
```javascript
POST /api/crowd-location/
{
  "latitude": 30.9010,
  "longitude": 75.8573,
  "speed": 35.5,
  "heading": 180,
  "accuracy": 10,
  "detected_in_bus": true,
  "route_id": 1
}
```

### 2. Match to Route
```javascript
POST /api/match-route/
{
  "latitude": 30.9010,
  "longitude": 75.8573,
  "tolerance": 50  // meters
}

Response:
{
  "matched": true,
  "route_id": 1,
  "route_name": "Ludhiana → Amritsar",
  "bus_id": 15,
  "distance": 23.5
}
```

### 3. Bulk Sync (Offline Data)
```javascript
POST /api/crowd-location/bulk/
{
  "locations": [
    { "latitude": 30.9010, "longitude": 75.8573, ... },
    { "latitude": 30.9020, "longitude": 75.8580, ... }
  ]
}
```

---

## 🚀 Production Deployment

### 1. HTTPS Required
PWA features (especially geolocation in background) require HTTPS:
```bash
# Using Let's Encrypt:
sudo certbot --nginx -d yourdomain.com
```

### 2. Static Files
```bash
# Collect static files:
python manage.py collectstatic

# Nginx configuration:
location /static/ {
    alias /var/www/saddasafar/static/;
    expires 30d;
}

location /sw.js {
    alias /var/www/saddasafar/static/core/sw.js;
    expires 0;
    add_header Cache-Control "no-cache, no-store, must-revalidate";
}
```

### 3. Database Index
```bash
python manage.py shell

from core.models import GPSLog
# Already has timestamp index for fast queries
```

### 4. Icons (TODO)
Create actual icons at these sizes:
- 72x72, 96x96, 128x128, 144x144, 152x152
- 192x192 (required), 512x512 (required)

Use a bus icon generator or design tool.

---

## 📈 Monitoring

### Check Crowd Data
```bash
python manage.py shell

from core.models import GPSLog

# Crowd-sourced logs
crowd_logs = GPSLog.objects.filter(source='crowd')
print(f"Crowd logs: {crowd_logs.count()}")

# By bus
for bus in Bus.objects.all():
    crowd = bus.gpslog_set.filter(source='crowd').count()
    driver = bus.gpslog_set.filter(source='driver').count()
    print(f"{bus.bus_number}: Driver={driver}, Crowd={crowd}")
```

### Track Usage
```bash
# Activity log shows:
- When tracking started/stopped
- Bus detection events
- Route matches
- Sync operations
- Offline/online transitions
```

---

## 🎨 Customization

### Change Theme Colors
Edit `core/templates/core/crowd_track.html`:
```css
<style>
    /* Dark theme */
    background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 100%);
    
    /* Accent colors */
    --primary: #00ff88;
    --secondary: #00ccff;
</style>
```

### Add Custom Notifications
```javascript
// In crowd-tracker.js
this.showNotification('Custom Event', 'Your message here');
```

---

## 🔐 Privacy & Security

### Data Collection
- ✅ Only when user explicitly starts tracking
- ✅ Only when detected in bus (>15 km/h)
- ✅ Can stop anytime
- ✅ No personal data stored

### GDPR Compliance
Add to your privacy policy:
```
"When you use crowd tracking, we collect:
- GPS coordinates (only when in bus)
- Speed and direction
- Timestamp
Data is used only for real-time bus tracking."
```

### User Control
```javascript
// Stop tracking anytime:
crowdTracker.stopTracking();

// Clear offline queue:
crowdTracker.offlineQueue = [];
```

---

## 🐛 Troubleshooting

### "Location not working"
1. Check browser permissions (chrome://settings/content/location)
2. Ensure HTTPS in production
3. Check console for errors

### "PWA not installing"
1. Must be HTTPS (or localhost)
2. Manifest.json must be valid
3. Service worker must register

### "Route not matching"
1. Check route stops exist: `RouteStop.objects.count()`
2. Verify tolerance (default 50m)
3. Check GPS accuracy

### "Offline sync not working"
1. Check IndexedDB in DevTools
2. Verify service worker active
3. Check network tab for failed requests

---

## 📚 Next Steps

### Phase 1: Testing ✅ NOW
- [ ] Test on mobile device
- [ ] Install as PWA
- [ ] Test offline mode
- [ ] Verify route matching

### Phase 2: Production Icons
- [ ] Design 192x192 bus icon
- [ ] Design 512x512 bus icon
- [ ] Generate all sizes
- [ ] Update manifest.json paths

### Phase 3: Enhanced Features
- [ ] Battery optimization mode
- [ ] Crowd density heatmap
- [ ] Contribution leaderboard
- [ ] Weekly usage stats

### Phase 4: Analytics
- [ ] Track crowd vs driver accuracy
- [ ] User engagement metrics
- [ ] Route coverage analysis

---

## 💡 Key Advantages Over Native App

| Feature | PWA | Native App |
|---------|-----|------------|
| Install | Instant from browser | App Store approval (weeks) |
| Updates | Automatic | User must update |
| Size | ~500 KB | 10-50 MB |
| Offline | ✅ Yes | ✅ Yes |
| Permissions | Same | Same |
| Cost | $0 | $99/year (iOS) + Dev accounts |
| Platforms | All at once | iOS + Android separate |

---

## 🎉 You're Ready!

Your PWA crowd tracking system is now complete with:
✅ Offline-first architecture  
✅ Smart bus detection  
✅ Route matching  
✅ Auto-sync  
✅ Push notifications (ready)  
✅ Install to home screen  

**Test URL:** http://localhost:8000/crowd-track/

---

## 📞 Support

Check logs:
```bash
# Django logs (terminal running server)

# Browser console (F12 → Console tab)

# Service worker (DevTools → Application → Service Workers)
```

**Happy Tracking! 🚌✨**
