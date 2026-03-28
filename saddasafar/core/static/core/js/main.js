/**
 * SaddaSafar - Main JavaScript
 * Punjab Bus Tracking System
 */

// ===================================
// Global Variables
// ===================================
let map;
let sidebarOpen = false;
let busMarkers = [];
let allBusesData = [];

// Punjab coordinates (centered on state)
const PUNJAB_CENTER = [30.9010, 75.8573];
const PUNJAB_ZOOM = 8;

// Punjab boundary approximate coordinates for initial view
const PUNJAB_BOUNDS = [
    [29.5, 73.9],  // Southwest
    [32.5, 76.9]   // Northeast
];

// ===================================
// DOM Elements
// ===================================
const sidebar = document.getElementById('sidebar');
const sidebarOverlay = document.getElementById('sidebarOverlay');
const hamburgerBtn = document.getElementById('hamburgerBtn');
const closeSidebar = document.getElementById('closeSidebar');

// ===================================
// Initialize Application
// ===================================
document.addEventListener('DOMContentLoaded', function() {
    initializeMap();
    initializeSidebar();
    initializeEventListeners();
    loadBusesData();
});

// ===================================
// Map Initialization
// ===================================
function initializeMap() {
    try {
        // Initialize Leaflet map
        map = L.map('map', {
            center: PUNJAB_CENTER,
            zoom: PUNJAB_ZOOM,
            zoomControl: true,
            minZoom: 7,
            maxZoom: 18
        });

        // Add OpenStreetMap tile layer
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
            maxZoom: 19
        }).addTo(map);

        // Set max bounds to keep focus on Punjab
        map.setMaxBounds(PUNJAB_BOUNDS);

        // Add scale control
        L.control.scale({
            imperial: false,
            metric: true
        }).addTo(map);

        // Don't add city markers - only show buses
        // addPunjabCities();
        
        // Add bus markers (only demo bus will be shown)
        addBusMarkers();

        // Fit map to Punjab bounds
        map.fitBounds(PUNJAB_BOUNDS, {
            padding: [50, 50]
        });

        console.log('Map initialized successfully');
    } catch (error) {
        console.error('Error initializing map:', error);
    }
}

// ===================================
// Add Punjab Cities
// ===================================
function addPunjabCities() {
    const cities = [
        { name: 'Chandigarh', coords: [30.7333, 76.7794], capital: true },
        { name: 'Amritsar', coords: [31.6340, 74.8723] },
        { name: 'Ludhiana', coords: [30.9010, 75.8573] },
        { name: 'Jalandhar', coords: [31.3260, 75.5762] },
        { name: 'Patiala', coords: [30.3398, 76.3869] },
        { name: 'Bathinda', coords: [30.2110, 74.9455] },
        { name: 'Mohali', coords: [30.7046, 76.7179] },
        { name: 'Pathankot', coords: [32.2746, 75.6521] },
        { name: 'Hoshiarpur', coords: [31.5346, 75.9119] },
        { name: 'Moga', coords: [30.8160, 75.1706] }
    ];

    // Custom icon for cities
    const cityIcon = L.icon({
        iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-blue.png',
        shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
        iconSize: [25, 41],
        iconAnchor: [12, 41],
        popupAnchor: [1, -34],
        shadowSize: [41, 41]
    });

    const capitalIcon = L.icon({
        iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png',
        shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
        iconSize: [25, 41],
        iconAnchor: [12, 41],
        popupAnchor: [1, -34],
        shadowSize: [41, 41]
    });

    cities.forEach(city => {
        const marker = L.marker(city.coords, {
            icon: city.capital ? capitalIcon : cityIcon,
            title: city.name
        }).addTo(map);

        // Add popup
        const popupContent = `
            <div style="text-align: center; padding: 8px;">
                <h3 style="margin: 0 0 8px 0; font-size: 16px; font-weight: bold; color: #1f2937;">
                    ${city.name}
                </h3>
                ${city.capital ? '<p style="margin: 0; font-size: 12px; color: #3b82f6; font-weight: 500;">Capital City</p>' : ''}
                <button onclick="trackBusesInCity('${city.name}')" 
                        style="margin-top: 8px; padding: 6px 12px; background: #3b82f6; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 12px; font-weight: 500;">
                    Track Buses
                </button>
            </div>
        `;

        marker.bindPopup(popupContent);
    });

    console.log('Punjab cities markers added');
}

// ===================================
// Sidebar Functions
// ===================================
function initializeSidebar() {
    // Sidebar is initially hidden
    sidebarOpen = false;
}

function openSidebar() {
    sidebar.classList.add('active');
    sidebarOverlay.classList.add('active');
    sidebarOpen = true;
    document.body.style.overflow = 'hidden';
}

function closeSidebarFunc() {
    sidebar.classList.remove('active');
    sidebarOverlay.classList.remove('active');
    sidebarOpen = false;
    document.body.style.overflow = 'auto';
}

function toggleSidebar() {
    if (sidebarOpen) {
        closeSidebarFunc();
    } else {
        openSidebar();
    }
}

// ===================================
// Event Listeners
// ===================================
function initializeEventListeners() {
    // Hamburger button
    hamburgerBtn.addEventListener('click', function(e) {
        e.preventDefault();
        openSidebar();
    });

    // Close sidebar button
    closeSidebar.addEventListener('click', function(e) {
        e.preventDefault();
        closeSidebarFunc();
    });

    // Overlay click
    sidebarOverlay.addEventListener('click', function() {
        closeSidebarFunc();
    });

    // ESC key to close sidebar
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && sidebarOpen) {
            closeSidebarFunc();
        }
    });

    // Navigation items
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
        item.addEventListener('click', function(e) {
            e.preventDefault();
            
            // Remove active class from all items
            navItems.forEach(nav => nav.classList.remove('active'));
            
            // Add active class to clicked item
            this.classList.add('active');
            
            // Close sidebar on mobile
            if (window.innerWidth < 768) {
                closeSidebarFunc();
            }
            
            console.log('Navigation item clicked:', this.textContent.trim());
        });
    });

    // Quick action buttons
    const controlBtns = document.querySelectorAll('.control-btn');
    controlBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const action = this.textContent.trim();
            handleQuickAction(action);
        });
    });

    // Window resize handler
    window.addEventListener('resize', function() {
        if (window.innerWidth > 768 && sidebarOpen) {
            // Optional: Auto-close sidebar on larger screens
        }
    });
}

// ===================================
// Quick Actions Handler
// ===================================
function handleQuickAction(action) {
    console.log('Quick action triggered:', action);
    
    switch(action) {
        case 'My Location':
            getUserLocation();
            break;
        case 'Live Buses':
            showLiveBuses();
            break;
        case 'Bus Stops':
            showBusStops();
            break;
        default:
            console.log('Unknown action:', action);
    }
}

// ===================================
// Geolocation Function
// ===================================
function getUserLocation() {
    if ('geolocation' in navigator) {
        navigator.geolocation.getCurrentPosition(
            function(position) {
                const lat = position.coords.latitude;
                const lng = position.coords.longitude;
                
                // Check if location is within Punjab bounds
                if (isInPunjab(lat, lng)) {
                    map.setView([lat, lng], 14);
                    
                    // Add user location marker
                    const userIcon = L.icon({
                        iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-green.png',
                        shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
                        iconSize: [25, 41],
                        iconAnchor: [12, 41],
                        popupAnchor: [1, -34],
                        shadowSize: [41, 41]
                    });
                    
                    L.marker([lat, lng], { icon: userIcon })
                        .addTo(map)
                        .bindPopup('<strong>You are here</strong>')
                        .openPopup();
                    
                    console.log('User location:', lat, lng);
                } else {
                    alert('You are outside Punjab. This service is only available in Punjab.');
                }
            },
            function(error) {
                console.error('Geolocation error:', error);
                alert('Unable to retrieve your location. Please enable location services.');
            }
        );
    } else {
        alert('Geolocation is not supported by your browser.');
    }
}

// ===================================
// Helper Functions
// ===================================
function isInPunjab(lat, lng) {
    // Simple bounds check for Punjab
    return lat >= 29.5 && lat <= 32.5 && lng >= 73.9 && lng <= 76.9;
}

function showLiveBuses() {
    console.log('Showing live buses...');
    // TODO: Implement live bus tracking
    alert('Live bus tracking feature coming soon!');
}

function showBusStops() {
    console.log('Showing bus stops...');
    // TODO: Implement bus stops display
    alert('Bus stops feature coming soon!');
}

function trackBusesInCity(cityName) {
    console.log('Tracking buses in:', cityName);
    // TODO: Implement city-specific bus tracking
    alert(`Bus tracking for ${cityName} coming soon!`);
}

// ===================================
// Utility Functions
// ===================================
function sanitizeInput(input) {
    const div = document.createElement('div');
    div.textContent = input;
    return div.innerHTML;
}

// ===================================
// Load Buses Data
// ===================================
function loadBusesData() {
    // Check if buses data is available from Django context
    if (typeof BUSES_DATA !== 'undefined') {
        allBusesData = BUSES_DATA;
        addBusMarkers();
        startBusesAutoUpdate();
    }
}

// ===================================
// Add Bus Markers
// ===================================
function addBusMarkers() {
    // Clear existing bus markers
    busMarkers.forEach(marker => map.removeLayer(marker));
    busMarkers = [];
    
    if (!allBusesData || allBusesData.length === 0) {
        console.log('No buses to display');
        return;
    }
    
    allBusesData.forEach(bus => {
        // Special marker style for demo bus
        const markerColor = bus.is_demo ? '#10b981' : getBusColor(bus.status);
        const markerSize = bus.is_demo ? 40 : 36;
        const iconSize = bus.is_demo ? 24 : 20;
        
        const busIcon = L.divIcon({
            className: 'custom-bus-marker',
            html: `
                <div style="position: relative;">
                    ${bus.is_demo ? '<div style="position: absolute; width: 60px; height: 60px; background: rgba(16, 185, 129, 0.3); border-radius: 50%; top: -10px; left: -10px; animation: pulse 2s infinite;"></div>' : ''}
                    <div style="background: ${markerColor}; width: ${markerSize}px; height: ${markerSize}px; border-radius: 50%; border: ${bus.is_demo ? '4px' : '3px'} solid white; box-shadow: 0 ${bus.is_demo ? '6px 12px' : '2px 6px'} rgba(0,0,0,${bus.is_demo ? '0.4' : '0.3'}); display: flex; align-items: center; justify-content: center; position: relative; z-index: 10;">
                        <svg style="width: ${iconSize}px; height: ${iconSize}px; color: white;" fill="currentColor" viewBox="0 0 20 20">
                            <path d="M8 16.5a1.5 1.5 0 11-3 0 1.5 1.5 0 013 0zM15 16.5a1.5 1.5 0 11-3 0 1.5 1.5 0 013 0z"></path>
                            <path d="M3 4a1 1 0 00-1 1v10a1 1 0 001 1h1.05a2.5 2.5 0 014.9 0H10a1 1 0 001-1V5a1 1 0 00-1-1H3zM14 7a1 1 0 00-1 1v6.05A2.5 2.5 0 0115.95 16H17a1 1 0 001-1v-5a1 1 0 00-.293-.707l-2-2A1 1 0 0015 7h-1z"></path>
                        </svg>
                    </div>
                    ${bus.is_demo ? '<div style="position: absolute; top: -8px; right: -8px; background: #fbbf24; color: white; border-radius: 50%; width: 24px; height: 24px; display: flex; align-items: center; justify-content: center; font-size: 11px; font-weight: bold; border: 3px solid white; box-shadow: 0 2px 4px rgba(0,0,0,0.3); z-index: 20;">D</div>' : ''}
                    ${bus.delay_minutes > 15 && !bus.is_demo ? '<div style="position: absolute; bottom: -6px; right: -6px; background: #ef4444; color: white; border-radius: 50%; width: 16px; height: 16px; display: flex; align-items: center; justify-content: center; font-size: 9px; font-weight: bold; border: 2px solid white;">!</div>' : ''}
                </div>
                <style>
                    @keyframes pulse {
                        0%, 100% { transform: scale(1); opacity: 0.7; }
                        50% { transform: scale(1.2); opacity: 0.3; }
                    }
                </style>
            `,
            iconSize: [markerSize, markerSize],
            iconAnchor: [markerSize / 2, markerSize / 2]
        });
        
        const marker = L.marker([bus.latitude, bus.longitude], {
            icon: busIcon,
            title: `Bus ${bus.bus_number}`
        }).addTo(map);
        
        const popupContent = `
            <div style="min-width: 200px;">
                <h4 style="margin: 0 0 8px 0; font-weight: 700; color: #1f2937;">
                    Bus ${bus.bus_number}
                    ${bus.is_demo ? '<span style="background: #fbbf24; color: white; padding: 2px 6px; border-radius: 4px; font-size: 10px; margin-left: 4px;">DEMO</span>' : ''}
                </h4>
                <p style="margin: 4px 0; font-size: 13px; color: #6b7280;">
                    <strong>Route:</strong> ${bus.route_name}
                </p>
                <p style="margin: 4px 0; font-size: 13px; color: #6b7280;">
                    <strong>Type:</strong> ${bus.bus_type}
                </p>
                <p style="margin: 4px 0; font-size: 13px; color: ${bus.delay_minutes > 15 ? '#ef4444' : '#10b981'};">
                    <strong>Status:</strong> ${bus.delay_minutes > 0 ? `Delayed +${bus.delay_minutes} min` : 'On Time'}
                </p>
                <p style="margin: 8px 0 4px 0; font-size: 11px; color: #9ca3af;">
                    Last updated: ${getTimeAgo(new Date(bus.last_update))}
                </p>
                <button onclick="trackBus(${bus.id})" style="margin-top: 8px; width: 100%; padding: 8px 12px; background: #3b82f6; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 13px; font-weight: 600;">
                    Track This Bus
                </button>
            </div>
        `;
        
        marker.bindPopup(popupContent);
        busMarkers.push(marker);
    });
    
    console.log(`Added ${busMarkers.length} bus markers`);
}

// ===================================
// Get Bus Color by Status
// ===================================
function getBusColor(status) {
    switch(status) {
        case 'ACTIVE':
            return '#10b981';
        case 'DELAYED':
            return '#f59e0b';
        case 'INACTIVE':
            return '#6b7280';
        case 'MAINTENANCE':
            return '#3b82f6';
        default:
            return '#3b82f6';
    }
}

// ===================================
// Track Specific Bus
// ===================================
function trackBus(busId) {
    window.location.href = `/track/${busId}/`;
}

// ===================================
// Auto Update Buses
// ===================================
let busesUpdateInterval;

function startBusesAutoUpdate() {
    // Update every 30 seconds
    busesUpdateInterval = setInterval(updateAllBuses, 30000);
}

async function updateAllBuses() {
    try {
        const response = await fetch('/api/buses/locations/');
        const result = await response.json();
        
        if (result.success) {
            allBusesData = result.data;
            addBusMarkers();
            console.log('Buses updated:', result.count);
        }
    } catch (error) {
        console.error('Error updating buses:', error);
    }
}

// ===================================
// Utility - Time Ago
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
// Export functions for global access
// ===================================
window.trackBusesInCity = trackBusesInCity;
window.trackBus = trackBus;
window.getUserLocation = getUserLocation;
window.showLiveBuses = showLiveBuses;
window.showBusStops = showBusStops;

console.log('SaddaSafar initialized successfully');
