"""
URL configuration for saddasafar project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns
from django.views.i18n import set_language
from core import views as core_views

urlpatterns = [
    # Language switcher (no language prefix)
    path('i18n/', include('django.conf.urls.i18n')),
    path('set-language/', set_language, name='set_language'),
    
    # API endpoints (no language prefix needed for APIs)
    path('api/update-location/', core_views.update_gps_location, name='update_gps_location'),
    path('api/search-routes/', core_views.search_routes, name='search_routes'),
    path('api/bus/<int:bus_id>/location/', core_views.get_bus_location, name='get_bus_location'),
    path('api/bus/<int:bus_id>/request-location-sms/', core_views.request_location_sms, name='request_location_sms'),
    path('api/bus/<int:bus_id>/crowd-location/', core_views.get_crowd_location, name='get_crowd_location'),
    path('api/route/<int:route_id>/stops/', core_views.get_route_stops, name='get_route_stops'),
    path('api/buses/locations/', core_views.get_all_buses_locations, name='get_all_buses_locations'),
    path('api/driver/<int:bus_id>/start/', core_views.driver_start_tracking, name='driver_start_tracking'),
    path('api/driver/<int:bus_id>/stop/', core_views.driver_stop_tracking, name='driver_stop_tracking'),
    path('api/crowd-location/', core_views.crowd_location_update, name='crowd_location_update'),
    path('api/crowd-location/bulk/', core_views.crowd_location_bulk_api, name='crowd_location_bulk_api'),
    path('api/match-route/', core_views.match_route_api, name='match_route_api'),
]

# Add language prefix to all URLs
urlpatterns += i18n_patterns(
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    prefix_default_language=False,  # Don't add /en/ for English
)

# Serve static files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
