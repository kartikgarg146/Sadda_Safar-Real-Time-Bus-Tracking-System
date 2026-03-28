/**
 * Service Worker for PWA
 * Handles offline caching and background sync
 */

const CACHE_NAME = 'saddasafar-v1';
const OFFLINE_URL = '/offline/';

// Files to cache for offline use
const urlsToCache = [
    '/',
    '/static/core/css/style.css',
    '/static/core/js/crowd-tracker.js',
    '/static/core/img/icon-192.png',
    '/static/core/img/icon-512.png',
    OFFLINE_URL
];

// Install event - cache resources
self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then((cache) => {
                console.log('Opened cache');
                return cache.addAll(urlsToCache);
            })
    );
    self.skipWaiting();
});

// Activate event - clean old caches
self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((cacheNames) => {
            return Promise.all(
                cacheNames.map((cacheName) => {
                    if (cacheName !== CACHE_NAME) {
                        console.log('Deleting old cache:', cacheName);
                        return caches.delete(cacheName);
                    }
                })
            );
        })
    );
    self.clients.claim();
});

// Fetch event - serve from cache when offline
self.addEventListener('fetch', (event) => {
    // Skip cross-origin requests
    if (!event.request.url.startsWith(self.location.origin)) {
        return;
    }

    // API requests - network first, cache fallback
    if (event.request.url.includes('/api/')) {
        // Special handling for location updates - queue on failure
        if (event.request.method === 'POST' && event.request.url.includes('/api/update-location/')) {
            event.respondWith(
                fetch(event.request.clone())
                    .then((response) => {
                        console.log('✅ Location sent successfully');
                        return response;
                    })
                    .catch((error) => {
                        console.error('❌ Network failed for location update:', error);
                        
                        // Store failed request in IndexedDB for background sync
                        return event.request.clone().text().then(body => {
                            const data = JSON.parse(body);
                            return storeFailedLocationUpdate(data).then(() => {
                                // Register background sync
                                return self.registration.sync.register('sync-driver-locations');
                            }).then(() => {
                                // Return queued response
                                return new Response(
                                    JSON.stringify({ 
                                        success: false, 
                                        queued: true,
                                        message: 'Queued for background sync - will retry when online' 
                                    }),
                                    { 
                                        status: 202, 
                                        headers: { 'Content-Type': 'application/json' } 
                                    }
                                );
                            });
                        }).catch(err => {
                            console.error('Failed to queue location:', err);
                            return new Response(
                                JSON.stringify({ success: false, error: 'Failed to queue' }),
                                { status: 500, headers: { 'Content-Type': 'application/json' } }
                            );
                        });
                    })
            );
            return;
        }
        
        // Other API requests
        event.respondWith(
            fetch(event.request)
                .then((response) => {
                    // Clone and cache successful responses
                    if (response.status === 200) {
                        const responseClone = response.clone();
                        caches.open(CACHE_NAME).then((cache) => {
                            cache.put(event.request, responseClone);
                        });
                    }
                    return response;
                })
                .catch(() => {
                    // Return cached version if offline
                    return caches.match(event.request);
                })
        );
        return;
    }

    // Static assets - cache first, network fallback
    event.respondWith(
        caches.match(event.request)
            .then((response) => {
                if (response) {
                    return response;
                }

                return fetch(event.request)
                    .then((response) => {
                        // Cache new resources
                        if (response.status === 200) {
                            const responseClone = response.clone();
                            caches.open(CACHE_NAME).then((cache) => {
                                cache.put(event.request, responseClone);
                            });
                        }
                        return response;
                    })
                    .catch(() => {
                        // Return offline page for navigation requests
                        if (event.request.mode === 'navigate') {
                            return caches.match(OFFLINE_URL);
                        }
                    });
            })
    );
});

// Background sync for offline data
self.addEventListener('sync', (event) => {
    if (event.tag === 'sync-crowd-data') {
        event.waitUntil(syncCrowdData());
    }
    
    if (event.tag === 'sync-driver-locations') {
        console.log('🔄 Background sync triggered for driver locations');
        event.waitUntil(syncDriverLocations());
    }
});

// Sync driver location updates
async function syncDriverLocations() {
    console.log('📤 Syncing failed driver location updates...');
    
    try {
        const db = await openDriverLocationDB();
        const tx = db.transaction('failed_locations', 'readwrite');
        const store = tx.objectStore('failed_locations');
        const allRequests = await getAllFromStore(store);
        
        if (allRequests.length === 0) {
            console.log('✅ No failed location updates to sync');
            return;
        }
        
        console.log(`📦 Found ${allRequests.length} failed location updates`);
        
        let successCount = 0;
        let failCount = 0;
        
        for (const record of allRequests) {
            try {
                const response = await fetch('/api/update-location/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(record.data)
                });
                
                if (response.ok) {
                    // Success! Delete from IndexedDB
                    const deleteTx = db.transaction('failed_locations', 'readwrite');
                    const deleteStore = deleteTx.objectStore('failed_locations');
                    await deleteFromStore(deleteStore, record.id);
                    successCount++;
                    console.log('✅ Synced location update:', record.id);
                } else {
                    // Failed, increment retry count
                    record.retries = (record.retries || 0) + 1;
                    if (record.retries < 10) {
                        const updateTx = db.transaction('failed_locations', 'readwrite');
                        const updateStore = updateTx.objectStore('failed_locations');
                        await putToStore(updateStore, record);
                        failCount++;
                        console.log('⚠️ Retry failed, will try again:', record.id);
                    } else {
                        // Too many retries, delete
                        const deleteTx = db.transaction('failed_locations', 'readwrite');
                        const deleteStore = deleteTx.objectStore('failed_locations');
                        await deleteFromStore(deleteStore, record.id);
                        console.log('❌ Max retries reached, deleting:', record.id);
                    }
                }
            } catch (error) {
                console.error('❌ Sync failed for location update:', record.id, error);
                failCount++;
                // Keep in queue for next sync
                record.retries = (record.retries || 0) + 1;
                if (record.retries < 10) {
                    const updateTx = db.transaction('failed_locations', 'readwrite');
                    const updateStore = updateTx.objectStore('failed_locations');
                    await putToStore(updateStore, record);
                }
            }
        }
        
        console.log(`✅ Background sync complete: ${successCount} success, ${failCount} failed/queued`);
        
    } catch (error) {
        console.error('❌ Background sync error:', error);
        throw error; // Will trigger retry
    }
}

// Store failed location update
async function storeFailedLocationUpdate(data) {
    const db = await openDriverLocationDB();
    const tx = db.transaction('failed_locations', 'readwrite');
    const store = tx.objectStore('failed_locations');
    
    await addToStore(store, {
        data: data,
        timestamp: Date.now(),
        retries: 0
    });
    
    console.log('💾 Stored failed location update in IndexedDB');
}

// Open driver location IndexedDB
function openDriverLocationDB() {
    return new Promise((resolve, reject) => {
        const request = indexedDB.open('DriverLocationDB', 1);
        
        request.onerror = () => reject(request.error);
        request.onsuccess = () => resolve(request.result);
        
        request.onupgradeneeded = (event) => {
            const db = event.target.result;
            if (!db.objectStoreNames.contains('failed_locations')) {
                const store = db.createObjectStore('failed_locations', { 
                    keyPath: 'id', 
                    autoIncrement: true 
                });
                store.createIndex('timestamp', 'timestamp', { unique: false });
                store.createIndex('retries', 'retries', { unique: false });
            }
        };
    });
}

// Helper functions for IndexedDB operations
function getAllFromStore(store) {
    return new Promise((resolve, reject) => {
        const request = store.getAll();
        request.onsuccess = () => resolve(request.result);
        request.onerror = () => reject(request.error);
    });
}

function addToStore(store, data) {
    return new Promise((resolve, reject) => {
        const request = store.add(data);
        request.onsuccess = () => resolve(request.result);
        request.onerror = () => reject(request.error);
    });
}

function putToStore(store, data) {
    return new Promise((resolve, reject) => {
        const request = store.put(data);
        request.onsuccess = () => resolve(request.result);
        request.onerror = () => reject(request.error);
    });
}

function deleteFromStore(store, key) {
    return new Promise((resolve, reject) => {
        const request = store.delete(key);
        request.onsuccess = () => resolve();
        request.onerror = () => reject(request.error);
    });
}

async function syncCrowdData() {
    // Retrieve data from IndexedDB and sync to server
    const db = await openIndexedDB();
    const locations = await getAllLocations(db);
    
    if (locations.length > 0) {
        try {
            const response = await fetch('/api/crowd-location/bulk/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ locations })
            });

            if (response.ok) {
                await clearLocations(db);
                console.log('Background sync completed');
            }
        } catch (error) {
            console.error('Background sync failed:', error);
            throw error; // Retry sync
        }
    }
}

function openIndexedDB() {
    return new Promise((resolve, reject) => {
        const request = indexedDB.open('CrowdTracker', 1);
        request.onsuccess = () => resolve(request.result);
        request.onerror = () => reject(request.error);
    });
}

function getAllLocations(db) {
    return new Promise((resolve, reject) => {
        const transaction = db.transaction(['locations'], 'readonly');
        const store = transaction.objectStore('locations');
        const request = store.getAll();
        request.onsuccess = () => resolve(request.result);
        request.onerror = () => reject(request.error);
    });
}

function clearLocations(db) {
    return new Promise((resolve, reject) => {
        const transaction = db.transaction(['locations'], 'readwrite');
        const store = transaction.objectStore('locations');
        const request = store.clear();
        request.onsuccess = () => resolve();
        request.onerror = () => reject(request.error);
    });
}

// Push notifications (for future feature)
self.addEventListener('push', (event) => {
    const data = event.data ? event.data.json() : {};
    const title = data.title || 'SaddaSafar';
    const options = {
        body: data.body || 'New update available',
        icon: '/static/core/img/icon-192.png',
        badge: '/static/core/img/badge-72.png',
        data: data
    };

    event.waitUntil(
        self.registration.showNotification(title, options)
    );
});

// Notification click
self.addEventListener('notificationclick', (event) => {
    event.notification.close();
    event.waitUntil(
        clients.openWindow(event.notification.data.url || '/')
    );
});
