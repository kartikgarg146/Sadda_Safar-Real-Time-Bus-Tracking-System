# Live Tracking System - Testing Guide

## 🚀 Complete Data Flow

```
Simulation Script (30s intervals)
    ↓
Creates GPSLog in Database
    ↓
API fetches latest GPS location
    ↓
Calculates: progress, direction, distances
    ↓
Returns JSON with all tracking data
    ↓
UI fetches every 5 seconds
    ↓
Updates: map marker, heat map, info panel
    ↓
User sees live bus movement
```

## ✅ Verification Steps

### 1. Verify Simulation is Running

The simulation should be running in a terminal and showing updates every 30 seconds:

```bash
cd "c:\Users\91772\Desktop\My Work and Projects\SIH25\SaddaSafar\saddasafar"
python manage.py simulate_buses --interval 30
```

**Expected Output:**
```
🚌 PB001-A: Ludhiana → Chandigarh (0.2% | 25.6 km/h | 38.7 km to next)
🚌 PB002-A: Amritsar → Jalandhar (0.3% | 20.3 km/h | 19.1 km to next)
...
```

### 2. Check GPS Logs in Database

Run this to verify data is being saved:

```bash
python check_gps.py
```

**Expected Output:**
```
Total GPS logs (last 10 min): 253
Latest 10 GPS logs:
  PB001-A: 30.8743, 75.9063
    Speed: 22.63 km/h, Time: 17:37:54
```

### 3. Test API Endpoint

Run this to verify API returns enhanced data:

```bash
python test_api.py
```

**Expected Output:**
```
✅ progress: 0.0
✅ current_stop: 0
✅ direction: 122.21
✅ distance_covered: 0.0
✅ distance_remaining: 105.0
```

### 4. Test Live Tracking in Browser

1. **Start Django Server** (if not running):
   ```bash
   python manage.py runserver
   ```

2. **Open Live Tracking Page**:
   - URL: http://localhost:8000/live-track/2/
   - (Bus ID 2 = PB001-A: Ludhiana → Chandigarh)

3. **Open Browser Developer Console** (F12):
   - You should see logs every 5 seconds:
   ```
   🗺️ Initializing map for bus: PB001-A
   🚍 Fetching bus location...
   📍 Server response: {success: true, data: {...}}
   ```

4. **Verify UI Updates**:
   - ✅ Bus marker appears on map (gradient circle with pulse animation)
   - ✅ Marker moves when new data arrives
   - ✅ Heat map progress bar advances
   - ✅ Info panel updates: speed, direction, ETA
   - ✅ Next stop name and distance update
   - ✅ Distance covered/remaining update

## 🔍 What to Look For

### Map Display
- [ ] Leaflet map loads correctly
- [ ] All route stops appear as blue markers
- [ ] Route line connects all stops
- [ ] Bus marker is large, animated, and visible

### Bus Marker
- [ ] 50×50px gradient circle (blue/purple)
- [ ] White border and shadow
- [ ] Pulse animation (scaling 1.0 to 1.1)
- [ ] Click marker → popup shows bus #, speed, time

### Heat Map
- [ ] All stops listed vertically
- [ ] Progress bar moves with bus
- [ ] Completed stops show ✓
- [ ] Current segment highlighted
- [ ] Upcoming stops greyed out

### Info Panel
- [ ] Current speed updates every 5s
- [ ] Direction/bearing shown (0-360°)
- [ ] Next stop name correct
- [ ] ETA calculated and shown
- [ ] Distance covered increases
- [ ] Distance remaining decreases

### Console Logs (F12)
Every 5 seconds you should see:
```
🚍 Fetching bus location...
📍 Server response: {success: true, data: {...}}
📊 Progress: 0.2%, Stop: 0, Direction: 122.21°
🎯 Next stop: Khanna (40.6 km)
🕐 ETA: 107.5 minutes
📏 Distance: 0.2 km covered, 104.8 km remaining
🗺️ Updating heat map progress...
```

## 🚌 Available Test Buses

| Bus ID | Bus Number | Route | Total Stops |
|--------|-----------|-------|-------------|
| 2 | PB001-A | Ludhiana → Chandigarh | 4 |
| 3 | PB001-B | Ludhiana → Chandigarh | 4 |
| 4 | PB001-C | Ludhiana → Chandigarh | 4 |
| 5 | PB002-A | Amritsar → Jalandhar | 4 |
| 6 | PB002-B | Amritsar → Jalandhar | 4 |
| 7 | PB002-C | Amritsar → Jalandhar | 4 |

**Test different buses:**
- http://localhost:8000/live-track/2/ (Ludhiana → Chandigarh)
- http://localhost:8000/live-track/5/ (Amritsar → Jalandhar)
- http://localhost:8000/live-track/8/ (Patiala → Bathinda)

## 🐛 Troubleshooting

### Bus marker not appearing
- **Check console** for JavaScript errors
- **Verify API** returns location data: http://localhost:8000/api/bus/2/location/
- **Check simulation** is running and creating GPS logs

### UI not updating
- **Check browser console** for network errors
- **Verify** fetchBusLocation is being called every 5 seconds
- **Check** API response time (should be < 1 second)

### Wrong progress/direction
- **Verify** GPS logs have realistic coordinates
- **Check** route has correct stop coordinates
- **Ensure** simulation is moving buses along route

### Animation not working
- **Check** CSS is loaded (view page source)
- **Verify** pulse keyframe animation is defined
- **Try** different browser (Chrome/Edge recommended)

## 📊 Performance Metrics

- **Simulation Update**: Every 30 seconds
- **UI Refresh**: Every 5 seconds
- **API Response Time**: < 500ms
- **GPS Logs Created**: ~23 per 30s (one per bus)
- **Database Size**: ~1 log per bus per 30s = 2,880 logs/day per bus

## 🎯 Success Criteria

✅ **Complete success if:**
1. Simulation creates GPS logs every 30s
2. API returns all enhanced fields
3. UI updates every 5s automatically
4. Bus marker moves on map
5. Heat map shows progress
6. Info panel shows live data
7. No JavaScript errors in console
8. Page responsive on mobile

## 🔗 Quick Links

- Route Search: http://localhost:8000/search/
- Live Tracking (PB001-A): http://localhost:8000/live-track/2/
- API Test: http://localhost:8000/api/bus/2/location/
- Admin Panel: http://localhost:8000/admin/

## 📝 Notes

- Simulation must be running for live tracking to work
- Each bus updates independently every 30 seconds
- UI polls API every 5 seconds regardless of simulation
- Browser must support ES6 features (Chrome 60+, Firefox 54+, Edge 79+)
- Mobile devices may have slower refresh due to network latency
