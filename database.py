# database.py (updated)
from pymongo import MongoClient
from pymongo.server_api import ServerApi
import os

# MongoDB connection string - ADD tlsAllowInvalidCertificates
MONGODB_URI = "mongodb+srv://ticketbooking:Baji583@cluster0.s9hofae.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0&tlsAllowInvalidCertificates=true"

# Database and collection names
DB_NAME = "travel_booking_db"
ROUTES_COLLECTION = "routes"
BOOKINGS_COLLECTION = "bookings"
TICKETS_COLLECTION = "tickets"

def get_database():
    """Create and return a MongoDB database connection"""
    try:
        client = MongoClient(MONGODB_URI, server_api=ServerApi('1'))
        # Send a ping to confirm a successful connection
        client.admin.command('ping')
        print("Pinged your deployment. You successfully connected to MongoDB!")
        return client[DB_NAME]
    except Exception as e:
        print(f"Error connecting to MongoDB: {e}")
        # Fallback to local database or continue without connection
        return None

def get_routes_collection():
    """Return the routes collection"""
    db = get_database()
    if db is None:
        # Handle connection failure gracefully
        return None
    return db[ROUTES_COLLECTION]

def get_bookings_collection():
    """Return the bookings collection"""
    db = get_database()
    if db is None:
        return None
    return db[BOOKINGS_COLLECTION]

def get_tickets_collection():
    """Return the tickets collection"""
    db = get_database()
    if db is None:
        return None
    return db[TICKETS_COLLECTION]

