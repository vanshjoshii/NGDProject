import os
from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from pymongo import MongoClient
from bson import ObjectId
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# --- Database Connection ---
MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client.smartbus

# --- HTML Routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/manage')
def manage():
    return render_template('manage.html')

# --- API Routes ---

# BUSES
@app.route('/api/buses', methods=['GET', 'POST'])
def handle_buses():
    if request.method == 'POST':
        data = request.get_json()
        db.buses.insert_one({
            "bus_number": data['bus_number'],
            "capacity": data['capacity'],
            "model": data['model']
        })
        return jsonify({"status": "success", "message": "Bus added"}), 201
    else:
        buses = list(db.buses.find())
        for bus in buses:
            bus['_id'] = str(bus['_id'])
        return jsonify(buses)

# ROUTES
@app.route('/api/routes', methods=['GET', 'POST'])
def handle_routes():
    if request.method == 'POST':
        data = request.get_json()
        db.routes.insert_one({
            "route_name": data['route_name'],
            "start_point": data['start_point'],
            "end_point": data['end_point']
        })
        return jsonify({"status": "success", "message": "Route added"}), 201
    else:
        routes = list(db.routes.find())
        for route in routes:
            route['_id'] = str(route['_id'])
        return jsonify(routes)

# TRIPS
@app.route('/api/trips', methods=['GET', 'POST'])
def handle_trips():
    if request.method == 'POST':
        data = request.get_json()
        db.trips.insert_one({
            "bus_id": ObjectId(data['bus_id']),
            "route_id": ObjectId(data['route_id']),
            "trip_date": data['trip_date'],
            "passengers": int(data['passengers'])
        })
        return jsonify({"status": "success", "message": "Trip added"}), 201
    else:
        trips = list(db.trips.find())
        for trip in trips:
            trip['_id'] = str(trip['_id'])
            trip['bus_id'] = str(trip['bus_id'])
            trip['route_id'] = str(trip['route_id'])
        return jsonify(trips)

# --- Analytics/Summary Route ---
@app.route('/api/summary', methods=['GET'])
def get_summary():
    total_buses = db.buses.count_documents({})
    total_routes = db.routes.count_documents({})
    total_trips = db.trips.count_documents({})
    
    # Passenger analytics
    pipeline = [
        {
            "$group": {
                "_id": None,
                "total_passengers": {"$sum": "$passengers"},
                "avg_passengers": {"$avg": "$passengers"}
            }
        }
    ]
    passenger_data = list(db.trips.aggregate(pipeline))
    
    summary = {
        "total_buses": total_buses,
        "total_routes": total_routes,
        "total_trips": total_trips,
        "total_passengers": passenger_data[0]['total_passengers'] if passenger_data else 0,
        "avg_passengers_per_trip": passenger_data[0]['avg_passengers'] if passenger_data else 0
    }
    return jsonify(summary)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
