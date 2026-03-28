from django.db import models
from django.utils import timezone
from datetime import timedelta


class Bus(models.Model):
    """Model representing a bus in the Punjab transport system"""
    BUS_TYPES = [
        ('ORDINARY', 'Ordinary'),
        ('EXPRESS', 'Express'),
        ('DELUXE', 'Deluxe'),
        ('AC', 'AC Coach'),
    ]
    
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('INACTIVE', 'Inactive'),
        ('MAINTENANCE', 'Under Maintenance'),
        ('DELAYED', 'Delayed'),
    ]
    
    bus_number = models.CharField(max_length=20, unique=True, help_text="Unique bus registration number")
    bus_type = models.CharField(max_length=20, choices=BUS_TYPES, default='ORDINARY')
    route = models.ForeignKey('Route', on_delete=models.SET_NULL, related_name='buses', null=True, blank=True)
    driver_name = models.CharField(max_length=100)
    driver_phone = models.CharField(max_length=15)
    subscriber_phone = models.CharField(max_length=15, blank=True, help_text="Phone number to receive SMS when driver offline")
    capacity = models.IntegerField(default=40)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE')
    is_demo = models.BooleanField(default=False, help_text="Toy bus for demonstration")
    driver_active = models.BooleanField(default=False, help_text="Whether driver is actively tracking location")
    last_activity = models.DateTimeField(null=True, blank=True, help_text="Last time driver sent location update")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Buses"
        ordering = ['bus_number']
    
    def __str__(self):
        if self.route:
            return f"{self.bus_number} - {self.route.name}"
        return f"{self.bus_number} - No Route"
    
    def get_current_location(self):
        """Get the most recent GPS location"""
        latest_log = self.gps_logs.order_by('-timestamp').first()
        return latest_log if latest_log else None
    
    def is_driver_online(self):
        """Check if driver is actively tracking (sent GPS update within last 2 minutes)"""
        latest_log = self.get_current_location()
        if not latest_log:
            return False
        # Consider offline if no GPS update in 120 seconds (2 minutes) - increased from 60s
        time_diff = (timezone.now() - latest_log.timestamp).total_seconds()
        return time_diff < 120
    
    def get_delay_minutes(self):
        """Calculate delay in minutes based on schedule"""
        current_location = self.get_current_location()
        if not current_location:
            return 0
        
        # Find the nearest scheduled stop
        current_time = timezone.now().time()
        scheduled_stops = self.route.stops.all().order_by('stop_order')
        
        for stop in scheduled_stops:
            if stop.scheduled_arrival_time >= current_time:
                # Calculate delay
                actual_time = current_location.timestamp.time()
                scheduled_time = stop.scheduled_arrival_time
                
                # Convert to minutes
                actual_minutes = actual_time.hour * 60 + actual_time.minute
                scheduled_minutes = scheduled_time.hour * 60 + scheduled_time.minute
                
                return max(0, actual_minutes - scheduled_minutes)
        
        return 0


class Route(models.Model):
    """Model representing a bus route"""
    ROUTE_TYPES = [
        ('CIRCULAR', 'Circular'),
        ('ONE_WAY', 'One Way'),
        ('ROUND_TRIP', 'Round Trip'),
    ]
    
    name = models.CharField(max_length=200, help_text="Route name/description")
    route_number = models.CharField(max_length=20, unique=True)
    route_type = models.CharField(max_length=20, choices=ROUTE_TYPES, default='ROUND_TRIP')
    start_city = models.CharField(max_length=100, default='', blank=True, help_text="Starting city")
    end_city = models.CharField(max_length=100, default='', blank=True, help_text="Ending city")
    start_location = models.CharField(max_length=200)
    end_location = models.CharField(max_length=200)
    distance_km = models.DecimalField(max_digits=6, decimal_places=2)
    estimated_duration_minutes = models.IntegerField()
    average_speed_kmh = models.DecimalField(max_digits=5, decimal_places=2, default=40.0)
    trips_per_day = models.IntegerField(default=1, help_text="Number of round trips per day")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['route_number']
    
    def __str__(self):
        return f"{self.route_number}: {self.start_location} to {self.end_location}"


class RouteStop(models.Model):
    """Model representing stops along a route with schedule"""
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='stops')
    stop_name = models.CharField(max_length=200)
    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)
    stop_order = models.IntegerField(help_text="Order of stop in the route")
    scheduled_arrival_time = models.TimeField()
    scheduled_departure_time = models.TimeField()
    is_major_stop = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['route', 'stop_order']
        unique_together = ['route', 'stop_order']
    
    def __str__(self):
        return f"{self.route.route_number} - {self.stop_name} (Stop {self.stop_order})"


class GPSLog(models.Model):
    """Model for storing GPS coordinates from driver's device"""
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='gps_logs')
    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)
    altitude = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    speed_kmh = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    accuracy_meters = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    timestamp = models.DateTimeField(default=timezone.now)
    is_synced = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['bus', '-timestamp']),
            models.Index(fields=['timestamp']),
        ]
    
    def __str__(self):
        return f"{self.bus.bus_number} - {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"
    
    def get_coordinates(self):
        """Return coordinates as tuple"""
        return (float(self.latitude), float(self.longitude))


class BusSchedule(models.Model):
    """Model for daily bus schedules"""
    DAY_CHOICES = [
        ('MONDAY', 'Monday'),
        ('TUESDAY', 'Tuesday'),
        ('WEDNESDAY', 'Wednesday'),
        ('THURSDAY', 'Thursday'),
        ('FRIDAY', 'Friday'),
        ('SATURDAY', 'Saturday'),
        ('SUNDAY', 'Sunday'),
    ]
    
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='schedules')
    day_of_week = models.CharField(max_length=20, choices=DAY_CHOICES)
    trip_number = models.IntegerField(help_text="Trip number for the day (1, 2, 3, etc.)")
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['day_of_week', 'start_time']
        unique_together = ['bus', 'day_of_week', 'trip_number']
    
    def __str__(self):
        return f"{self.bus.bus_number} - {self.day_of_week} Trip {self.trip_number}"


class CrowdSourcedLocation(models.Model):
    """Model for crowd-sourced location data from passengers"""
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='crowd_locations')
    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)
    speed_kmh = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    direction = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True, help_text="Bearing in degrees")
    accuracy_meters = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    mobile_tower_id = models.CharField(max_length=50, null=True, blank=True)
    network_type = models.CharField(max_length=20, null=True, blank=True)
    device_id = models.CharField(max_length=100, help_text="Anonymized device identifier")
    is_inside_bus = models.BooleanField(default=False)
    confidence_score = models.DecimalField(max_digits=3, decimal_places=2, default=0.5, help_text="Confidence 0-1")
    timestamp = models.DateTimeField(default=timezone.now)
    is_synced = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['bus', '-timestamp']),
            models.Index(fields=['is_inside_bus', '-timestamp']),
        ]
    
    def __str__(self):
        return f"{self.bus.bus_number} - Crowd Data - {self.timestamp.strftime('%H:%M:%S')}"


class SimulatedBusTrip(models.Model):
    """Model for simulating realistic bus trips with complete lifecycle"""
    bus = models.OneToOneField(Bus, on_delete=models.CASCADE, related_name='simulated_trip')
    
    # Trip timing
    trip_started_at = models.DateTimeField(null=True, blank=True)
    trip_completed_at = models.DateTimeField(null=True, blank=True)
    scheduled_departure = models.DateTimeField(null=True, blank=True)
    
    # Current position
    current_latitude = models.DecimalField(max_digits=10, decimal_places=7, default=0)
    current_longitude = models.DecimalField(max_digits=10, decimal_places=7, default=0)
    current_speed_kmh = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    direction = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    
    # Trip progress
    current_stop_index = models.IntegerField(default=0)
    at_stop = models.BooleanField(default=True)
    stop_arrival_time = models.DateTimeField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    last_update = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-trip_started_at']
    
    def __str__(self):
        status = "Active" if self.is_active else "Completed"
        return f"{self.bus.bus_number} - {status}"


class PassengerCount(models.Model):
    """Model for tracking passenger count on buses"""
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='passenger_counts')
    timestamp = models.DateTimeField(auto_now_add=True)
    count = models.IntegerField(default=0, help_text="Current passenger count on bus")
    boarding = models.IntegerField(default=0, help_text="Passengers boarded at this stop")
    alighting = models.IntegerField(default=0, help_text="Passengers alighted at this stop")
    stop = models.ForeignKey(RouteStop, on_delete=models.SET_NULL, null=True, blank=True)
    location_latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    location_longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['bus', '-timestamp']),
        ]
    
    def __str__(self):
        return f"{self.bus.bus_number} - {self.count} passengers at {self.timestamp.strftime('%H:%M')}"


class Earning(models.Model):
    """Model for tracking daily earnings per bus"""
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='earnings')
    date = models.DateField()
    total_passengers = models.IntegerField(default=0, help_text="Total passengers for the day")
    total_revenue = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Total revenue collected")
    fare_collected = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Actual fare collected")
    trip_count = models.IntegerField(default=0, help_text="Number of trips completed")
    average_fare = models.DecimalField(max_digits=6, decimal_places=2, default=0, help_text="Average fare per passenger")
    fuel_cost = models.DecimalField(max_digits=8, decimal_places=2, default=0, null=True, blank=True)
    maintenance_cost = models.DecimalField(max_digits=8, decimal_places=2, default=0, null=True, blank=True)
    net_earning = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Net earning after costs")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date']
        unique_together = ['bus', 'date']
        indexes = [
            models.Index(fields=['bus', '-date']),
        ]
    
    def __str__(self):
        return f"{self.bus.bus_number} - {self.date} - ₹{self.total_revenue}"
    
    def calculate_net_earning(self):
        """Calculate net earning after deducting costs"""
        total_cost = (self.fuel_cost or 0) + (self.maintenance_cost or 0)
        self.net_earning = self.total_revenue - total_cost
        return self.net_earning


class DelayLog(models.Model):
    """Model for logging and predicting delays"""
    DELAY_REASONS = [
        ('TRAFFIC', 'Traffic Congestion'),
        ('BREAKDOWN', 'Vehicle Breakdown'),
        ('WEATHER', 'Bad Weather'),
        ('ACCIDENT', 'Accident'),
        ('ROAD_WORK', 'Road Construction'),
        ('PASSENGER_LOAD', 'Passenger Loading Delay'),
        ('OTHER', 'Other'),
    ]
    
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='delay_logs')
    timestamp = models.DateTimeField(auto_now_add=True)
    expected_arrival = models.DateTimeField(help_text="Scheduled arrival time")
    actual_arrival = models.DateTimeField(null=True, blank=True, help_text="Actual arrival time")
    delay_minutes = models.IntegerField(default=0, help_text="Delay in minutes (negative = early)")
    stop = models.ForeignKey(RouteStop, on_delete=models.CASCADE)
    reason = models.CharField(max_length=20, choices=DELAY_REASONS, default='OTHER')
    traffic_density = models.FloatField(null=True, blank=True, help_text="Traffic density 0-1 scale")
    average_speed = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    predicted_delay = models.IntegerField(default=0, help_text="AI-predicted delay in minutes")
    is_predicted = models.BooleanField(default=True, help_text="True if predicted, False if actual")
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['bus', '-timestamp']),
            models.Index(fields=['stop', '-timestamp']),
        ]
    
    def __str__(self):
        status = "Predicted" if self.is_predicted else "Actual"
        return f"{self.bus.bus_number} - {status} delay: {self.delay_minutes}min at {self.stop.stop_name}"


class Alert(models.Model):
    """Model for real-time alerts and notifications"""
    ALERT_TYPES = [
        ('DELAY', 'Delay'),
        ('ARRIVAL', 'Arrival'),
        ('DEPARTURE', 'Departure'),
        ('EMERGENCY', 'Emergency'),
        ('ROUTE_CHANGE', 'Route Change'),
        ('BREAKDOWN', 'Breakdown'),
        ('TRAFFIC', 'Traffic Alert'),
        ('INFO', 'Information'),
    ]
    
    PRIORITY_LEVELS = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical'),
    ]
    
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='alerts')
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    priority = models.CharField(max_length=10, choices=PRIORITY_LEVELS, default='MEDIUM')
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True, help_text="Active alerts shown in real-time")
    stop = models.ForeignKey(RouteStop, on_delete=models.SET_NULL, null=True, blank=True)
    delay_minutes = models.IntegerField(null=True, blank=True)
    location_latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    location_longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True, help_text="Alert expiry time")
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['bus', '-timestamp']),
            models.Index(fields=['is_active', '-timestamp']),
        ]
    
    def __str__(self):
        return f"{self.bus.bus_number} - {self.get_alert_type_display()} - {self.timestamp.strftime('%H:%M')}"
    
    def is_expired(self):
        """Check if alert has expired"""
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False

