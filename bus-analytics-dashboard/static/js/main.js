document.addEventListener('DOMContentLoaded', function() {
    const API_URL = 'http://127.0.0.1:5000/api';

    // Check which page we are on
    if (document.getElementById('passengers-per-route-chart')) {
        loadDashboard();
    }

    if (document.getElementById('add-bus-form')) {
        loadManagePage();
    }

    async function fetchData(endpoint) {
        try {
            const response = await fetch(`${API_URL}/${endpoint}`);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return await response.json();
        } catch (error) {
            console.error(`Could not fetch ${endpoint}:`, error);
            return [];
        }
    }

    async function postData(endpoint, data) {
        try {
            const response = await fetch(`${API_URL}/${endpoint}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data),
            });
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return await response.json();
        } catch (error) {
            console.error(`Could not post to ${endpoint}:`, error);
            return null;
        }
    }

    async function loadDashboard() {
        const summary = await fetchData('summary');
        const trips = await fetchData('trips');
        const routes = await fetchData('routes');
        const buses = await fetchData('buses');

        // Populate summary cards
        document.getElementById('total-buses').textContent = summary.total_buses || 0;
        document.getElementById('total-routes').textContent = summary.total_routes || 0;
        document.getElementById('total-trips').textContent = summary.total_trips || 0;
        document.getElementById('total-passengers').textContent = summary.total_passengers || 0;

        // Create maps for easy lookup
        const routeMap = new Map(routes.map(r => [r._id, r.route_name]));
        const busMap = new Map(buses.map(b => [b._id, b.bus_number]));

        // Process data for charts
        const passengersPerRoute = {};
        const tripsPerBus = {};

        trips.forEach(trip => {
            // Passengers per route
            const routeName = routeMap.get(trip.route_id) || 'Unknown Route';
            passengersPerRoute[routeName] = (passengersPerRoute[routeName] || 0) + trip.passengers;

            // Trips per bus
            const busNumber = busMap.get(trip.bus_id) || 'Unknown Bus';
            tripsPerBus[busNumber] = (tripsPerBus[busNumber] || 0) + 1;
        });

        // Render charts
        renderChart('passengers-per-route-chart', 'bar', Object.keys(passengersPerRoute), Object.values(passengersPerRoute), 'Passengers');
        renderChart('trips-per-bus-chart', 'doughnut', Object.keys(tripsPerBus), Object.values(tripsPerBus), 'Trips');
    }

    function renderChart(canvasId, type, labels, data, label) {
        const ctx = document.getElementById(canvasId).getContext('2d');
        new Chart(ctx, {
            type: type,
            data: {
                labels: labels,
                datasets: [{
                    label: label,
                    data: data,
                    backgroundColor: [
                        'rgba(255, 99, 132, 0.2)',
                        'rgba(54, 162, 235, 0.2)',
                        'rgba(255, 206, 86, 0.2)',
                        'rgba(75, 192, 192, 0.2)',
                        'rgba(153, 102, 255, 0.2)',
                        'rgba(255, 159, 64, 0.2)'
                    ],
                    borderColor: [
                        'rgba(255, 99, 132, 1)',
                        'rgba(54, 162, 235, 1)',
                        'rgba(255, 206, 86, 1)',
                        'rgba(75, 192, 192, 1)',
                        'rgba(153, 102, 255, 1)',
                        'rgba(255, 159, 64, 1)'
                    ],
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                scales: type === 'bar' ? { y: { beginAtZero: true } } : {}
            }
        });
    }

    async function loadManagePage() {
        const buses = await fetchData('buses');
        const routes = await fetchData('routes');

        const busSelect = document.getElementById('trip-bus');
        const routeSelect = document.getElementById('trip-route');

        buses.forEach(bus => {
            const option = document.createElement('option');
            option.value = bus._id;
            option.textContent = `${bus.bus_number} (${bus.model})`;
            busSelect.appendChild(option);
        });

        routes.forEach(route => {
            const option = document.createElement('option');
            option.value = route._id;
            option.textContent = route.route_name;
            routeSelect.appendChild(option);
        });

        // Form submission handlers
        document.getElementById('add-bus-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const data = {
                bus_number: document.getElementById('bus-number').value,
                capacity: document.getElementById('capacity').value,
                model: document.getElementById('model').value,
            };
            const result = await postData('buses', data);
            if (result) alert('Bus added!');
            e.target.reset();
        });

        document.getElementById('add-route-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const data = {
                route_name: document.getElementById('route-name').value,
                start_point: document.getElementById('start-point').value,
                end_point: document.getElementById('end-point').value,
            };
            const result = await postData('routes', data);
            if (result) alert('Route added!');
            e.target.reset();
        });

        document.getElementById('add-trip-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const data = {
                bus_id: document.getElementById('trip-bus').value,
                route_id: document.getElementById('trip-route').value,
                trip_date: document.getElementById('trip-date').value,
                passengers: document.getElementById('passengers').value,
            };
            const result = await postData('trips', data);
            if (result) alert('Trip added!');
            e.target.reset();
        });
    }
});