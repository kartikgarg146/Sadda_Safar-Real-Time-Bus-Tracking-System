"""
Driver Dashboard Utilities
Functions to calculate metrics for driver dashboard
"""

from django.utils import timezone
from django.db.models import Sum, Avg, Count, Q
from datetime import timedelta, date
from .models import Bus, PassengerCount, Earning, DelayLog, Alert, GPSLog
from .delay_prediction import update_bus_delay, get_next_stop


def get_today_passenger_count(bus):
    """Get total passengers for today"""
    today = timezone.now().date()
    
    count = PassengerCount.objects.filter(
        bus=bus,
        timestamp__date=today
    ).aggregate(
        total=Sum('boarding')
    )['total']
    
    return count or 0


def get_current_passenger_count(bus):
    """Get current passengers on bus"""
    latest = PassengerCount.objects.filter(bus=bus).order_by('-timestamp').first()
    return latest.count if latest else 0


def get_today_earnings(bus):
    """Get today's earnings"""
    today = timezone.now().date()
    
    earning = Earning.objects.filter(
        bus=bus,
        date=today
    ).first()
    
    if earning:
        return {
            'total_revenue': float(earning.total_revenue),
            'total_passengers': earning.total_passengers,
            'trip_count': earning.trip_count,
            'average_fare': float(earning.average_fare),
            'net_earning': float(earning.net_earning)
        }
    
    return {
        'total_revenue': 0,
        'total_passengers': 0,
        'trip_count': 0,
        'average_fare': 0,
        'net_earning': 0
    }


def get_current_delay(bus):
    """Get current delay in minutes"""
    delay_info = update_bus_delay(bus)
    
    if delay_info:
        return {
            'delay_minutes': delay_info['delay_minutes'],
            'traffic_factor': delay_info['traffic_factor'],
            'next_stop': get_next_stop(bus),
            'estimated_arrival': delay_info['estimated_arrival'],
            'confidence': delay_info['confidence']
        }
    
    return {
        'delay_minutes': 0,
        'traffic_factor': 1.0,
        'next_stop': None,
        'estimated_arrival': None,
        'confidence': 0.0
    }


def get_active_alerts(bus, limit=5):
    """Get active alerts for the bus"""
    alerts = Alert.objects.filter(
        bus=bus,
        is_active=True
    ).order_by('-priority', '-timestamp')[:limit]
    
    return alerts


def get_performance_metrics(bus):
    """Get performance metrics for the week"""
    week_ago = timezone.now() - timedelta(days=7)
    
    # On-time percentage
    delay_logs = DelayLog.objects.filter(
        bus=bus,
        timestamp__gte=week_ago,
        is_predicted=False  # Actual delays only
    )
    
    total_arrivals = delay_logs.count()
    on_time_arrivals = delay_logs.filter(delay_minutes__lte=5).count()
    
    on_time_percentage = (on_time_arrivals / total_arrivals * 100) if total_arrivals > 0 else 100
    
    # Average speed
    avg_speed = GPSLog.objects.filter(
        bus=bus,
        timestamp__gte=week_ago,
        speed_kmh__gt=0
    ).aggregate(avg=Avg('speed_kmh'))['avg']
    
    avg_speed = float(avg_speed) if avg_speed else 0
    
    # Weekly earnings
    week_start = timezone.now().date() - timedelta(days=7)
    weekly_earnings = Earning.objects.filter(
        bus=bus,
        date__gte=week_start
    ).aggregate(
        total=Sum('total_revenue'),
        passengers=Sum('total_passengers')
    )
    
    return {
        'on_time_percentage': round(on_time_percentage, 1),
        'average_speed': round(avg_speed, 1),
        'weekly_earnings': float(weekly_earnings['total'] or 0),
        'weekly_passengers': weekly_earnings['passengers'] or 0
    }


def get_dashboard_data(bus):
    """Get all dashboard data for a bus"""
    today_earnings = get_today_earnings(bus)
    delay_info = get_current_delay(bus)
    performance = get_performance_metrics(bus)
    
    return {
        'bus': bus,
        'today': {
            'passengers': get_today_passenger_count(bus),
            'current_passengers': get_current_passenger_count(bus),
            'earnings': today_earnings['total_revenue'],
            'trips': today_earnings['trip_count'],
            'net_earning': today_earnings['net_earning']
        },
        'delay': {
            'minutes': delay_info['delay_minutes'],
            'traffic_status': get_traffic_status(delay_info['traffic_factor']),
            'next_stop': delay_info['next_stop'],
            'eta': delay_info['estimated_arrival']
        },
        'performance': performance,
        'alerts': get_active_alerts(bus)
    }


def get_traffic_status(traffic_factor):
    """Convert traffic factor to readable status"""
    if traffic_factor >= 0.9:
        return 'Clear'
    elif traffic_factor >= 0.7:
        return 'Light'
    elif traffic_factor >= 0.5:
        return 'Moderate'
    elif traffic_factor >= 0.3:
        return 'Heavy'
    else:
        return 'Very Heavy'


def update_passenger_count(bus, boarding=0, alighting=0, stop=None):
    """Update passenger count when passengers board/alight"""
    current = get_current_passenger_count(bus)
    new_count = max(0, current + boarding - alighting)
    
    # Create new count record
    location = bus.get_current_location()
    
    PassengerCount.objects.create(
        bus=bus,
        count=new_count,
        boarding=boarding,
        alighting=alighting,
        stop=stop,
        location_latitude=location.latitude if location else None,
        location_longitude=location.longitude if location else None
    )
    
    # Update today's earnings
    update_daily_earnings(bus, boarding)
    
    return new_count


def update_daily_earnings(bus, passengers_added, fare_per_passenger=50):
    """Update daily earnings when passengers board"""
    today = timezone.now().date()
    
    earning, created = Earning.objects.get_or_create(
        bus=bus,
        date=today,
        defaults={
            'total_passengers': 0,
            'total_revenue': 0,
            'trip_count': 0,
            'average_fare': fare_per_passenger
        }
    )
    
    earning.total_passengers += passengers_added
    earning.total_revenue += passengers_added * fare_per_passenger
    earning.fare_collected = earning.total_revenue
    
    if earning.total_passengers > 0:
        earning.average_fare = earning.total_revenue / earning.total_passengers
    
    earning.calculate_net_earning()
    earning.save()
    
    return earning


def get_weekly_earnings_chart(bus):
    """Get weekly earnings data for chart"""
    week_start = timezone.now().date() - timedelta(days=7)
    
    earnings = Earning.objects.filter(
        bus=bus,
        date__gte=week_start
    ).order_by('date')
    
    data = []
    for earning in earnings:
        data.append({
            'date': earning.date.strftime('%a'),  # Mon, Tue, etc.
            'revenue': float(earning.total_revenue),
            'passengers': earning.total_passengers
        })
    
    return data


def create_arrival_alert(bus, stop):
    """Create arrival alert when bus reaches a stop"""
    message = f"Bus {bus.bus_number} has arrived at {stop.stop_name}"
    
    Alert.objects.create(
        bus=bus,
        alert_type='ARRIVAL',
        priority='MEDIUM',
        message=message,
        stop=stop,
        expires_at=timezone.now() + timedelta(minutes=30)
    )


def create_departure_alert(bus, stop):
    """Create departure alert when bus leaves a stop"""
    message = f"Bus {bus.bus_number} departed from {stop.stop_name} at {timezone.now().strftime('%I:%M %p')}"
    
    Alert.objects.create(
        bus=bus,
        alert_type='DEPARTURE',
        priority='LOW',
        message=message,
        stop=stop,
        expires_at=timezone.now() + timedelta(hours=1)
    )


def get_passenger_alerts(route=None, limit=10):
    """Get recent alerts for passengers (all buses or specific route)"""
    query = Alert.objects.filter(is_active=True)
    
    if route:
        query = query.filter(bus__route=route)
    
    alerts = query.order_by('-timestamp')[:limit]
    
    result = []
    for alert in alerts:
        result.append({
            'bus_number': alert.bus.bus_number,
            'type': alert.get_alert_type_display(),
            'message': alert.message,
            'time': alert.timestamp,
            'priority': alert.priority,
            'stop': alert.stop.stop_name if alert.stop else None,
            'delay_minutes': alert.delay_minutes
        })
    
    return result
