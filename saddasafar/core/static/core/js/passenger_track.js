// ===================================
// Passenger Tracking Mode
// Auto-refresh bus location from server
// No GPS tracking - view only
// ===================================

let trackingMap;
let busMarker;
let routeControl;
let stopMarkers = [];
let updateInterval;

const UPDATE_INTERVAL = 10000; // 10 seconds for passengers

// ===================================
// Initialize Map
// ===================================
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded, initializing passenger tracking...');
    
    // Small delay to ensure DOM is fully rendered
    setTimeout(() => {
        initializeMap();
        addStopMarkers();
        drawRoutePath();
        populateStopsList();
        
        // Start auto-updating bus location from server
        startAutoUpdate();
    }, 100);
});

function initializeMap() {
    console.log('Initializing passenger map...', BUS_DATA);
    
    // Initialize map centered on current bus location or Baba Farid College default
    const centerLat = BUS_DATA.current_location?.latitude || 30.210833;
    const centerLng = BUS_DATA.current_location?.longitude || 74.945556;
    
    console.log('Map center:', centerLat, centerLng);
    
    trackingMap = L.map('map').setView([centerLat, centerLng], 15);
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19
    }).addTo(trackingMap);
    
    console.log('Map initialized successfully');
    
    // Force map to recalculate its size
    setTimeout(() => {
        trackingMap.invalidateSize();
        console.log('Map size invalidated');
    }, 200);
    
    // Add current bus location if available
    if (BUS_DATA.current_location) {
        console.log('Adding bus marker at:', BUS_DATA.current_location);
        addBusMarker(BUS_DATA.current_location);
    } else {
        console.warn('No current location available');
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
// Add Stop Markers - DISABLED FOR SIMPLE TRACKING
// ===================================
function addStopMarkers() {
    // Stop markers disabled - only showing live bus location
    return;
}
        
        const marker = L.marker([stop.latitude, stop.longitude], {
            icon: stopIcon,
            title: stop.stop_name
        }).addTo(trackingMap);
        
        const popupContent = `
            <div style="min-width: 150px;">
                <h4 style="margin: 0 0 8px 0; font-weight: 700; color: #1f2937;">
                    ${stop.stop_name}
                    ${stop.is_major_stop ? '<span style="background: #fbbf24; color: white; padding: 2px 6px; border-radius: 4px; font-size: 10px; margin-left: 4px;">MAJOR</span>' : ''}
                </h4>
                <p style="margin: 4px 0; font-size: 13px; color: #6b7280;">
                    <strong>Stop ${stop.stop_order}</strong>
                </p>
                <p style="margin: 4px 0; font-size: 13px; color: #6b7280;">
                    Arrival: ${stop.scheduled_arrival_time}
                </p>
                <p style="margin: 4px 0; font-size: 13px; color: #6b7280;">
                    Departure: ${stop.scheduled_departure_time}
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
    const busIcon = L.divIcon({
        className: 'custom-bus-marker',
        html: `
            <div style="position: relative;">
                <div style="position: absolute; width: 60px; height: 60px; background: rgba(16, 185, 129, 0.3); border-radius: 50%; top: -10px; left: -10px; animation: pulse 2s infinite;"></div>
                <div style="background: #10b981; width: 40px; height: 40px; border-radius: 50%; border: 4px solid white; box-shadow: 0 6px 12px rgba(0,0,0,0.4); display: flex; align-items: center; justify-content: center; position: relative; z-index: 10;">
                    <svg style="width: 24px; height: 24px; color: white;" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M8 16.5a1.5 1.5 0 11-3 0 1.5 1.5 0 013 0zM15 16.5a1.5 1.5 0 11-3 0 1.5 1.5 0 013 0z"></path>
                        <path d="M3 4a1 1 0 00-1 1v10a1 1 0 001 1h1.05a2.5 2.5 0 014.9 0H10a1 1 0 001-1V5a1 1 0 00-1-1H3zM14 7a1 1 0 00-1 1v6.05A2.5 2.5 0 0115.95 16H17a1 1 0 001-1v-5a1 1 0 00-.293-.707l-2-2A1 1 0 0015 7h-1z"></path>
                    </svg>
                </div>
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
        
        busMarker.bindPopup(`
            <div style="text-align: center; padding: 8px;">
                <h4 style="margin: 0 0 8px 0; font-weight: 700;">Bus ${BUS_DATA.bus_number}</h4>
                <p style="margin: 0; font-size: 13px; color: #10b981; font-weight: 600;">🟢 LIVE</p>
            </div>
        `);
    }
}

// ===================================
// Populate Stops List
// ===================================
function populateStopsList() {
    const stopsList = document.getElementById('stopsList');
    if (!stopsList) return;
    
    stopsList.innerHTML = '';
    
    BUS_DATA.route_stops.forEach((stop, index) => {
        const stopElement = document.createElement('div');
        stopElement.className = 'stop-item';
        stopElement.innerHTML = `
            <div class="stop-header">
                <span class="stop-number">${stop.stop_order}</span>
                <span class="stop-name">${stop.stop_name}</span>
                ${stop.is_major_stop ? '<span class="major-badge">MAJOR</span>' : ''}
            </div>
            <div class="stop-time">
                Arrival: ${stop.scheduled_arrival_time} | Departure: ${stop.scheduled_departure_time}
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
// Auto Update Location from Server
// ===================================
function startAutoUpdate() {
    updateBusLocation(); // Initial update
    
    updateInterval = setInterval(() => {
        updateBusLocation();
    }, UPDATE_INTERVAL);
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
            
            // Update last update time
            const lastUpdate = document.getElementById('lastUpdate');
            if (lastUpdate) {
                lastUpdate.textContent = getTimeAgo(new Date(location.timestamp));
            }
            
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
    // Update driver online/offline status
    const liveIndicator = document.querySelector('.live-indicator');
    const delayStatusElem = document.getElementById('delay-display');
    const speedStatusElem = document.getElementById('speed-display');
    
    // Check if driver is online
    const isDriverOnline = data.driver_online || false;
    
    if (liveIndicator) {
        if (isDriverOnline) {
            liveIndicator.style.background = '#dc2626'; // Red for LIVE
            liveIndicator.innerHTML = '<div class="live-dot"></div>LIVE TRACKING';
        } else {
            liveIndicator.style.background = '#6b7280'; // Gray for OFFLINE
            liveIndicator.innerHTML = '<div class="live-dot" style="animation: none; opacity: 0.5;"></div>DRIVER OFFLINE';
        }
    }
    
    // Update delay status
    if (delayStatusElem) {
        if (!isDriverOnline) {
            delayStatusElem.textContent = 'No Live Data';
            delayStatusElem.className = 'value status-delayed';
        } else {
            delayStatusElem.textContent = data.delay_minutes > 0 
                ? `Delayed ${data.delay_minutes} min` 
                : 'On Time';
            delayStatusElem.className = data.delay_minutes > 15 ? 'value status-delayed' : 'value status-on-time';
        }
    }
    
    // Update speed
    if (speedStatusElem) {
        if (!isDriverOnline) {
            speedStatusElem.textContent = '-- km/h';
        } else {
            const speed = data.current_location?.speed || data.current_location?.speed_kmh || 0;
            speedStatusElem.textContent = speed > 0 
                ? `${Math.round(speed)} km/h`
                : '-- km/h';
        }
    }
    
    // Update last update time
    const lastUpdateElem = document.getElementById('last-update-display');
    if (lastUpdateElem) {
        if (!isDriverOnline) {
            lastUpdateElem.textContent = 'Cached location';
        } else {
            const timestamp = new Date(data.current_location.timestamp);
            lastUpdateElem.textContent = getTimeAgo(timestamp);
        }
    }
}

// ===================================
// Helper Functions
// ===================================
function getTimeAgo(date) {
    const seconds = Math.floor((new Date() - date) / 1000);
    
    if (seconds < 10) return 'Just now';
    if (seconds < 60) return `${seconds} seconds ago`;
    
    const minutes = Math.floor(seconds / 60);
    if (minutes < 60) return `${minutes} minute${minutes > 1 ? 's' : ''} ago`;
    
    const hours = Math.floor(minutes / 60);
    return `${hours} hour${hours > 1 ? 's' : ''} ago`;
}
