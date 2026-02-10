document.addEventListener('DOMContentLoaded', () => {
    // Initialize Map
    const map = L.map('map').setView([39.8283, -98.5795], 4); // Center of USA

    // Add Dark Mode Tile Layer
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
        subdomains: 'abcd',
        maxZoom: 19
    }).addTo(map);

    let routeLayer = null;
    let markers = [];

    // DOM Elements
    const form = document.getElementById('routeForm');
    const calculateBtn = document.getElementById('calculateBtn');
    const btnText = calculateBtn.querySelector('.btn-text');
    const spinner = calculateBtn.querySelector('.spinner');
    const errorMessage = document.getElementById('error-message');
    const resultsPanel = document.getElementById('results-panel');
    const totalDistanceEl = document.getElementById('totalDistance');
    const totalCostEl = document.getElementById('totalCost');
    const fuelStopsList = document.getElementById('fuelStopsList');

    // Handle Form Submission
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const start = document.getElementById('startLocation').value;
        const end = document.getElementById('endLocation').value;

        // UI State: Loading
        setLoading(true);
        clearError();
        clearMap();
        resultsPanel.classList.add('hidden');

        try {
            const response = await fetch('/api/route/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken') // Function to get CSRF
                },
                body: JSON.stringify({
                    start_location: start,
                    end_location: end
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Failed to calculate route');
            }

            // Success: Render Map & Results
            renderRoute(data);
            renderResults(data);
            setLoading(false);

        } catch (error) {
            showError(error.message);
            setLoading(false);
        }
    });

    // Helper: Render Route on Map
    function renderRoute(data) {
        if (!data.route_map || !data.route_map.geometry) return;

        // Swap Lon/Lat for Leaflet (OSRM returns [lon, lat], Leaflet wants [lat, lon])
        const latLngs = data.route_map.geometry.coordinates.map(coord => [coord[1], coord[0]]);

        // Draw Polyline
        routeLayer = L.polyline(latLngs, {
            color: '#6366f1',
            weight: 5,
            opacity: 0.8,
            smoothFactor: 1
        }).addTo(map);

        // Fit Map to Route
        map.fitBounds(routeLayer.getBounds(), { padding: [50, 50] });

        // Add Start/End Markers
        const startMarker = L.marker(latLngs[0]).addTo(map).bindPopup('Start: ' + data.start_location);
        const endMarker = L.marker(latLngs[latLngs.length - 1]).addTo(map).bindPopup('End: ' + data.end_location);
        markers.push(startMarker, endMarker);

        // Add Fuel Stop Markers
        if (data.fuel_stops && data.fuel_stops.length > 0) {
            data.fuel_stops.forEach(stop => {
                const stopMarker = L.circleMarker([stop.latitude, stop.longitude], {
                    radius: 6,
                    fillColor: '#10b981',
                    color: '#fff',
                    weight: 2,
                    opacity: 1,
                    fillOpacity: 0.8
                }).addTo(map);

                stopMarker.bindPopup(`
                    <b>${stop.station_name}</b><br>
                    Price: $${stop.fuel_price_per_gallon}/gal<br>
                    Cost: $${stop.cost_at_stop}
                `);
                markers.push(stopMarker);
            });
        }
    }

    // Helper: Render Side Panel Results
    function renderResults(data) {
        resultsPanel.classList.remove('hidden');

        totalDistanceEl.textContent = `${data.total_distance_miles} miles`;
        totalCostEl.textContent = `$${data.estimated_total_fuel_cost}`;

        fuelStopsList.innerHTML = ''; // Clear previous

        if (data.fuel_stops.length === 0) {
            fuelStopsList.innerHTML = '<div class="empty-state">No fuel stops needed for this route.</div>';
        } else {
            data.fuel_stops.forEach(stop => {
                const div = document.createElement('div');
                div.className = 'stop-card';
                div.innerHTML = `
                    <div class="stop-header">
                        <span class="stop-name text-white">${stop.stop_number}. ${stop.station_name}</span>
                        <span class="stop-price">$${stop.fuel_price_per_gallon}</span>
                    </div>
                    <div class="stop-details">
                        <span>Fill: ${stop.gallons_purchased} gal</span>
                        <span>Cost: $${stop.cost_at_stop}</span>
                    </div>
                `;
                fuelStopsList.appendChild(div);
            });
        }
    }

    // Helper: Clear Map
    function clearMap() {
        if (routeLayer) map.removeLayer(routeLayer);
        markers.forEach(m => map.removeLayer(m));
        markers = [];
    }

    // UI Helpers
    function setLoading(isLoading) {
        if (isLoading) {
            calculateBtn.disabled = true;
            btnText.textContent = 'Calculating...';
            spinner.classList.remove('hidden');
        } else {
            calculateBtn.disabled = false;
            btnText.textContent = 'Calculate Route';
            spinner.classList.add('hidden');
        }
    }

    function showError(msg) {
        errorMessage.textContent = msg;
        errorMessage.classList.remove('hidden');
    }

    function clearError() {
        errorMessage.classList.add('hidden');
        errorMessage.textContent = '';
    }

    // CSRF Token Helper for Django
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                // Does this cookie string begin with the name we want?
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
});
