# Bus Operations Simulation System

## Overview
This system continuously simulates real-time bus operations including passenger activity, earnings, and alerts. Data is saved to the database and displayed live on the driver dashboard.

## Features

### Simulated Activities
- **Passenger Boarding/Alighting**: Random passengers (0-12) board and alight at stops
- **Earnings Calculation**: Automatically calculates revenue (₹50 per passenger)
- **Alerts Generation**: Creates arrival, departure, and delay notifications
- **Stop Events**: Associates activity with actual route stops

### Simulation Modes

#### 1. Quick Start (Default)
```bash
start_simulation.bat
```
- Simulates all active buses
- 10-second interval between cycles
- Continuous operation

#### 2. Custom Settings
```bash
start_simulation_custom.bat
```
Interactive menu with options:
- All buses (10s interval) - Standard mode
- All buses (5s interval) - Fast mode for demos
- Demo bus only - Test with DEMO-001
- Custom - Set your own interval and bus IDs

#### 3. Command Line
```bash
cd saddasafar
python manage.py simulate_bus_operations
```

**Options:**
- `--interval SECONDS` : Time between cycles (default: 10)
- `--buses IDS` : Comma-separated bus IDs (default: all active)

**Examples:**
```bash
# Fast simulation (5 second intervals)
python manage.py simulate_bus_operations --interval 5

# Specific buses only
python manage.py simulate_bus_operations --buses 283,284,285

# Single bus with fast updates
python manage.py simulate_bus_operations --interval 3 --buses 283
```

## How It Works

### Data Flow
1. **Management Command** runs in background
   - Queries active buses from database
   - Every 10 seconds (configurable):
     - 50% chance of stop event (passengers board/alight)
     - 50% chance of transit (no activity)
     - 10% chance of delay alert
     - 20% chance of arrival alert
     - 15% chance of departure alert

2. **Database Updates**
   - `PassengerCount` records created/updated
   - `Earning` records calculated and saved
   - `Alert` records generated for notifications

3. **Dashboard Display**
   - Auto-refreshes every 5 seconds
   - Fetches latest data from database via API
   - Shows animated updates for changed values

### Simulation Logic

**Stop Event (50% probability):**
```
Boarding: Random 0-12 passengers
Alighting: Random 0-min(current_passengers, 15)
Location: Random stop from bus route
```

**In Transit (50% probability):**
```
No passenger changes
Bus continues with current count
```

**Alerts:**
- **Arrival** (20% at stops): "Bus X arrived at Stop Y"
- **Departure** (15% at stops): "Bus X departed from Stop Y"
- **Delay** (10% anytime): "Bus X delayed N minutes due to [reason]"

## Usage

### Starting the Simulation

**Option 1: Double-click batch file**
```
start_simulation.bat
```

**Option 2: Custom settings**
```
start_simulation_custom.bat
```
Follow the interactive menu.

**Option 3: Terminal**
```powershell
cd saddasafar
python manage.py simulate_bus_operations
```

### Viewing Live Data

1. **Start Simulation** (one of the methods above)
2. **Open Dashboard**: http://localhost:8000/driver/dashboard/283/
3. **Watch Live Updates**: Data refreshes every 5 seconds

### Stopping the Simulation

Press `Ctrl+C` in the terminal window

## Output Example

```
============================================
🚌 BUS SIMULATION SERVICE STARTED
============================================
⏱️  Simulation interval: 10 seconds
🔄 Press Ctrl+C to stop

[Cycle 1] 15:30:45
🚌 Simulating 3 buses...
  🚍 DEMO-001: +5 boarded, -2 alighted → 35 passengers at Chandigarh
    📍 Alert: Arrived at Chandigarh
  🚌 PB-002: In transit (28 passengers)
  🚍 PB-003: +8 boarded, -5 alighted → 31 passengers at Ludhiana
    🚀 Alert: Departed from Ludhiana
✅ Cycle 1 complete

[Cycle 2] 15:30:55
🚌 Simulating 3 buses...
  ⚪ DEMO-001: No activity this cycle
  🚍 PB-002: +3 boarded, -4 alighted → 27 passengers at Patiala
  🚌 PB-003: In transit (31 passengers)
    ⏰ Alert: 12min delay - heavy traffic
✅ Cycle 2 complete
```

## Dashboard Features

### Real-time Metrics
- **Total Passengers Today**: Cumulative count
- **Current Passengers**: On bus right now
- **Today's Earnings**: Total revenue (₹50/passenger)
- **Trips Completed**: Number of runs
- **Current Delay**: Minutes behind schedule

### Performance Analytics
- On-time percentage
- Average speed
- Weekly earnings chart
- Weekly passenger count

### Live Alerts
- Delay notifications
- Arrival announcements
- Departure updates
- Traffic warnings

### Bus Selector
- Dropdown to switch between buses
- Shows bus number and route
- Live indicator

## Database Tables

### PassengerCount
```python
- bus: ForeignKey
- count: IntegerField (current total)
- boarding: IntegerField (this stop)
- alighting: IntegerField (this stop)
- stop: ForeignKey (optional)
- timestamp: DateTimeField
```

### Earning
```python
- bus: ForeignKey
- date: DateField
- total_passengers: IntegerField
- total_revenue: DecimalField
- trip_count: IntegerField
- average_fare: DecimalField (₹50)
```

### Alert
```python
- bus: ForeignKey
- alert_type: CharField (DELAY/ARRIVAL/DEPARTURE)
- priority: CharField (LOW/MEDIUM/HIGH/CRITICAL)
- message: TextField
- stop: ForeignKey (optional)
- expires_at: DateTimeField
```

## Tips

1. **For Demos**: Use 5-second interval for faster action
   ```bash
   python manage.py simulate_bus_operations --interval 5
   ```

2. **For Testing**: Simulate single bus
   ```bash
   python manage.py simulate_bus_operations --buses 283
   ```

3. **For Production**: Use default 10-second interval
   ```bash
   start_simulation.bat
   ```

4. **Run in Background**: Use separate terminal window
   - Keep simulation running continuously
   - Access dashboard in browser
   - Data updates automatically

## Troubleshooting

**No buses simulating:**
- Check that buses have `status='ACTIVE'`
- Verify bus IDs if using `--buses` option

**No data updating:**
- Ensure simulation command is running
- Check terminal for error messages
- Verify database connection

**Dashboard not refreshing:**
- Check browser console for errors
- Ensure Django server is running
- Clear browser cache

## Architecture

```
┌─────────────────────┐
│ Management Command  │
│  (Background Loop)  │
└──────────┬──────────┘
           │
           │ Every 10s
           ▼
┌─────────────────────┐
│   Simulate Data     │
│ - Passengers        │
│ - Earnings          │
│ - Alerts            │
└──────────┬──────────┘
           │
           │ Save
           ▼
┌─────────────────────┐
│     Database        │
│  (PostgreSQL/SQLite)│
└──────────┬──────────┘
           │
           │ Query (API)
           ▼
┌─────────────────────┐
│  Django REST API    │
│  /api/dashboard/    │
└──────────┬──────────┘
           │
           │ Fetch (Every 5s)
           ▼
┌─────────────────────┐
│  Driver Dashboard   │
│   (Web Browser)     │
└─────────────────────┘
```

## Next Steps

1. Start the simulation service
2. Open multiple browser tabs with different buses
3. Watch real-time updates across all dashboards
4. Monitor terminal for simulation activity logs

Enjoy your live bus operations dashboard! 🚌✨
