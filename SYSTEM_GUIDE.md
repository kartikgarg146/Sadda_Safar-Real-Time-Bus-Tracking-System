# SaddaSafar - Real-Time Bus Tracking System 🚌

## Complete Punjab Bus Tracking with Crowd-Sourced Data

### 🌟 Features Implemented

1. **Route Search Page** (`/search/`)
   - Select departure and destination cities
   - Choose travel date
   - Popular routes quick selection
   - Swap cities button

2. **Bus Listing with Timings** (`/search-results/`)
   - Shows all available buses for selected route
   - Departure and arrival times
   - Bus type (Ordinary, Express, Deluxe, AC)
   - Distance, duration, speed, fare
   - Filter by bus type

3. **Live Tracking with Heat Map** (`/live-track/{bus_id}/`)
   - Real-time map with bus location
   - Linear heat map showing route progress
   - All stops with arrival times
   - Moving bus pointer on route
   - Real-time statistics (speed, direction, ETA)

4. **Crowd-Sourced Location (Inside Bus Feature)**
   - Detect if user is inside moving bus (speed > 15 km/h)
   - Cluster multiple phones to verify location
   - Upload location data from passengers
   - Average locations for higher accuracy
   - Confidence scoring system

5. **Realistic Bus Simulation**
   - 8 routes across Punjab (23 buses total)
   - Automatic movement simulation every 30 seconds
   - Realistic speed variations
   - Slowdown near stops
   - Direction and bearing calculations

### 📁 Key Files Created

1. **Templates**:
   - `core/templates/core/route_search.html` - Search page
   - `core/templates/core/search_results.html` - Bus listing
   - `core/templates/core/live_track.html` - Live tracking with heat map

2. **Models** (in `core/models.py`):
   - `Route` - Enhanced with `start_city`, `end_city`, `average_speed_kmh`
   - `CrowdSourcedLocation` - Passenger location data with clustering
   - `SimulatedBusTrip` - Realistic bus movement simulation

3. **Views** (in `core/views.py`):
   - `route_search()` - Route search page
   - `search_results()` - Display available buses
   - `live_track()` - Live tracking page
   - `crowd_location_update()` - API for crowd-sourced data

4. **Management Commands**:
   - `create_routes.py` - Create 8 sample Punjab routes
   - `simulate_buses.py` - Simulate realistic bus movement

### 🚀 Usage

#### 1. Create Sample Routes
```bash
python manage.py create_routes
```
This creates:
- 8 realistic Punjab bus routes
- 23 buses across different types
- All stops with coordinates and timings

#### 2. Start Bus Simulation
```bash
python manage.py simulate_buses --interval 30
```
This runs in real-time:
- Updates every 30 seconds
- Simulates 23 buses moving along routes
- Creates GPS logs automatically
- Shows progress in console

#### 3. Access the System

**Route Search**: http://localhost:8000/search/
- Enter "Ludhiana" → "Chandigarh"
- Select today's date
- Click "Search Buses"

**View Live Tracking**:
- From search results, click "Track Live Location"
- Or directly: http://localhost:8000/live-track/1/

**Test Crowd-Sourced Tracking**:
- On live tracking page, click "Yes, I'm Inside"
- Browser will request location permission
- Your location contributes to bus tracking

### 🗺️ Available Routes

1. **PB-001**: Ludhiana → Chandigarh (EXPRESS) - 105 km
2. **PB-002**: Amritsar → Jalandhar (AC) - 85 km
3. **PB-003**: Patiala → Bathinda (DELUXE) - 145 km
4. **PB-004**: Mohali → Ludhiana (ORDINARY) - 95 km
5. **PB-005**: Jalandhar → Amritsar (EXPRESS) - 85 km
6. **PB-006**: Chandigarh → Pathankot (AC) - 230 km
7. **PB-007**: Bathinda → Ludhiana (DELUXE) - 165 km
8. **PB-008**: Patiala → Chandigarh (EXPRESS) - 65 km

### 🧮 Crowd-Sourced Algorithm

**Detection Logic**:
```
if speed > 15 km/h AND sustained movement > 2 minutes:
    user_status = "inside_bus"
    confidence = 0.7
    
    # Check for nearby passengers (clustering)
    if other passengers within 50 meters:
        confidence += 0.1 (max 0.95)
    
    # High confidence = update bus location
    if confidence > 0.7 AND multiple users:
        average all locations → create GPS log
```

**Offline Prediction** (Coming Soon):
- Use Kalman Filter for prediction
- Calculate: `distance = speed × time`
- Predict next position when offline
- Sync when internet returns

### 📊 API Endpoints

- **GET** `/search/` - Route search page
- **GET** `/search-results/?from_city=X&to_city=Y&travel_date=YYYY-MM-DD` - Bus listing
- **GET** `/live-track/{bus_id}/` - Live tracking page
- **POST** `/api/crowd-location/` - Submit crowd-sourced location
- **GET** `/api/bus/{bus_id}/location/` - Get current bus location

### 🎯 Testing Workflow

1. **Start simulation**:
   ```bash
   python manage.py simulate_buses --interval 30
   ```

2. **Open search page**: http://localhost:8000/search/

3. **Search for route**: Ludhiana → Chandigarh

4. **View buses**: You'll see 3 buses (PB001-A, PB001-B, PB001-C)

5. **Track live**: Click on any bus to see live tracking

6. **Heat map**: Watch the bus move along the route in real-time

7. **Test crowd mode**: Click "Yes, I'm Inside" to contribute location data

### 💡 Key Innovations

1. **Realistic Movement**:
   - Uses haversine distance calculations
   - Bearing/direction calculations
   - Speed variations (traffic simulation)
   - Stop delays

2. **Crowd Clustering**:
   - Detects multiple phones in same bus
   - Averages locations for accuracy
   - Confidence scoring (0-1)
   - Filters out low-confidence data

3. **Heat Map Visualization**:
   - Linear progress indicator
   - Shows all stops
   - Highlights current location
   - ETA calculations

4. **Offline Support** (Planned):
   - Local storage of route data
   - Prediction when offline
   - Background sync when online

### 🛠️ Tech Stack

- **Backend**: Django 4.2.7
- **Database**: SQLite (with indexing for performance)
- **Frontend**: Vanilla JavaScript + Leaflet.js
- **Maps**: OpenStreetMap
- **Simulation**: Custom Python algorithm
- **Geolocation**: Browser Geolocation API

### 📈 Performance

- **Update Frequency**: Every 5 seconds (live tracking)
- **Simulation Interval**: 30 seconds (configurable)
- **GPS Accuracy**: 10 meters (simulated)
- **Crowd Accuracy**: 5-50 meters (real devices)

### 🔄 Continuous Operation

The simulation runs continuously:
- Buses complete routes
- New trips start automatically
- Realistic delays between trips
- Real-time console output

### 🎨 UI/UX Features

- **Responsive Design**: Works on mobile and desktop
- **Color-Coded Buses**: Different colors for bus types
- **Real-Time Updates**: No page refresh needed
- **Smooth Animations**: Bus marker moves smoothly
- **Clear Typography**: Easy to read on all devices

### 📝 Next Steps (Optional Enhancements)

1. **Push Notifications**: Alert when bus approaching
2. **User Authentication**: Save favorite routes
3. **Historical Data**: Show past trips
4. **Analytics Dashboard**: Route performance
5. **Driver App**: Separate app for drivers
6. **Payment Integration**: Book and pay online

---

## 🎉 System Ready!

Your complete Punjab bus tracking system is now operational with:
- ✅ 8 realistic routes
- ✅ 23 simulated buses
- ✅ Real-time tracking
- ✅ Crowd-sourced data collection
- ✅ Heat map visualization
- ✅ Search and filter functionality

**Start exploring**: http://localhost:8000/search/
