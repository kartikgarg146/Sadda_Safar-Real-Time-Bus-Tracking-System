/**
 * Bus Tracking Page - JavaScript
 * Real-time bus tracking with GPS updates and route path visualization
 */

// ===================================
// Global Variables
// ===================================
let trackingMap;
let busMarker;
let routeControl;
let routePolyline;
let traveledPolyline;
let stopMarkers = [];
let updateInterval;
let demoTrackingInterval;
let demoWatchId;

const UPDATE_INTERVAL = 10000; // 10 seconds for regular updates
const DEMO_UPDATE_INTERVAL = 2000; // 2 seconds for demo mode

// ===================================
// Initialize on page load
// ===================================
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded, initializing driver tracking...');
    
    // Small delay to ensure DOM is fully rendered
    setTimeout(() => {
        initializeTrackingMap();
        populateStops();
        startAutoUpdate();
        
        if (BUS_DATA.is_demo) {
            initializeDemoControls();
        }
    }, 100);
});

// ===================================
// Map Initialization
// ===================================
function initializeTrackingMap() {
    try {
        console.log('Initializing driver tracking map...', BUS_DATA);
        
        // Initialize map - use Baba Farid College as default
        const initialCenter = BUS_DATA.current_location 
            ? [BUS_DATA.current_location.latitude, BUS_DATA.current_location.longitude]
            : [30.210833, 74.945556]; // Baba Farid College default
        
        console.log('Map center:', initialCenter);
        
        trackingMap = L.map('map', {
            center: initialCenter,
            zoom: BUS_DATA.is_demo ? 16 : 14,
            zoomControl: true,
            minZoom: 10,
            maxZoom: 19
        });

        // Add tile layer
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
            maxZoom: 19
        }).addTo(trackingMap);

        console.log('Tile layer added');
        
        // Force map to recalculate its size
        setTimeout(() => {
            trackingMap.invalidateSize();
            console.log('Map size invalidated');
        }, 200);

        // Draw route path (disabled now)
        drawRoutePath();
        
        // Add route stops markers (disabled now)
        addStopMarkers();
        
        // Add bus marker
        if (BUS_DATA.current_location) {
            console.log('Adding bus marker at:', BUS_DATA.current_location);
            addBusMarker(BUS_DATA.current_location);
        } else {
            console.warn('No current location available');
        }
        
        // Draw traveled path if GPS history exists
        if (BUS_DATA.gps_path && BUS_DATA.gps_path.length > 0) {
            drawTraveledPath();
        }
        
        console.log('Tracking map initialized successfully');
    } catch (error) {
        console.error('Error initializing tracking map:', error);
    }
}

// ===================================
// Draw Route Path - DISABLED FOR SIMPLE TRACKING
// ===================================
function drawRoutePath() {
    // Route path drawing disabled - only tracking live location
    return;
}

// ===================================
// Draw Traveled Path
// ===================================
function drawTraveledPath() {
    // Don't draw traveled path - we'll only show current location
    // Path data is stored in DB but not visualized to reduce clutter
    return;
}

// ===================================
// Add Stop Markers - DISABLED FOR SIMPLE TRACKING
// ===================================
function addStopMarkers() {
    // Stop markers disabled - only showing live bus location
    return;
}
            title: stop.name
        }).addTo(trackingMap);
        
        // Popup content
        const popupContent = `
            <div style="min-width: 150px;">
                <h4 style="margin: 0 0 8px 0; font-weight: 700; color: #1f2937;">
                    ${stop.name}
                    ${stop.is_major ? '<span style="background: #fbbf24; color: white; padding: 2px 6px; border-radius: 4px; font-size: 10px; margin-left: 4px;">MAJOR</span>' : ''}
                </h4>
                <p style="margin: 4px 0; font-size: 13px; color: #6b7280;">
                    <strong>Stop ${stop.order}</strong>
                </p>
                <p style="margin: 4px 0; font-size: 13px; color: #6b7280;">
                    Arrival: ${stop.scheduled_arrival}
                </p>
                <p style="margin: 4px 0; font-size: 13px; color: #6b7280;">
                    Departure: ${stop.scheduled_departure}
                </p>
            </div>
        `;
        
        marker.bindPopup(popupContent);
        stopMarkers.push(marker);
    });
}

// ===================================
// Add/Update Bus Marker
// ===================================
function addBusMarker(location) {
    // Special marker style for demo bus
    const markerColor = BUS_DATA.is_demo ? '#10b981' : '#3b82f6'; // Green for demo, blue for regular
    const pulseAnimation = BUS_DATA.is_demo ? 'animation: pulse 2s infinite;' : '';
    
    const busIcon = L.divIcon({
        className: 'custom-bus-marker',
        html: `
            <div style="position: relative;">
                ${BUS_DATA.is_demo ? '<div style="position: absolute; width: 60px; height: 60px; background: rgba(16, 185, 129, 0.3); border-radius: 50%; top: -10px; left: -10px; animation: pulse 2s infinite;"></div>' : ''}
                <div style="background: ${markerColor}; width: 40px; height: 40px; border-radius: 50%; border: 4px solid white; box-shadow: 0 6px 12px rgba(0,0,0,0.4); display: flex; align-items: center; justify-content: center; position: relative; z-index: 10;">
                    <svg style="width: 24px; height: 24px; color: white;" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M8 16.5a1.5 1.5 0 11-3 0 1.5 1.5 0 013 0zM15 16.5a1.5 1.5 0 11-3 0 1.5 1.5 0 013 0z"></path>
                        <path d="M3 4a1 1 0 00-1 1v10a1 1 0 001 1h1.05a2.5 2.5 0 014.9 0H10a1 1 0 001-1V5a1 1 0 00-1-1H3zM14 7a1 1 0 00-1 1v6.05A2.5 2.5 0 0115.95 16H17a1 1 0 001-1v-5a1 1 0 00-.293-.707l-2-2A1 1 0 0015 7h-1z"></path>
                    </svg>
                </div>
                ${BUS_DATA.is_demo ? '<div style="position: absolute; top: -8px; right: -8px; background: #fbbf24; color: white; border-radius: 50%; width: 24px; height: 24px; display: flex; align-items: center; justify-content: center; font-size: 11px; font-weight: bold; border: 3px solid white; box-shadow: 0 2px 4px rgba(0,0,0,0.3); z-index: 20;">D</div>' : ''}
            </div>
            <style>
                @keyframes pulse {
                    0%, 100% { transform: scale(1); opacity: 0.7; }
                    50% { transform: scale(1.2); opacity: 0.3; }
                }
            </style>
        `,
        iconSize: [40, 40],
        iconAnchor: [20, 20]
    });
    
    if (busMarker) {
        busMarker.setLatLng([location.latitude, location.longitude]);
    } else {
        busMarker = L.marker([location.latitude, location.longitude], {
            icon: busIcon,
            title: `Bus ${BUS_DATA.bus_number}`
        }).addTo(trackingMap);
        
        const popupContent = `
            <div class="bus-popup">
                <h4>Bus ${BUS_DATA.bus_number}</h4>
                <p><strong>Route:</strong> ${BUS_DATA.route_name}</p>
                <p id="popupStatus"><strong>Status:</strong> Updating...</p>
            </div>
        `;
        
        busMarker.bindPopup(popupContent);
    }
    
    // Center map on bus (only for demo mode or initial load)
    if (BUS_DATA.is_demo) {
        trackingMap.setView([location.latitude, location.longitude], trackingMap.getZoom());
    }
}

// ===================================
// Populate Stops List
// ===================================
function populateStops() {
    const stopsList = document.getElementById('stopsList');
    if (!stopsList) return;
    
    stopsList.innerHTML = '';
    
    BUS_DATA.route_stops.forEach((stop, index) => {
        const stopElement = document.createElement('div');
        stopElement.className = 'stop-item';
        stopElement.innerHTML = `
            <div class="stop-number">${stop.order}</div>
            <div class="stop-details">
                <div class="stop-name">
                    ${stop.name}
                    ${stop.is_major ? '<span class="stop-major">MAJOR</span>' : ''}
                </div>
                <div class="stop-time">
                    Arrival: ${stop.scheduled_arrival} | Departure: ${stop.scheduled_departure}
                </div>
            </div>
        `;
        
        stopElement.addEventListener('click', () => {
            const marker = stopMarkers[index];
            if (marker) {
                trackingMap.setView(marker.getLatLng(), 15);
                marker.openPopup();
            }
        });
        
        stopsList.appendChild(stopElement);
    });
}

// ===================================
// Auto Update Location
// ===================================
function startAutoUpdate() {
    updateBusLocation(); // Initial update
    
    updateInterval = setInterval(() => {
        if (!BUS_DATA.is_demo) {
            updateBusLocation();
        }
    }, UPDATE_INTERVAL);
}

function stopAutoUpdate() {
    if (updateInterval) {
        clearInterval(updateInterval);
        updateInterval = null;
    }
}

async function updateBusLocation() {
    try {
        const response = await fetch(`/api/bus/${BUS_DATA.id}/location/`);
        const result = await response.json();
        
        if (result.success) {
            const location = result.data.current_location;
            
            // Update bus marker
            addBusMarker(location);
            
            // Update status displays
            updateStatusDisplays(result.data);
            
            // Update traveled path
            updateTraveledPath(location);
            
            console.log('Bus location updated:', location);
        }
    } catch (error) {
        console.error('Error updating bus location:', error);
    }
}

// ===================================
// Update Status Displays
// ===================================
function updateStatusDisplays(data) {
    // Update delay
    const delayStatus = document.getElementById('delayStatus');
    if (delayStatus) {
        delayStatus.textContent = data.delay_minutes > 0 
            ? `+${data.delay_minutes} min` 
            : 'On Time';
        delayStatus.style.color = data.delay_minutes > 15 ? '#dc2626' : '#10b981';
    }
    
    // Update speed
    const speedStatus = document.getElementById('speedStatus');
    if (speedStatus) {
        speedStatus.textContent = data.current_location.speed 
            ? `${Math.round(data.current_location.speed)} km/h`
            : '-- km/h';
    }
    
    // Update last update time
    const lastUpdateStatus = document.getElementById('lastUpdateStatus');
    if (lastUpdateStatus) {
        const timestamp = new Date(data.current_location.timestamp);
        lastUpdateStatus.innerHTML = `<span class="time-ago">${getTimeAgo(timestamp)}</span>`;
    }
}

// ===================================
// Update Traveled Path
// ===================================
function updateTraveledPath(newLocation) {
    // Add new point to GPS path
    BUS_DATA.gps_path.unshift({
        latitude: newLocation.latitude,
        longitude: newLocation.longitude,
        timestamp: newLocation.timestamp
    });
    
    // Limit path to last 50 points
    if (BUS_DATA.gps_path.length > 50) {
        BUS_DATA.gps_path = BUS_DATA.gps_path.slice(0, 50);
    }
    
    // Don't redraw traveled path - only store in memory
    // This prevents green line from showing
}

// ===================================
// Demo Mode Controls
// ===================================
function initializeDemoControls() {
    const startBtn = document.getElementById('startTracking');
    const stopBtn = document.getElementById('stopTracking');
    const statusText = document.getElementById('demoStatus');
    
    if (startBtn) {
        startBtn.addEventListener('click', async () => {
            // Call API to mark driver as active
            try {
                const response = await fetch(`/api/driver/${BUS_DATA.id}/start/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    }
                });
                const result = await response.json();
                
                if (result.success) {
                    startDemoTracking();
                    startBtn.style.display = 'none';
                    stopBtn.style.display = 'flex';
                    statusText.textContent = '✅ Tracking active - Sharing location';
                    statusText.classList.add('tracking-active');
                } else {
                    alert('Failed to start tracking: ' + result.error);
                }
            } catch (error) {
                console.error('Error starting tracking:', error);
                alert('Failed to start tracking');
            }
        });
    }
    
    if (stopBtn) {
        stopBtn.addEventListener('click', async () => {
            // Call API to mark driver as inactive
            try {
                const response = await fetch(`/api/driver/${BUS_DATA.id}/stop/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    }
                });
                const result = await response.json();
                
                if (result.success) {
                    stopDemoTracking();
                    stopBtn.style.display = 'none';
                    startBtn.style.display = 'flex';
                    statusText.textContent = '⏹ Tracking stopped';
                    statusText.classList.remove('tracking-active');
                } else {
                    alert('Failed to stop tracking: ' + result.error);
                }
            } catch (error) {
                console.error('Error stopping tracking:', error);
                alert('Failed to stop tracking');
            }
        });
    }
}

async function startDemoTracking() {
    console.log('🚀 Starting enhanced multi-source location tracking...');
    
    // Try IP-based location first as a fallback baseline
    await getIPBasedLocation();
    
    if ('geolocation' in navigator) {
        // Enhanced geolocation options for maximum accuracy
        // This will use GPS (phones), WiFi triangulation, and cellular towers
        const geoOptions = {
            enableHighAccuracy: true,      // Use GPS on mobile devices
            maximumAge: 0,                 // Don't use cached location
            timeout: 30000                 // 30 seconds timeout (increased for better accuracy)
        };
        
        console.log('📡 Requesting high-accuracy location with GPS/WiFi/Cellular...');
        
        // Track last update time to implement 30-second intervals
        let lastUpdateTime = 0;
        const UPDATE_INTERVAL_MS = 30000; // 30 seconds
        
        // Watch position for continuous updates
        demoWatchId = navigator.geolocation.watchPosition(
            (position) => {
                const { latitude, longitude, speed, accuracy, altitude, altitudeAccuracy, heading } = position.coords;
                const currentTime = Date.now();
                
                console.log('✅ Location acquired:', {
                    lat: latitude,
                    lng: longitude,
                    accuracy: `${Math.round(accuracy)}m`,
                    speed: speed ? `${Math.round(speed * 3.6)} km/h` : 'N/A',
                    altitude: altitude ? `${Math.round(altitude)}m` : 'N/A',
                    heading: heading ? `${Math.round(heading)}°` : 'N/A',
                    timestamp: new Date(position.timestamp).toLocaleTimeString()
                });
                
                // Show accuracy indicator to user
                showAccuracyIndicator(accuracy);
                
                // Update map in real-time but only send to server every 30 seconds
                if (accuracy < 500) {
                    // Always update map for real-time visual feedback
                    const location = { latitude, longitude };
                    addBusMarker(location);
                    showAccuracyCircle(latitude, longitude, accuracy);
                    
                    // Only send to server every 30 seconds
                    if (currentTime - lastUpdateTime >= UPDATE_INTERVAL_MS) {
                        console.log('💾 Saving location to database (30-second interval)');
                        sendDemoLocationUpdate(latitude, longitude, speed, accuracy, altitude, heading);
                        lastUpdateTime = currentTime;
                        
                        // Store in path for reference
                        updateTraveledPath({ 
                            latitude, 
                            longitude, 
                            timestamp: new Date().toISOString() 
                        });
                    }
                } else {
                    console.warn(`⚠️ Low accuracy (${Math.round(accuracy)}m), waiting for better signal...`);
                }
            },
            (error) => {
                handleGeolocationError(error);
            },
            geoOptions
        );
        
        // Also try to get immediate position for faster initial fix
        navigator.geolocation.getCurrentPosition(
            (position) => {
                console.log('🎯 Initial position locked');
            },
            (error) => {
                console.log('Initial position failed, waiting for watchPosition...');
            },
            geoOptions
        );
    } else {
        alert('❌ Geolocation is not supported by your browser. Using IP-based location only.');
    }
}

// ===================================
// IP-Based Location Fallback
// ===================================
async function getIPBasedLocation() {
    try {
        console.log('📍 Getting IP-based location as fallback...');
        
        // Using multiple IP geolocation services for redundancy
        const services = [
            'https://ipapi.co/json/',
            'https://geolocation-db.com/json/',
            'http://ip-api.com/json/'
        ];
        
        for (const service of services) {
            try {
                const response = await fetch(service);
                const data = await response.json();
                
                let lat, lng, accuracy;
                
                // Parse different service formats
                if (data.latitude && data.longitude) {
                    lat = data.latitude;
                    lng = data.longitude;
                    accuracy = 5000; // IP-based is ~5km accurate
                } else if (data.lat && data.lon) {
                    lat = parseFloat(data.lat);
                    lng = parseFloat(data.lon);
                    accuracy = 5000;
                }
                
                if (lat && lng) {
                    console.log(`📡 IP-based location (${service}):`, { lat, lng, city: data.city || data.regionName });
                    
                    // Update map with low-accuracy position
                    const location = { latitude: lat, longitude: lng };
                    addBusMarker(location);
                    trackingMap.setView([lat, lng], 13);
                    
                    return { latitude: lat, longitude: lng, accuracy };
                }
            } catch (err) {
                console.log(`Service ${service} failed, trying next...`);
                continue;
            }
        }
    } catch (error) {
        console.error('All IP geolocation services failed:', error);
    }
    return null;
}

// ===================================
// Geolocation Error Handler
// ===================================
function handleGeolocationError(error) {
    let errorMessage = '';
    
    switch(error.code) {
        case error.PERMISSION_DENIED:
            errorMessage = "❌ Location permission denied. Please allow location access in your browser settings.\n\n" +
                          "On Laptop: Click the 🔒 icon in address bar → Site settings → Location → Allow\n" +
                          "On Mobile: Settings → Apps → Browser → Permissions → Location → Allow";
            break;
        case error.POSITION_UNAVAILABLE:
            errorMessage = "⚠️ Location information unavailable. Make sure:\n" +
                          "• WiFi is enabled (helps with location on laptops)\n" +
                          "• You're not in a basement or building blocking signals\n" +
                          "• Location services are enabled on your device";
            break;
        case error.TIMEOUT:
            errorMessage = "⏱️ Location request timed out. This can happen:\n" +
                          "• In buildings with poor GPS/WiFi signal\n" +
                          "• On laptops without GPS (using WiFi/IP instead)\n" +
                          "Retrying with IP-based location...";
            getIPBasedLocation();
            return;
        default:
            errorMessage = `Unknown geolocation error: ${error.message}`;
    }
    
    console.error('Geolocation error:', errorMessage);
    alert(errorMessage);
    
    // Try IP-based location as fallback
    getIPBasedLocation();
}

// ===================================
// Show Accuracy Circle
// ===================================
let accuracyCircle = null;

function showAccuracyCircle(lat, lng, accuracy) {
    // Remove existing circle
    if (accuracyCircle) {
        trackingMap.removeLayer(accuracyCircle);
    }
    
    // Add new accuracy circle
    accuracyCircle = L.circle([lat, lng], {
        radius: accuracy,
        color: accuracy < 50 ? '#10b981' : accuracy < 100 ? '#fbbf24' : '#ef4444',
        fillColor: accuracy < 50 ? '#10b981' : accuracy < 100 ? '#fbbf24' : '#ef4444',
        fillOpacity: 0.1,
        weight: 1,
        opacity: 0.3
    }).addTo(trackingMap);
}

// ===================================
// Show Accuracy Indicator
// ===================================
function showAccuracyIndicator(accuracy) {
    const statusText = document.getElementById('demoStatus');
    if (statusText) {
        let quality = '';
        let color = '';
        
        if (accuracy < 20) {
            quality = '🎯 Excellent';
            color = '#10b981';
        } else if (accuracy < 50) {
            quality = '✅ Good';
            color = '#10b981';
        } else if (accuracy < 100) {
            quality = '⚠️ Fair';
            color = '#fbbf24';
        } else if (accuracy < 500) {
            quality = '⚠️ Poor';
            color = '#f59e0b';
        } else {
            quality = '❌ Very Poor';
            color = '#ef4444';
        }
        
        statusText.innerHTML = `Tracking... | Accuracy: <span style="color: ${color}">${quality} (±${Math.round(accuracy)}m)</span>`;
    }
}

function stopDemoTracking() {
    if (demoWatchId) {
        navigator.geolocation.clearWatch(demoWatchId);
        demoWatchId = null;
    }
    
    // Remove accuracy circle
    if (accuracyCircle) {
        trackingMap.removeLayer(accuracyCircle);
        accuracyCircle = null;
    }
    
    console.log('🛑 Demo tracking stopped');
}

async function sendDemoLocationUpdate(latitude, longitude, speed, accuracy, altitude, heading) {
    try {
        const response = await fetch('/api/update-location/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                bus_number: BUS_DATA.bus_number,
                latitude: latitude,
                longitude: longitude,
                speed: speed || 0,
                accuracy: accuracy || 0,
                altitude: altitude || null,
                heading: heading || null
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            console.log('Demo location updated:', result.data);
            
            // Update status displays
            updateStatusDisplays({
                delay_minutes: result.data.delay_minutes,
                current_location: {
                    speed: speed,
                    timestamp: result.data.timestamp
                }
            });
        }
    } catch (error) {
        console.error('Error sending demo location:', error);
    }
}

// ===================================
// Utility Functions
// ===================================
function getTimeAgo(timestamp) {
    const now = new Date();
    const diff = Math.floor((now - timestamp) / 1000); // seconds
    
    if (diff < 60) return 'Just now';
    if (diff < 3600) return `${Math.floor(diff / 60)} min ago`;
    if (diff < 86400) return `${Math.floor(diff / 3600)} hours ago`;
    return `${Math.floor(diff / 86400)} days ago`;
}

// ===================================
// Cleanup on page unload
// ===================================
window.addEventListener('beforeunload', () => {
    stopAutoUpdate();
    stopDemoTracking();
});

console.log('Bus tracking initialized for:', BUS_DATA.bus_number);
