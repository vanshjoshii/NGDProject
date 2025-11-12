import os
import random
from datetime import datetime, timedelta

from dotenv import load_dotenv
from faker import Faker
from pymongo import MongoClient

# Initialize Faker
fake = Faker()

# Load environment variables
load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")

# --- Configuration ---
NUM_BUSES = 50
NUM_ROUTES = 20
NUM_TRIPS = 5000
START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2024, 12, 31)

def seed_data():
    """
    Connects to MongoDB, clears existing data, and seeds new large-scale data.
    """
    try:
        client = MongoClient(MONGO_URI)
        db = client.smartbus
        print("Successfully connected to MongoDB.")
    except Exception as e:
        print(f"Error connecting to MongoDB: {e}")
        return

    # --- Clear Existing Data ---
    print("Dropping existing collections to clear all data and indexes...")
    db.buses.drop()
    db.routes.drop()
    db.trips.drop()
    print("Collections dropped.")

    # --- Seed Buses ---
    buses = []
    bus_models = ["Volvo 9400", "Mercedes-Benz Tourismo", "Scania Metrolink", "MAN Lion's Coach", "TATA Marcopolo"]
    for i in range(NUM_BUSES):
        bus = {
            "bus_number": f"BUS-{101 + i}",
            "capacity": random.choice([45, 50, 55]),
            "model": random.choice(bus_models)
        }
        buses.append(bus)
    print(f"Generated {len(buses)} buses...")
    result = db.buses.insert_many(buses)
    bus_ids = result.inserted_ids
    print(f"Inserted {len(bus_ids)} buses into the database.")

    # --- Seed Routes ---
    routes = []
    for _ in range(NUM_ROUTES):
        start_point = fake.city()
        end_point = fake.city()
        while start_point == end_point:
            end_point = fake.city()
        route = {
            "route_name": f"{start_point.split(' ')[0]}-{end_point.split(' ')[0]} Express",
            "start_point": start_point,
            "end_point": end_point,
            "distance_km": random.randint(50, 500)
        }
        routes.append(route)
    print(f"\nGenerated {len(routes)} routes...")
    result = db.routes.insert_many(routes)
    route_ids = result.inserted_ids
    print(f"Inserted {len(route_ids)} routes into the database.")

    # --- Seed Trips ---
    trips = []
    time_delta = END_DATE - START_DATE
    for _ in range(NUM_TRIPS):
        random_days = random.randint(0, time_delta.days)
        trip_date = START_DATE + timedelta(days=random_days)
        
        # Ensure we have bus_ids and route_ids to choose from
        if not bus_ids or not route_ids:
            print("Cannot create trips without buses and routes.")
            break

        chosen_bus_id = random.choice(bus_ids)
        bus_capacity = db.buses.find_one({"_id": chosen_bus_id})["capacity"]

        trip = {
            "bus_id": chosen_bus_id,
            "route_id": random.choice(route_ids),
            "trip_date": trip_date.strftime("%Y-%m-%d"),
            "passengers": random.randint(int(bus_capacity * 0.4), bus_capacity), # 40% to 100% capacity
            "revenue": round(random.uniform(5000.0, 25000.0), 2)
        }
        trips.append(trip)
    
    print(f"\nGenerated {len(trips)} trips...")
    if trips:
        db.trips.insert_many(trips)
        print(f"Inserted {len(trips)} trips into the database.")

    print("\nDatabase seeding complete!")
    client.close()

if __name__ == "__main__":
    seed_data()
