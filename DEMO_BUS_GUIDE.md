# Demo Bus Tracking Guide

## Overview
The demo bus tracking system is configured to track a virtual bus within **Baba Farid College of Engineering and Technology**, Punjab campus. The bus follows your walking location in real-time.

## Features Implemented

### 1. **Visual Distinction**
- ✅ Demo bus has a **green color** (instead of blue for regular buses)
- ✅ Pulsing animation around the marker for easy identification
- ✅ Larger icon size (40px vs 36px)
- ✅ Yellow "D" badge to indicate demo mode
- ✅ Enhanced shadow and border styling

### 2. **Campus Route**
The demo bus route includes **7 stops** within the college campus:

1. **Main Gate** (30.2085, 74.9464) - Starting point
2. **Administrative Block** (30.2088, 74.9468)
3. **Engineering Department** (30.2092, 74.9472)
4. **Library** (30.2095, 74.9476)
5. **Sports Complex** (30.2098, 74.9480)
6. **Cafeteria** (30.2093, 74.9478)
7. **Main Gate** (30.2085, 74.9464) - End point

- **Total Distance**: ~2.5 km
- **Estimated Duration**: 30 minutes
- **Route Type**: Circular (returns to starting point)

### 3. **Real Road Routing**
- ✅ Uses **Leaflet Routing Machine** with **OSRM** backend
- ✅ Routes follow actual roads (not straight lines)
- ✅ Dijkstra algorithm for shortest path calculation
- ✅ No API key required (free OSRM service)

### 4. **Location Tracking**
- ✅ Uses browser's **Geolocation API**
- ✅ Tracks user's walking movement via phone GPS
- ✅ Updates every **2 seconds** in demo mode
- ✅ Automatically sends coordinates to server

## How to Use

### Step 1: Access the System
1. Open your browser and navigate to: `http://127.0.0.1:8000/`
2. You'll see the homepage with a map focused on Punjab

### Step 2: View Demo Bus
- The map will show **only the demo bus** (other buses are filtered out)
- Look for the **green pulsing marker** with a "D" badge
- Click on the marker to see bus details

### Step 3: Start Tracking
1. Click **"Track This Bus"** on the demo bus marker
2. You'll be redirected to the detailed tracking page
3. The page shows:
   - Real-time bus location
   - Route path following actual roads
   - All 7 campus stops marked on the map
   - Bus information panel

### Step 4: Enable Demo Mode
1. On the tracking page, click **"Start Demo Tracking"** button
2. **Grant location permissions** when prompted by your browser
3. The system will:
   - Track your phone's GPS location
   - Update the bus position to match your location
   - Send updates to the server every 2 seconds
   - Move the bus marker as you walk

### Step 5: Test by Walking
1. Walk around the campus with your phone
2. Watch the bus marker move with you on the map
3. The route will adjust to show your path on real roads
4. Stop tracking anytime by clicking **"Stop Demo Tracking"**

## Technical Details

### Database
- **Bus Number**: PB00-DEMO-001
- **Route**: Baba Farid College Campus Tour
- **Type**: Express
- **Capacity**: 40 seats
- **Flag**: `is_demo = True`

### API Endpoints
- `POST /api/update-location/` - Updates GPS coordinates
- `GET /api/bus/<id>/location/` - Fetches current bus location

### Files Modified
1. `core/static/core/js/track.js` - Demo tracking logic, routing engine
2. `core/static/core/js/main.js` - Bus marker styling on homepage
3. `core/views.py` - Filtered to show only demo buses
4. `core/management/commands/setup_demo_bus.py` - Campus route configuration

## Troubleshooting

### Location Permission Denied
- Ensure you've granted location access to your browser
- Check if location services are enabled on your device
- Try using HTTPS instead of HTTP (some browsers require it)

### Bus Not Moving
- Check if demo tracking is started (green button should say "Stop Demo Tracking")
- Verify location updates in browser console (F12)
- Ensure you're moving enough distance (GPS accuracy ~5-10 meters)

### Route Not Showing Roads
- Check internet connection (OSRM requires online access)
- Verify Leaflet Routing Machine is loaded (check browser console)
- Route will fallback to straight lines if routing service fails

## Browser Compatibility
- ✅ Chrome/Edge (Recommended)
- ✅ Firefox
- ✅ Safari (iOS - requires HTTPS)
- ❌ Older browsers without Geolocation API support

## Next Steps
To test on campus:
1. Deploy to a server with HTTPS (required for mobile location tracking)
2. Access from your phone while walking on campus
3. Grant location permissions
4. Start demo tracking and walk around

## Notes
- The demo bus is visible on both the homepage and individual tracking page
- All other buses are hidden when only demo mode is active
- The system automatically updates the database with GPS logs
- Real-time updates work best with stable internet connection
