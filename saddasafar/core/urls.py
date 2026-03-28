from django.urls import path
from . import views
from .bus_route_api import get_bus_complete_route

app_name = 'core'

urlpatterns = [
    # Main pages
    path('', views.home, name='home'),
    path('track/<int:bus_id>/', views.track_bus, name='track_bus'),
    path('driver/track/<int:bus_id>/', views.driver_track_bus, name='driver_track_bus'),
    path('visualizer/', views.route_visualizer_page, name='route_visualizer'),
    
    # Route search and live tracking
    path('search/', views.route_search, name='route_search'),
    path('search-results/', views.search_results, name='search_results'),
    path('live-track/<int:bus_id>/', views.live_track, name='live_track'),
    path('linear-view/<int:bus_id>/', views.linear_view, name='linear_view'),
    
    # Crowd tracking PWA
    path('crowd-track/', views.crowd_track_page, name='crowd_track'),
    path('crowd-track/<int:bus_id>/', views.crowd_track_page, name='crowd_track_bus'),
    path('crowd-view/<int:bus_id>/', views.crowd_view_page, name='crowd_view'),
    
    # API endpoints
    path('api/update-location/', views.update_gps_location, name='update_gps_location'),
    path('api/search-routes/', views.search_routes, name='search_routes'),
    path('api/routes/all/', views.get_all_routes_network, name='get_all_routes_network'),
    path('api/bus-route/<str:bus_number>/', get_bus_complete_route, name='bus_complete_route'),
    path('api/bus/<int:bus_id>/location/', views.get_bus_location, name='get_bus_location'),
    path('api/bus/<int:bus_id>/request-location-sms/', views.request_location_sms, name='request_location_sms'),
    path('api/bus/<int:bus_id>/crowd-location/', views.get_crowd_location, name='get_crowd_location'),
    path('api/route/<int:route_id>/stops/', views.get_route_stops, name='get_route_stops'),
    path('api/buses/locations/', views.get_all_buses_locations, name='get_all_buses_locations'),
    path('api/driver/<int:bus_id>/start/', views.driver_start_tracking, name='driver_start_tracking'),
    path('api/driver/<int:bus_id>/stop/', views.driver_stop_tracking, name='driver_stop_tracking'),
    path('api/crowd-location/', views.crowd_location_update, name='crowd_location_update'),
    
    # Crowd tracking APIs
    path('api/crowd-location/', views.crowd_location_api, name='crowd_location_api'),
    path('api/crowd-location/bulk/', views.crowd_location_bulk_api, name='crowd_location_bulk_api'),
    path('api/match-route/', views.match_route_api, name='match_route_api'),
    
    # Driver Dashboard
    path('driver/dashboard/<int:bus_id>/', views.driver_dashboard, name='driver_dashboard'),
    path('api/dashboard/<int:bus_id>/', views.api_dashboard_data, name='api_dashboard_data'),
    path('api/passenger-count/<int:bus_id>/', views.api_update_passenger_count, name='api_update_passenger_count'),
    path('api/passenger-alerts/', views.api_passenger_alerts, name='api_passenger_alerts'),
    path('api/weekly-earnings/<int:bus_id>/', views.api_weekly_earnings, name='api_weekly_earnings'),
]
