from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from models import Route, Booking
from database import get_database, get_routes_collection, get_bookings_collection, get_tickets_collection

from typing import List
import json
import os
import uuid
from bson import ObjectId
from datetime import datetime

app = FastAPI(title="Travel Booking API")

TICKET_DIR = "app/tickets"
os.makedirs(TICKET_DIR, exist_ok=True)

# MongoDB connection
db = get_database()
routes_collection = get_routes_collection()
bookings_collection = get_bookings_collection()
tickets_collection = get_tickets_collection()

def convert_objectid_to_str(data):
    """Convert ObjectId to string for JSON serialization"""
    if isinstance(data, list):
        return [{**item, '_id': str(item['_id'])} if '_id' in item else item for item in data]
    elif isinstance(data, dict) and '_id' in data:
        return {**data, '_id': str(data['_id'])}
    return data

@app.get("/routes", response_model=List[Route])
async def get_routes():
    routes = list(routes_collection.find({}))
    return convert_objectid_to_str(routes)

@app.get("/routes/search")
async def search_route(source: str, destination: str):
    route = routes_collection.find_one({
        "source": {"$regex": f"^{source}$", "$options": "i"},
        "destination": {"$regex": f"^{destination}$", "$options": "i"}
    })
    
    if route:
        if route["vehicle_available"]:
            return {"message": "Vehicle available. Proceed to booking."}
        else:
            return {"message": "No vehicles found in this route, please select another way."}
    raise HTTPException(status_code=404, detail="Route not found.")

@app.post("/routes", response_model=Route)
async def add_route(route: Route):
    # Check if route with same ID already exists
    existing_route = routes_collection.find_one({"id": route.id})
    if existing_route:
        raise HTTPException(status_code=400, detail="Route ID already exists")
    
    route_dict = route.dict()
    result = routes_collection.insert_one(route_dict)
    route_dict['_id'] = str(result.inserted_id)
    return route_dict

@app.put("/routes/{id}", response_model=Route)
async def update_route(id: int, route: Route):
    route_dict = route.dict()
    result = routes_collection.update_one(
        {"id": id},
        {"$set": route_dict}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Route not found")
    
    updated_route = routes_collection.find_one({"id": id})
    return convert_objectid_to_str(updated_route)

@app.delete("/routes/{id}")
async def delete_route(id: int):
    result = routes_collection.delete_one({"id": id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Route not found")
    return {"message": f"Route {id} deleted successfully"}

@app.post("/book")
async def book_ticket(booking: Booking):
    route = routes_collection.find_one({
        "source": {"$regex": f"^{booking.source}$", "$options": "i"},
        "destination": {"$regex": f"^{booking.destination}$", "$options": "i"}
    })
    
    if route:
        if route["vehicle_available"]:
            ticket_id = str(uuid.uuid4())[:8]
            ticket_data = {
                "ticket_id": ticket_id,
                "user_name": booking.user_name,
                "source": booking.source,
                "destination": booking.destination,
                "travel_date": booking.travel_date,
                "booking_date": datetime.now().isoformat()
            }
            
            # Save to MongoDB
            tickets_collection.insert_one(ticket_data.copy())
            
            # Also save to file (optional)
            ticket_path = os.path.join(TICKET_DIR, f"ticket_{ticket_id}.json")
            with open(ticket_path, "w") as f:
                json.dump(ticket_data, f, indent=4)
                
            return {
                "message": "Ticket booked successfully",
                "ticket_id": ticket_id,
                "download_url": f"/download-ticket/{ticket_id}"
            }
        else:
            return {"message": "No vehicles available on this route."}
    raise HTTPException(status_code=404, detail="Route not found")

@app.get("/download-ticket/{ticket_id}")
async def download_ticket(ticket_id: str):
    file_path = os.path.join(TICKET_DIR, f"ticket_{ticket_id}.json")
    if not os.path.exists(file_path):
        # Try to get from MongoDB if file doesn't exist
        ticket = tickets_collection.find_one({"ticket_id": ticket_id})
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")
        
        # Create the file from MongoDB data
        ticket_data = convert_objectid_to_str(ticket)
        with open(file_path, "w") as f:
            json.dump(ticket_data, f, indent=4)
    
    return FileResponse(file_path, media_type="application/json", filename=f"ticket_{ticket_id}.json")

@app.get("/bookings")
async def get_all_bookings():
    bookings = list(bookings_collection.find({}))
    return convert_objectid_to_str(bookings)

@app.get("/tickets")
async def get_all_tickets():
    tickets = list(tickets_collection.find({}))
    return convert_objectid_to_str(tickets)