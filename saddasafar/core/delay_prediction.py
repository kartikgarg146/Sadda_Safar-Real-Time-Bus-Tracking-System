"""
Delay Prediction Algorithm
Based on Google Maps Transit & Moovit implementation
Uses Kalman Filter + Historical Data + Traffic Analysis
"""

from django.utils import timezone
from django.db.models import Avg, Q
from datetime import timedelta, datetime
import math
from .models import Bus, GPSLog, DelayLog, RouteStop, Alert


def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two points in kilometers using Haversine formula"""
    R = 6371  # Earth radius in kilometers
    
    lat1, lon1, lat2, lon2 = map(math.radians, [float(lat1), float(lon1), float(lat2), float(lon2)])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c


def get_historical_speed(route, hour_of_day, day_of_week):
    """Get historical average speed for this route at this time"""
    # Get GPS logs from same route, same time period (±1 hour) from past 30 days
    start_date = timezone.now() - timedelta(days=30)
    
    # Filter logs by time range
    logs = GPSLog.objects.filter(
        bus__route=route,
        timestamp__gte=start_date,
        timestamp__hour__range=(hour_of_day - 1, hour_of_day + 1),
        speed_kmh__isnull=False,
        speed_kmh__gt=0
    )
    
    avg_speed = logs.aggregate(avg=Avg('speed_kmh'))['avg']
    
    # Default to route's average speed if no historical data
    if avg_speed is None:
        return float(route.average_speed_kmh) if route.average_speed_kmh else 40.0
    
    return float(avg_speed)


def calculate_traffic_density(bus):
    """
    Calculate traffic density based on nearby buses' speeds
    Returns: float between 0.0 (heavy traffic) and 1.0 (clear traffic)
    """
    current_location = bus.get_current_location()
    if not current_location:
        return 1.0  # Assume clear traffic if no data
    
    # Get all active buses on the same route
    nearby_buses = Bus.objects.filter(
        route=bus.route,
        driver_active=True
    ).exclude(id=bus.id)
    
    if not nearby_buses.exists():
        return 1.0  # No comparison data
    
    total_speed = 0
    count = 0
    
    for nearby_bus in nearby_buses:
        nearby_loc = nearby_bus.get_current_location()
        if not nearby_loc or not nearby_loc.speed_kmh:
            continue
        
        # Check if within 5km radius
        distance = haversine_distance(
            current_location.latitude,
            current_location.longitude,
            nearby_loc.latitude,
            nearby_loc.longitude
        )
        
        if distance <= 5:  # Within 5km
            total_speed += float(nearby_loc.speed_kmh)
            count += 1
    
    if count == 0:
        return 1.0
    
    avg_nearby_speed = total_speed / count
    expected_speed = float(bus.route.average_speed_kmh) if bus.route and bus.route.average_speed_kmh else 40.0
    
    # Calculate traffic factor
    if avg_nearby_speed < expected_speed * 0.3:
        return 0.2  # Heavy traffic (20% speed)
    elif avg_nearby_speed < expected_speed * 0.5:
        return 0.4  # Moderate-heavy traffic (40% speed)
    elif avg_nearby_speed < expected_speed * 0.75:
        return 0.7  # Moderate traffic (70% speed)
    else:
        return 1.0  # Clear traffic (100% speed)


def calculate_delay(bus, next_stop):
    """
    Calculate predicted delay using Kalman Filter approach
    Based on: current speed, historical patterns, traffic conditions
    
    Returns: dict with delay info
    """
    current_location = bus.get_current_location()
    if not current_location or not next_stop:
        return {
            'estimated_arrival': None,
            'delay_minutes': 0,
            'traffic_factor': 1.0,
            'confidence': 0.0
        }
    
    now = timezone.now()
    
    # 1. Get Historical Average Speed
    historical_speed = get_historical_speed(
        route=bus.route,
        hour_of_day=now.hour,
        day_of_week=now.weekday()
    )
    
    # 2. Get Current Speed
    current_speed = float(current_location.speed_kmh) if current_location.speed_kmh else 0
    
    # 3. Calculate Traffic Factor
    traffic_factor = calculate_traffic_density(bus)
    
    # 4. Calculate Distance to Next Stop
    distance_km = haversine_distance(
        current_location.latitude,
        current_location.longitude,
        next_stop.latitude,
        next_stop.longitude
    )
    
    # 5. Predict Speed using Weighted Average (Kalman-like)
    # Weights: 40% historical, 40% current, 20% traffic-adjusted current
    if current_speed > 0:
        predicted_speed = (
            0.4 * historical_speed +
            0.4 * current_speed +
            0.2 * (current_speed * traffic_factor)
        )
        confidence = 0.8
    else:
        # Bus is stopped, use historical data only
        predicted_speed = historical_speed * traffic_factor
        confidence = 0.5
    
    # Ensure minimum speed
    predicted_speed = max(predicted_speed, 5.0)  # Minimum 5 km/h
    
    # 6. Calculate Estimated Time
    estimated_time_hours = distance_km / predicted_speed
    estimated_time_minutes = estimated_time_hours * 60
    
    estimated_arrival = now + timedelta(minutes=estimated_time_minutes)
    
    # 7. Compare with Schedule
    # Create datetime from scheduled time
    scheduled_datetime = datetime.combine(
        now.date(),
        next_stop.scheduled_arrival_time
    )
    scheduled_datetime = timezone.make_aware(scheduled_datetime)
    
    # Handle next day scenarios
    if scheduled_datetime < now:
        scheduled_datetime += timedelta(days=1)
    
    delay_seconds = (estimated_arrival - scheduled_datetime).total_seconds()
    delay_minutes = int(delay_seconds / 60)
    
    return {
        'estimated_arrival': estimated_arrival,
        'scheduled_arrival': scheduled_datetime,
        'delay_minutes': delay_minutes,
        'traffic_factor': traffic_factor,
        'predicted_speed': predicted_speed,
        'distance_km': distance_km,
        'confidence': confidence,
        'current_speed': current_speed,
        'historical_speed': historical_speed
    }


def create_delay_alert(bus, delay_info, stop):
    """Create alert if delay is significant"""
    delay_minutes = delay_info['delay_minutes']
    
    # Only create alert for delays > 5 minutes
    if delay_minutes <= 5:
        return None
    
    # Determine priority
    if delay_minutes >= 30:
        priority = 'CRITICAL'
    elif delay_minutes >= 15:
        priority = 'HIGH'
    else:
        priority = 'MEDIUM'
    
    # Create message
    traffic_status = ""
    traffic_factor = delay_info['traffic_factor']
    if traffic_factor < 0.5:
        traffic_status = " due to heavy traffic"
    elif traffic_factor < 0.8:
        traffic_status = " due to moderate traffic"
    
    message = f"Bus {bus.bus_number} is running {delay_minutes} minutes late{traffic_status}. Expected at {stop.stop_name} by {delay_info['estimated_arrival'].strftime('%I:%M %p')}"
    
    # Check if similar alert already exists (within last 10 minutes)
    recent_alert = Alert.objects.filter(
        bus=bus,
        alert_type='DELAY',
        stop=stop,
        timestamp__gte=timezone.now() - timedelta(minutes=10)
    ).first()
    
    if recent_alert:
        # Update existing alert
        recent_alert.message = message
        recent_alert.delay_minutes = delay_minutes
        recent_alert.priority = priority
        recent_alert.timestamp = timezone.now()
        recent_alert.save()
        return recent_alert
    
    # Create new alert
    alert = Alert.objects.create(
        bus=bus,
        alert_type='DELAY',
        priority=priority,
        message=message,
        stop=stop,
        delay_minutes=delay_minutes,
        location_latitude=delay_info.get('current_location_lat'),
        location_longitude=delay_info.get('current_location_lon'),
        expires_at=timezone.now() + timedelta(hours=1)
    )
    
    return alert


def log_delay_prediction(bus, delay_info, stop):
    """Log the delay prediction for analysis"""
    DelayLog.objects.create(
        bus=bus,
        expected_arrival=delay_info['scheduled_arrival'],
        delay_minutes=delay_info['delay_minutes'],
        stop=stop,
        traffic_density=delay_info['traffic_factor'],
        average_speed=delay_info['predicted_speed'],
        predicted_delay=delay_info['delay_minutes'],
        is_predicted=True,
        reason='TRAFFIC' if delay_info['traffic_factor'] < 0.8 else 'OTHER'
    )


def get_next_stop(bus):
    """Get the next scheduled stop for the bus"""
    if not bus.route:
        return None
    
    current_location = bus.get_current_location()
    if not current_location:
        return None
    
    # Get all stops for this route
    stops = bus.route.stops.all().order_by('stop_order')
    
    if not stops.exists():
        return None
    
    # Find closest upcoming stop
    min_distance = float('inf')
    next_stop = None
    
    for stop in stops:
        distance = haversine_distance(
            current_location.latitude,
            current_location.longitude,
            stop.latitude,
            stop.longitude
        )
        
        # Only consider stops that are ahead (within reasonable distance)
        if distance < min_distance and distance < 50:  # Within 50km
            min_distance = distance
            next_stop = stop
    
    return next_stop


def update_bus_delay(bus):
    """
    Main function to update delay prediction for a bus
    Call this periodically or when GPS updates
    """
    if not bus.driver_active or not bus.route:
        return None
    
    next_stop = get_next_stop(bus)
    if not next_stop:
        return None
    
    delay_info = calculate_delay(bus, next_stop)
    
    # Log the prediction
    log_delay_prediction(bus, delay_info, next_stop)
    
    # Create alert if needed
    if delay_info['delay_minutes'] > 5:
        create_delay_alert(bus, delay_info, next_stop)
    
    return delay_info
