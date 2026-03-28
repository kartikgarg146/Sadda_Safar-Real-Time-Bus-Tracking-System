from django.contrib import admin
from django.urls import path
from django.shortcuts import render, redirect
from django.utils.html import format_html
from django.db.models import Count, Q
from datetime import timedelta, time
from django.utils import timezone
from django.contrib import messages
from decimal import Decimal
import csv
import io
from .models import Bus, Route, RouteStop, GPSLog, BusSchedule


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ['route_number', 'name', 'route_type', 'start_location', 'end_location', 'distance_km', 'is_active']
    list_filter = ['route_type', 'is_active']
    search_fields = ['route_number', 'name', 'start_location', 'end_location']
    ordering = ['route_number']
    
    change_list_template = 'admin/core/route/change_list.html'
    
    def get_urls(self):
        """Add custom URL for bulk import"""
        urls = super().get_urls()
        custom_urls = [
            path('bulk-import/', self.admin_site.admin_view(self.bulk_import_view), name='route_bulk_import'),
        ]
        return custom_urls + urls
    
    def bulk_import_view(self, request):
        """Handle CSV upload for bulk route import"""
        if request.method == 'POST' and request.FILES.get('csv_file'):
            csv_file = request.FILES['csv_file']
            
            # Check file extension
            if not csv_file.name.endswith('.csv'):
                messages.error(request, '❌ File must be CSV format!')
                return redirect('..')
            
            try:
                # Read CSV
                decoded_file = csv_file.read().decode('utf-8')
                io_string = io.StringIO(decoded_file)
                reader = csv.DictReader(io_string)
                
                created_count = 0
                updated_count = 0
                error_count = 0
                errors = []
                
                for row_num, row in enumerate(reader, start=2):
                    try:
                        # Extract data
                        route_number = row.get('route_number', '').strip()
                        name = row.get('name', '').strip()
                        route_type = row.get('route_type', 'REGULAR').strip().upper()
                        start_city = row.get('start_city', '').strip()
                        end_city = row.get('end_city', '').strip()
                        start_location = row.get('start_location', '').strip()
                        end_location = row.get('end_location', '').strip()
                        distance_km = row.get('distance_km', '0').strip()
                        duration = row.get('estimated_duration_minutes', '0').strip()
                        trips_per_day = row.get('trips_per_day', '1').strip()
                        is_active = row.get('is_active', 'True').strip().lower() in ['true', 'yes', '1']
                        
                        # Validate required fields
                        if not route_number or not name:
                            errors.append(f"Row {row_num}: Missing route_number or name")
                            error_count += 1
                            continue
                        
                        # Create or update route
                        route, created = Route.objects.update_or_create(
                            route_number=route_number,
                            defaults={
                                'name': name,
                                'route_type': route_type if route_type in ['REGULAR', 'EXPRESS', 'CIRCULAR'] else 'REGULAR',
                                'start_city': start_city,
                                'end_city': end_city,
                                'start_location': start_location or start_city,
                                'end_location': end_location or end_city,
                                'distance_km': Decimal(distance_km) if distance_km else Decimal('0'),
                                'estimated_duration_minutes': int(duration) if duration else 0,
                                'trips_per_day': int(trips_per_day) if trips_per_day else 1,
                                'is_active': is_active,
                            }
                        )
                        
                        if created:
                            created_count += 1
                        else:
                            updated_count += 1
                            
                    except Exception as e:
                        errors.append(f"Row {row_num}: {str(e)}")
                        error_count += 1
                
                # Show results
                if created_count > 0:
                    messages.success(request, f'✅ Created {created_count} new routes')
                if updated_count > 0:
                    messages.warning(request, f'🔄 Updated {updated_count} existing routes')
                if error_count > 0:
                    messages.error(request, f'❌ {error_count} errors occurred:')
                    for error in errors[:10]:  # Show first 10 errors
                        messages.error(request, error)
                
                return redirect('..')
                
            except Exception as e:
                messages.error(request, f'❌ Error processing file: {str(e)}')
                return redirect('..')
        
        # Show upload form
        context = {
            'title': 'Bulk Import Routes',
            'opts': self.model._meta,
            'has_view_permission': self.has_view_permission(request),
        }
        return render(request, 'admin/core/route/bulk_import.html', context)


@admin.register(Bus)
class BusAdmin(admin.ModelAdmin):
    list_display = ['bus_number', 'bus_type', 'route', 'driver_name', 'status', 'is_demo', 'updated_at']
    list_filter = ['bus_type', 'status', 'is_demo']
    search_fields = ['bus_number', 'driver_name', 'driver_phone']
    ordering = ['bus_number']
    readonly_fields = ['created_at', 'updated_at']
    
    change_list_template = 'admin/core/bus/change_list.html'
    
    def get_urls(self):
        """Add custom URL for bulk import"""
        urls = super().get_urls()
        custom_urls = [
            path('bulk-import/', self.admin_site.admin_view(self.bulk_import_view), name='bus_bulk_import'),
        ]
        return custom_urls + urls
    
    def bulk_import_view(self, request):
        """Handle CSV upload for bulk bus import"""
        if request.method == 'POST' and request.FILES.get('csv_file'):
            csv_file = request.FILES['csv_file']
            
            if not csv_file.name.endswith('.csv'):
                messages.error(request, '❌ File must be CSV format!')
                return redirect('..')
            
            try:
                decoded_file = csv_file.read().decode('utf-8')
                io_string = io.StringIO(decoded_file)
                reader = csv.DictReader(io_string)
                
                created_count = 0
                updated_count = 0
                error_count = 0
                errors = []
                
                for row_num, row in enumerate(reader, start=2):
                    try:
                        bus_number = row.get('bus_number', '').strip()
                        bus_type = row.get('bus_type', 'ORDINARY').strip().upper()
                        route_number = row.get('route_number', '').strip()
                        driver_name = row.get('driver_name', '').strip()
                        driver_phone = row.get('driver_phone', '').strip()
                        capacity = row.get('capacity', '40').strip()
                        status = row.get('status', 'ACTIVE').strip().upper()
                        is_demo = row.get('is_demo', 'False').strip().lower() in ['true', 'yes', '1']
                        
                        if not bus_number:
                            errors.append(f"Row {row_num}: Missing bus_number")
                            error_count += 1
                            continue
                        
                        # Get route if specified
                        route = None
                        if route_number:
                            try:
                                route = Route.objects.get(route_number=route_number)
                            except Route.DoesNotExist:
                                errors.append(f"Row {row_num}: Route {route_number} not found")
                                error_count += 1
                                continue
                        
                        # Create or update bus
                        bus, created = Bus.objects.update_or_create(
                            bus_number=bus_number,
                            defaults={
                                'bus_type': bus_type if bus_type in ['ORDINARY', 'EXPRESS', 'DELUXE', 'AC'] else 'ORDINARY',
                                'route': route,
                                'driver_name': driver_name or f'Driver {bus_number}',
                                'driver_phone': driver_phone or '0000000000',
                                'capacity': int(capacity) if capacity else 40,
                                'status': status if status in ['ACTIVE', 'INACTIVE', 'MAINTENANCE', 'DELAYED'] else 'ACTIVE',
                                'is_demo': is_demo,
                            }
                        )
                        
                        if created:
                            created_count += 1
                        else:
                            updated_count += 1
                            
                    except Exception as e:
                        errors.append(f"Row {row_num}: {str(e)}")
                        error_count += 1
                
                if created_count > 0:
                    messages.success(request, f'✅ Created {created_count} new buses')
                if updated_count > 0:
                    messages.warning(request, f'🔄 Updated {updated_count} existing buses')
                if error_count > 0:
                    messages.error(request, f'❌ {error_count} errors occurred')
                    for error in errors[:10]:
                        messages.error(request, error)
                
                return redirect('..')
                
            except Exception as e:
                messages.error(request, f'❌ Error processing file: {str(e)}')
                return redirect('..')
        
        context = {
            'title': 'Bulk Import Buses',
            'opts': self.model._meta,
            'has_view_permission': self.has_view_permission(request),
        }
        return render(request, 'admin/core/bus/bulk_import.html', context)


@admin.register(RouteStop)
class RouteStopAdmin(admin.ModelAdmin):
    list_display = ['route', 'stop_name', 'stop_order', 'scheduled_arrival_time', 'scheduled_departure_time', 'is_major_stop']
    list_filter = ['route', 'is_major_stop']
    search_fields = ['stop_name']
    ordering = ['route', 'stop_order']
    
    change_list_template = 'admin/core/routestop/change_list.html'
    
    def get_urls(self):
        """Add custom URL for bulk import"""
        urls = super().get_urls()
        custom_urls = [
            path('bulk-import/', self.admin_site.admin_view(self.bulk_import_view), name='routestop_bulk_import'),
        ]
        return custom_urls + urls
    
    def bulk_import_view(self, request):
        """Handle CSV upload for bulk route stop import"""
        if request.method == 'POST' and request.FILES.get('csv_file'):
            csv_file = request.FILES['csv_file']
            
            if not csv_file.name.endswith('.csv'):
                messages.error(request, '❌ File must be CSV format!')
                return redirect('..')
            
            try:
                decoded_file = csv_file.read().decode('utf-8')
                io_string = io.StringIO(decoded_file)
                reader = csv.DictReader(io_string)
                
                created_count = 0
                updated_count = 0
                error_count = 0
                errors = []
                
                for row_num, row in enumerate(reader, start=2):
                    try:
                        route_number = row.get('route_number', '').strip()
                        stop_name = row.get('stop_name', '').strip()
                        stop_order = row.get('stop_order', '').strip()
                        latitude = row.get('latitude', '').strip()
                        longitude = row.get('longitude', '').strip()
                        arrival_time = row.get('scheduled_arrival_time', '').strip()
                        departure_time = row.get('scheduled_departure_time', '').strip()
                        is_major = row.get('is_major_stop', 'False').strip().lower() in ['true', 'yes', '1']
                        
                        if not route_number or not stop_name or not stop_order:
                            errors.append(f"Row {row_num}: Missing required fields")
                            error_count += 1
                            continue
                        
                        # Get route
                        try:
                            route = Route.objects.get(route_number=route_number)
                        except Route.DoesNotExist:
                            errors.append(f"Row {row_num}: Route {route_number} not found")
                            error_count += 1
                            continue
                        
                        # Parse times
                        arr_time = time.fromisoformat(arrival_time) if arrival_time else None
                        dep_time = time.fromisoformat(departure_time) if departure_time else None
                        
                        # Create or update stop
                        stop, created = RouteStop.objects.update_or_create(
                            route=route,
                            stop_order=int(stop_order),
                            defaults={
                                'stop_name': stop_name,
                                'latitude': Decimal(latitude) if latitude else None,
                                'longitude': Decimal(longitude) if longitude else None,
                                'scheduled_arrival_time': arr_time,
                                'scheduled_departure_time': dep_time,
                                'is_major_stop': is_major,
                            }
                        )
                        
                        if created:
                            created_count += 1
                        else:
                            updated_count += 1
                            
                    except Exception as e:
                        errors.append(f"Row {row_num}: {str(e)}")
                        error_count += 1
                
                if created_count > 0:
                    messages.success(request, f'✅ Created {created_count} new stops')
                if updated_count > 0:
                    messages.warning(request, f'🔄 Updated {updated_count} existing stops')
                if error_count > 0:
                    messages.error(request, f'❌ {error_count} errors occurred')
                    for error in errors[:10]:
                        messages.error(request, error)
                
                return redirect('..')
                
            except Exception as e:
                messages.error(request, f'❌ Error processing file: {str(e)}')
                return redirect('..')
        
        context = {
            'title': 'Bulk Import Route Stops',
            'opts': self.model._meta,
            'has_view_permission': self.has_view_permission(request),
        }
        return render(request, 'admin/core/routestop/bulk_import.html', context)


@admin.register(GPSLog)
class GPSLogAdmin(admin.ModelAdmin):
    list_display = ['bus', 'get_location_link', 'speed_kmh', 'accuracy_meters', 'timestamp', 'get_sync_status']
    list_filter = ['bus', 'is_synced', 'timestamp']
    search_fields = ['bus__bus_number']
    ordering = ['-timestamp']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
    
    def get_location_link(self, obj):
        """Display location as clickable Google Maps link"""
        if obj.latitude and obj.longitude:
            url = f"https://www.google.com/maps?q={obj.latitude},{obj.longitude}"
            lat_str = f"{float(obj.latitude):.6f}"
            lng_str = f"{float(obj.longitude):.6f}"
            return format_html(
                '<a href="{}" target="_blank">📍 {}, {}</a>',
                url, lat_str, lng_str
            )
        return "No location"
    get_location_link.short_description = "Location"
    
    def get_sync_status(self, obj):
        """Display sync status with color"""
        if obj.is_synced:
            return format_html('<span style="color: green;">✅ Synced</span>')
        return format_html('<span style="color: orange;">⏳ Pending</span>')
    get_sync_status.short_description = "Status"
    
    def get_map_preview(self, obj):
        """Display map preview in detail view"""
        if obj.latitude and obj.longitude:
            return format_html(
                '''
                <div id="map" style="width: 100%; height: 400px; border: 2px solid #ddd; border-radius: 8px;"></div>
                <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
                <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
                <script>
                    const map = L.map('map').setView([{}, {}], 15);
                    L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                        attribution: '© OpenStreetMap'
                    }}).addTo(map);
                    L.marker([{}, {}]).addTo(map)
                        .bindPopup('<b>{}</b><br>Speed: {} km/h<br>Time: {}')
                        .openPopup();
                </script>
                ''',
                obj.latitude, obj.longitude,
                obj.latitude, obj.longitude,
                obj.bus.bus_number,
                obj.speed_kmh or 0,
                obj.timestamp.strftime('%Y-%m-%d %H:%M:%S')
            )
        return "No location data"
    get_map_preview.short_description = "Map Preview"
    
    def get_urls(self):
        """Add custom URL for GPS logs dashboard"""
        urls = super().get_urls()
        custom_urls = [
            path('gps-dashboard/', self.admin_site.admin_view(self.gps_dashboard_view), name='gps_dashboard'),
        ]
        return custom_urls + urls
    
    def gps_dashboard_view(self, request):
        """Custom dashboard view for GPS logs"""
        # Get filter parameters
        bus_filter = request.GET.get('bus', '')
        time_filter = request.GET.get('time', '24h')
        
        # Calculate time range
        now = timezone.now()
        if time_filter == '1h':
            start_time = now - timedelta(hours=1)
        elif time_filter == '6h':
            start_time = now - timedelta(hours=6)
        elif time_filter == '24h':
            start_time = now - timedelta(hours=24)
        elif time_filter == '7d':
            start_time = now - timedelta(days=7)
        else:
            start_time = now - timedelta(hours=24)
        
        # Build query
        logs = GPSLog.objects.filter(timestamp__gte=start_time)
        if bus_filter:
            logs = logs.filter(bus__bus_number__icontains=bus_filter)
        
        # Get statistics
        total_logs = logs.count()
        synced_logs = logs.filter(is_synced=True).count()
        unsynced_logs = logs.filter(is_synced=False).count()
        
        # Get logs by bus
        logs_by_bus = logs.values('bus__bus_number', 'bus__id').annotate(
            count=Count('id'),
            synced=Count('id', filter=Q(is_synced=True)),
            unsynced=Count('id', filter=Q(is_synced=False))
        ).order_by('-count')
        
        # Get recent logs (latest 100)
        recent_logs = logs.select_related('bus').order_by('-timestamp')[:100]
        
        # Get all buses for filter
        all_buses = Bus.objects.all().order_by('bus_number')
        
        context = {
            'title': 'GPS Tracking Dashboard',
            'total_logs': total_logs,
            'synced_logs': synced_logs,
            'unsynced_logs': unsynced_logs,
            'logs_by_bus': logs_by_bus,
            'recent_logs': recent_logs,
            'all_buses': all_buses,
            'time_filter': time_filter,
            'bus_filter': bus_filter,
            'start_time': start_time,
        }
        
        return render(request, 'admin/core/gpslog/dashboard.html', context)


@admin.register(BusSchedule)
class BusScheduleAdmin(admin.ModelAdmin):
    list_display = ['bus', 'day_of_week', 'trip_number', 'start_time', 'end_time', 'is_active']
    list_filter = ['day_of_week', 'is_active', 'bus']
    search_fields = ['bus__bus_number']
    ordering = ['bus', 'day_of_week', 'trip_number']
