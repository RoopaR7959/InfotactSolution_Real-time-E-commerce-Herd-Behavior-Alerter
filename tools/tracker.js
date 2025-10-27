/**
 * Herd Behavior Tracker - Lightweight JavaScript Event Tracker
 * 
 * Usage:
 * 1. Include this script in your HTML:
 *    <script src="tracker.js"></script>
 * 
 * 2. Initialize the tracker:
 *    const tracker = new HerdTracker('http://localhost:3000/track');
 * 
 * 3. Track events:
 *    tracker.trackView('product-123', { price: 299.99, category: 'electronics' });
 *    tracker.trackAddToCart('product-123', { price: 299.99 });
 *    tracker.trackPurchase('product-123', { price: 299.99 });
 */

class HerdTracker {
    constructor(collectorUrl, options = {}) {
        this.collectorUrl = collectorUrl;
        this.userId = options.userId || this.generateUserId();
        this.sessionId = options.sessionId || this.generateSessionId();
        this.debug = options.debug || false;
        this.useBeacon = options.useBeacon !== false; // Default true
        
        if (this.debug) {
            console.log('[HerdTracker] Initialized', {
                collectorUrl,
                userId: this.userId,
                sessionId: this.sessionId
            });
        }
    }

    /**
     * Track a product view event
     */
    trackView(productId, data = {}) {
        return this.trackEvent('view_product', productId, data);
    }

    /**
     * Track an add to cart event
     */
    trackAddToCart(productId, data = {}) {
        return this.trackEvent('add_to_cart', productId, data);
    }

    /**
     * Track a purchase event
     */
    trackPurchase(productId, data = {}) {
        return this.trackEvent('purchase', productId, data);
    }

    /**
     * Generic event tracking method
     */
    async trackEvent(eventType, productId, additionalData = {}) {
        const event = {
            event_id: this.generateUUID(),
            event_type: eventType,
            user_id: this.userId,
            session_id: this.sessionId,
            product_id: productId,
            timestamp: new Date().toISOString(),
            category: additionalData.category || 'uncategorized',
            price: additionalData.price || 0,
            metadata: {
                page: additionalData.page || window.location.pathname,
                referrer: additionalData.referrer || document.referrer || 'direct',
                ...additionalData.metadata
            }
        };

        if (this.debug) {
            console.log('[HerdTracker] Tracking event:', event);
        }

        try {
            // Use sendBeacon for reliability (especially on page unload)
            if (this.useBeacon && navigator.sendBeacon) {
                const blob = new Blob([JSON.stringify(event)], { type: 'application/json' });
                const success = navigator.sendBeacon(this.collectorUrl, blob);
                
                if (this.debug) {
                    console.log('[HerdTracker] Beacon sent:', success);
                }
                
                return success;
            } else {
                // Fallback to fetch
                const response = await fetch(this.collectorUrl, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(event),
                    keepalive: true // Keep request alive even if page unloads
                });

                if (this.debug) {
                    console.log('[HerdTracker] Fetch response:', response.status);
                }

                return response.ok;
            }
        } catch (error) {
            if (this.debug) {
                console.error('[HerdTracker] Error tracking event:', error);
            }
            return false;
        }
    }

    /**
     * Track multiple events in batch
     */
    async trackBatch(events) {
        const enrichedEvents = events.map(event => ({
            event_id: this.generateUUID(),
            user_id: this.userId,
            session_id: this.sessionId,
            timestamp: new Date().toISOString(),
            ...event
        }));

        try {
            const response = await fetch(this.collectorUrl.replace('/track', '/track/batch'), {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ events: enrichedEvents }),
                keepalive: true
            });

            if (this.debug) {
                console.log('[HerdTracker] Batch response:', response.status);
            }

            return response.ok;
        } catch (error) {
            if (this.debug) {
                console.error('[HerdTracker] Error tracking batch:', error);
            }
            return false;
        }
    }

    /**
     * Generate a unique user ID (anonymous)
     */
    generateUserId() {
        // Try to get from localStorage for persistence
        let userId = localStorage.getItem('herd_user_id');
        if (!userId) {
            userId = `anon-${Math.floor(Math.random() * 1000000)}`;
            localStorage.setItem('herd_user_id', userId);
        }
        return userId;
    }

    /**
     * Generate a session ID
     */
    generateSessionId() {
        // Try to get from sessionStorage
        let sessionId = sessionStorage.getItem('herd_session_id');
        if (!sessionId) {
            sessionId = `sess-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
            sessionStorage.setItem('herd_session_id', sessionId);
        }
        return sessionId;
    }

    /**
     * Generate UUID v4
     */
    generateUUID() {
        return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
            const r = Math.random() * 16 | 0;
            const v = c === 'x' ? r : (r & 0x3 | 0x8);
            return v.toString(16);
        });
    }

    /**
     * Set custom user ID
     */
    setUserId(userId) {
        this.userId = userId;
        localStorage.setItem('herd_user_id', userId);
    }

    /**
     * Get current user ID
     */
    getUserId() {
        return this.userId;
    }

    /**
     * Get current session ID
     */
    getSessionId() {
        return this.sessionId;
    }
}

// Auto-tracking helpers (optional)
class AutoTracker {
    constructor(tracker, options = {}) {
        this.tracker = tracker;
        this.options = {
            trackClicks: options.trackClicks !== false,
            trackPageViews: options.trackPageViews !== false,
            productSelector: options.productSelector || '[data-product-id]',
            ...options
        };

        this.init();
    }

    init() {
        if (this.options.trackPageViews) {
            this.trackPageView();
        }

        if (this.options.trackClicks) {
            this.setupClickTracking();
        }
    }

    trackPageView() {
        // Track page view for products on the page
        document.addEventListener('DOMContentLoaded', () => {
            const products = document.querySelectorAll(this.options.productSelector);
            products.forEach(element => {
                const productId = element.dataset.productId;
                const price = parseFloat(element.dataset.price) || 0;
                const category = element.dataset.category || 'uncategorized';

                if (productId) {
                    this.tracker.trackView(productId, { price, category });
                }
            });
        });
    }

    setupClickTracking() {
        document.addEventListener('click', (e) => {
            const target = e.target.closest('[data-track-action]');
            if (!target) return;

            const action = target.dataset.trackAction;
            const productId = target.dataset.productId;
            const price = parseFloat(target.dataset.price) || 0;
            const category = target.dataset.category || 'uncategorized';

            if (!productId) return;

            switch (action) {
                case 'view':
                    this.tracker.trackView(productId, { price, category });
                    break;
                case 'add_to_cart':
                    this.tracker.trackAddToCart(productId, { price, category });
                    break;
                case 'purchase':
                    this.tracker.trackPurchase(productId, { price, category });
                    break;
            }
        });
    }
}

// Export for use in modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { HerdTracker, AutoTracker };
}
