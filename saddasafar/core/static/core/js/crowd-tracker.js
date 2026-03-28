/**
 * Crowd-Sourced Bus Tracking - PWA Implementation
 * Detects if user is in a moving bus and tracks location
 */

class CrowdTracker {
    constructor(busId = null) {
        this.busId = busId;  // Bus ID to track
        this.isTracking = false;
        this.lastPosition = null;
        this.movementHistory = [];
        this.offlineQueue = [];
        this.currentBusId = null;
        this.watchId = null;
        
        // Configuration - SIMPLIFIED FOR PROTOTYPE
        this.config = {
            speedThreshold: 10, // km/h - lower threshold (person carrying phone in bus)
            maxSpeed: 80, // km/h - maximum realistic bus speed
            consistencyDuration: 30000, // 30 seconds (simplified for prototype)
            proximityRadius: 20, // meters - clustering distance
            mapMatchTolerance: 50, // meters - route matching
            updateInterval: 5000, // 5 seconds
            minAccuracy: 100 // meters - more lenient for prototype
        };
    }

    /**
     * Initialize PWA tracking
     */
    async init() {
        // Check if geolocation is available
        if (!navigator.geolocation) {
            console.error('Geolocation not supported');
            return false;
        }

        // Register service worker for offline support
        if ('serviceWorker' in navigator) {
            try {
                await navigator.serviceWorker.register('/static/core/sw.js');
                console.log('Service Worker registered');
            } catch (error) {
                console.error('Service Worker registration failed:', error);
            }
        }

        // Listen for online/offline events
        window.addEventListener('online', () => this.syncOfflineData());
        window.addEventListener('offline', () => console.log('App is offline'));

        return true;
    }

    /**
     * Start tracking user location
     */
    startTracking() {
        if (this.isTracking) return;

        this.isTracking = true;
        console.log('🚌 Started crowd tracking...');

        // High accuracy GPS tracking
        const options = {
            enableHighAccuracy: true,
            timeout: 10000,
            maximumAge: 0
        };

        this.watchId = navigator.geolocation.watchPosition(
            (position) => this.handlePosition(position),
            (error) => this.handleError(error),
            options
        );

        // Show notification
        this.showNotification('Tracking Started', 'Helping track bus location');
    }

    /**
     * Stop tracking
     */
    stopTracking() {
        if (!this.isTracking) return;

        this.isTracking = false;
        if (this.watchId) {
            navigator.geolocation.clearWatch(this.watchId);
            this.watchId = null;
        }

        console.log('🛑 Stopped crowd tracking');
        this.showNotification('Tracking Stopped', 'Thank you for contributing!');
    }

    /**
     * Handle GPS position update
     */
    handlePosition(position) {
        const { latitude, longitude, accuracy, speed, heading } = position.coords;
        const timestamp = position.timestamp;

        // Filter poor accuracy
        if (accuracy > this.config.minAccuracy) {
            console.log(`⚠️ Poor GPS accuracy: ${accuracy}m`);
            return;
        }

        // Convert speed from m/s to km/h
        const speedKmh = speed ? speed * 3.6 : 0;

        // Create location data
        const locationData = {
            latitude,
            longitude,
            accuracy,
            speed: speedKmh,
            heading: heading || this.calculateBearing(),
            timestamp,
            detectedInBus: false,
            matchedRoute: null
        };

        // Add to movement history
        this.movementHistory.push(locationData);
        if (this.movementHistory.length > 20) {
            this.movementHistory.shift(); // Keep last 20 points
        }

        // Detect if user is in a moving bus
        const inBus = this.detectBusMovement(locationData);
        locationData.detectedInBus = inBus;

        if (inBus) {
            console.log(`🚌 Detected in bus! Speed: ${speedKmh.toFixed(1)} km/h`);
            
            // Try to match to a route
            this.matchToRoute(locationData);
            
            // Send to server or queue offline
            this.sendLocationData(locationData);
        }

        this.lastPosition = locationData;
    }

    /**
     * Detect if user is inside a moving bus
     * SIMPLIFIED FOR PROTOTYPE: Just check speed threshold
     */
    detectBusMovement(current) {
        const speed = current.speed;

        // Simple speed check for prototype
        if (speed < this.config.speedThreshold || speed > this.config.maxSpeed) {
            return false;
        }

        // For prototype: If speed is good, consider it as in bus
        // In production, add more sophisticated checks
        return true;
    }

    /**
     * Match location to known bus route
     */
    async matchToRoute(locationData) {
        try {
            const response = await fetch('/api/match-route/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.getCsrfToken()
                },
                body: JSON.stringify({
                    latitude: locationData.latitude,
                    longitude: locationData.longitude,
                    tolerance: this.config.mapMatchTolerance
                })
            });

            if (response.ok) {
                const data = await response.json();
                if (data.matched) {
                    locationData.matchedRoute = data.route_id;
                    this.currentBusId = data.bus_id;
                    console.log(`✅ Matched to route: ${data.route_name}`);
                }
            }
        } catch (error) {
            console.log('Offline - will sync later');
        }
    }

    /**
     * Send location data to server
     */
    async sendLocationData(locationData) {
        const payload = {
            latitude: locationData.latitude,
            longitude: locationData.longitude,
            speed: locationData.speed,
            heading: locationData.heading,
            accuracy: locationData.accuracy,
            timestamp: locationData.timestamp,
            detected_in_bus: locationData.detectedInBus,
            bus_id: this.busId,  // Use bus_id directly
            source: 'crowd'
        };

        try {
            const response = await fetch('/api/crowd-location/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.getCsrfToken()
                },
                body: JSON.stringify(payload)
            });

            if (response.ok) {
                console.log('📤 Location sent to server');
            }
        } catch (error) {
            // Queue for later sync
            this.offlineQueue.push(payload);
            console.log('📦 Queued for offline sync');
            
            // Store in IndexedDB
            this.saveToIndexedDB(payload);
        }
    }

    /**
     * Sync offline data when connection returns
     */
    async syncOfflineData() {
        if (this.offlineQueue.length === 0) return;

        console.log(`📡 Syncing ${this.offlineQueue.length} offline records...`);

        const queue = [...this.offlineQueue];
        this.offlineQueue = [];

        try {
            const response = await fetch('/api/crowd-location/bulk/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.getCsrfToken()
                },
                body: JSON.stringify({ 
                    locations: queue,
                    bus_id: this.busId  // Include bus_id in bulk upload
                })
            });

            if (response.ok) {
                console.log('✅ Offline data synced');
                this.clearIndexedDB();
            }
        } catch (error) {
            // Put back in queue
            this.offlineQueue = [...queue, ...this.offlineQueue];
        }
    }

    /**
     * Calculate bearing between two points
     */
    calculateBearing() {
        if (this.movementHistory.length < 2) return 0;

        const prev = this.movementHistory[this.movementHistory.length - 2];
        const curr = this.lastPosition;

        const lat1 = prev.latitude * Math.PI / 180;
        const lat2 = curr.latitude * Math.PI / 180;
        const dLon = (curr.longitude - prev.longitude) * Math.PI / 180;

        const y = Math.sin(dLon) * Math.cos(lat2);
        const x = Math.cos(lat1) * Math.sin(lat2) -
                  Math.sin(lat1) * Math.cos(lat2) * Math.cos(dLon);

        const bearing = Math.atan2(y, x) * 180 / Math.PI;
        return (bearing + 360) % 360;
    }

    /**
     * Count stops in movement history
     */
    countStops(history) {
        let stopCount = 0;
        for (let i = 1; i < history.length; i++) {
            if (history[i].speed < 5 && history[i-1].speed >= 5) {
                stopCount++;
            }
        }
        return stopCount;
    }

    /**
     * Calculate variance
     */
    calculateVariance(values) {
        const mean = values.reduce((a, b) => a + b) / values.length;
        const variance = values.reduce((sum, val) => sum + Math.pow(val - mean, 2), 0) / values.length;
        return variance;
    }

    /**
     * Handle geolocation errors
     */
    handleError(error) {
        console.error('Geolocation error:', error.message);
        switch(error.code) {
            case error.PERMISSION_DENIED:
                alert('Please enable location permissions to use crowd tracking');
                break;
            case error.POSITION_UNAVAILABLE:
                console.log('GPS unavailable, will retry...');
                break;
            case error.TIMEOUT:
                console.log('GPS timeout, will retry...');
                break;
        }
    }

    /**
     * Save to IndexedDB for offline persistence
     */
    async saveToIndexedDB(data) {
        if (!window.indexedDB) return;

        const request = indexedDB.open('CrowdTracker', 1);
        
        request.onupgradeneeded = (event) => {
            const db = event.target.result;
            if (!db.objectStoreNames.contains('locations')) {
                db.createObjectStore('locations', { keyPath: 'timestamp' });
            }
        };

        request.onsuccess = (event) => {
            const db = event.target.result;
            const transaction = db.transaction(['locations'], 'readwrite');
            const store = transaction.objectStore('locations');
            store.add(data);
        };
    }

    /**
     * Clear IndexedDB after sync
     */
    async clearIndexedDB() {
        if (!window.indexedDB) return;

        const request = indexedDB.open('CrowdTracker', 1);
        request.onsuccess = (event) => {
            const db = event.target.result;
            const transaction = db.transaction(['locations'], 'readwrite');
            const store = transaction.objectStore('locations');
            store.clear();
        };
    }

    /**
     * Show notification
     */
    showNotification(title, body) {
        if ('Notification' in window && Notification.permission === 'granted') {
            new Notification(title, { body, icon: '/static/core/img/icon-192.png' });
        }
    }

    /**
     * Get CSRF token
     */
    getCsrfToken() {
        return document.querySelector('[name=csrfmiddlewaretoken]')?.value || '';
    }

    /**
     * Request notification permission
     */
    async requestNotificationPermission() {
        if ('Notification' in window && Notification.permission === 'default') {
            await Notification.requestPermission();
        }
    }
}

// Don't auto-initialize - let the page create instance with bus_id
// Expose class globally
window.CrowdTracker = CrowdTracker;
    await crowdTracker.requestNotificationPermission();
});
