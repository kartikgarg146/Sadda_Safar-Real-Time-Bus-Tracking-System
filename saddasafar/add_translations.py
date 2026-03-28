#!/usr/bin/env python
"""
Quick script to add translation tags to templates
This adds {% load i18n %} and {% trans %} tags to existing templates
"""

import os
import re

TEMPLATES_DIR = r'C:\Users\91772\Desktop\My Work and Projects\SIH25\SaddaSafar\saddasafar\core\templates\core'

# Common English text to translate (will be replaced with {% trans "text" %})
COMMON_TEXTS = [
    # Driver page
    'Driver Mode', 'Start Tracking', 'Stop Tracking', 'GPS Tracking', 'Ready',
    'Bus Info', 'Connection', 'Online', 'Offline', 'Location sent',
    'Speed', 'Accuracy', 'Route Progress', 'Scheduled', 'away',
    
    # Passenger page
    'Live Bus Tracking', 'Status', 'Next Stop', 'Distance Covered',
    'Distance Remaining', 'Passenger Mode', 'Inside Bus', 'Outside Bus',
    'View Live Location', 'Track Bus',
    
    # Common
    'Loading', 'Error', 'Success', 'Synced', 'Pending', 'Queue',
]

print("This is a manual guide. Follow these steps:\n")
print("=" * 60)
print("STEP 1: Add {% load i18n %} at the top of each template")
print("=" * 60)
print("Add this line after {% extends %} or at the very top:\n")
print("{% load i18n %}\n")

print("=" * 60)
print("STEP 2: Wrap text in {% trans %} tags")
print("=" * 60)
print("Examples:\n")
print("Before: <h1>Driver Mode</h1>")
print("After:  <h1>{% trans 'Driver Mode' %}</h1>\n")

print("Before: <button>Start Tracking</button>")
print("After:  <button>{% trans 'Start Tracking' %}</button>\n")

print("Before: Online")
print("After:  {% trans 'Online' %}\n")

print("=" * 60)
print("STEP 3: Generate translation files")
print("=" * 60)
print("Run these commands:\n")
print("cd saddasafar")
print("python manage.py makemessages -l hi  # For Hindi")
print("python manage.py makemessages -l pa  # For Punjabi\n")

print("=" * 60)
print("STEP 4: Edit translation files")
print("=" * 60)
print("Edit these files:")
print("locale/hi/LC_MESSAGES/django.po  # Hindi translations")
print("locale/pa/LC_MESSAGES/django.po  # Punjabi translations\n")

print("Example translation in django.po:")
print('msgid "Driver Mode"')
print('msgstr "ड्राइवर मोड"  # Hindi translation\n')

print("=" * 60)
print("STEP 5: Compile translations")
print("=" * 60)
print("python manage.py compilemessages\n")

print("=" * 60)
print("FILES TO UPDATE:")
print("=" * 60)
files = [
    'driver_track_simple.html',
    'live_track.html',
    'crowd_track.html',
    'crowd_view.html',
    'route_search.html',
]
for f in files:
    print(f"  - {f}")
