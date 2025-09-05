import json
import os
import uuid
from functools import wraps
from datetime import datetime

# ==================== CONSTANTS ====================
DATA_FILE = "routes.json"
TICKET_DIR = "tickets.json"
os.makedirs(TICKET_DIR, exist_ok=True)

# ==================== DECORATORS ====================
def validate_json_file(func):
    """Decorator to validate JSON file existence and structure"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except FileNotFoundError:
            print(f"Data file {DATA_FILE} not found. Creating a new one.")
            with open(DATA_FILE, "w") as f:
                json.dump([], f)
            return func(*args, **kwargs)
        except json.JSONDecodeError:
            print(f"Corrupted or empty data file {DATA_FILE}. Resetting...")
            with open(DATA_FILE, "w") as f:
                json.dump([], f)
            return func(*args, **kwargs)
    return wrapper

def handle_file_operations(func):
    """Decorator to handle file operation exceptions"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except PermissionError:
            print("Permission denied. Check file access rights.")
        except IOError as e:
            print(f"I/O error occurred: {e}")
    return wrapper

# ==================== OOP CLASSES ====================
class Route:
    """Class representing a travel route"""
    def __init__(self, id, source, destination, vehicle_available=True):
        self.id = id
        self.source = source.title()
        self.destination = destination.title()
        self.vehicle_available = vehicle_available
    
    def to_dict(self):
        return {
            "id": self.id,
            "source": self.source,
            "destination": self.destination,
            "vehicle_available": self.vehicle_available
        }
    
    @classmethod
    def from_dict(cls, data):
        return cls(data["id"], data["source"], data["destination"], data["vehicle_available"])
    
    def __str__(self):
        status = "Available" if self.vehicle_available else "Not Available"
        return f"{self.id} - {self.source} -> {self.destination} | Status: {status}"

class Ticket:
    """Class representing a travel ticket"""
    def __init__(self, ticket_id, user_name, source, destination, travel_date):
        self.ticket_id = ticket_id
        self.user_name = user_name
        self.source = source.title()
        self.destination = destination.title()
        self.travel_date = travel_date
    
    def to_dict(self):
        return {
            "ticket_id": self.ticket_id,
            "user_name": self.user_name,
            "source": self.source,
            "destination": self.destination,
            "travel_date": self.travel_date
        }
    
    @classmethod
    def from_dict(cls, data):
        return cls(data["ticket_id"], data["user_name"], data["source"], 
                  data["destination"], data["travel_date"])
    
    def __str__(self):
        return f"Ticket {self.ticket_id}: {self.user_name} | {self.source} -> {self.destination} on {self.travel_date}"

class TravelBookingSystem:
    """Main class for the travel booking system"""
    
    def __init__(self):
        self.routes = self.load_routes()
    
    @handle_file_operations
    @validate_json_file
    def load_routes(self):
        """Load routes from JSON file"""
        with open(DATA_FILE, "r") as f:
            routes_data = json.load(f)
            return [Route.from_dict(route) for route in routes_data]
    
    @handle_file_operations
    def save_routes(self):
        """Save routes to JSON file"""
        routes_data = [route.to_dict() for route in self.routes]
        with open(DATA_FILE, "w") as f:
            json.dump(routes_data, f, indent=4)
    
    def add_route(self, source, destination, vehicle_available=True):
        """Add a new route to the system"""
        try:
            if not source or not destination:
                raise ValueError("Source and destination cannot be empty")
            if not isinstance(vehicle_available, bool):
                raise TypeError("Vehicle availability must be a boolean value")
            
            new_id = max([r.id for r in self.routes], default=0) + 1
            new_route = Route(new_id, source, destination, vehicle_available)
            self.routes.append(new_route)
            self.save_routes()
            
            print(f"Route added successfully: {source} -> {destination}")
            return new_route
        except (ValueError, TypeError) as e:
            print(f"Error adding route: {e}")
            return None
    
    def find_route(self, source, destination):
        """Find a route by source and destination"""
        try:
            for route in self.routes:
                if (route.source.lower() == source.lower() and 
                    route.destination.lower() == destination.lower()):
                    return route
            return None
        except Exception as e:
            print(f"Error finding route: {e}")
            return None
    
    def book_ticket(self, user_name, source, destination, travel_date):
        """Book a ticket for a route"""
        try:
            if not user_name or not source or not destination or not travel_date:
                raise ValueError("All fields are required")
            
            try:
                datetime.strptime(travel_date, "%d-%m-%Y")
            except ValueError:
                raise ValueError("Date must be in DD-MM-YYYY format")
            
            route = self.find_route(source, destination)
            if not route:
                raise ValueError("Route not found")
            if not route.vehicle_available:
                raise ValueError("No vehicles available on this route")
            
            ticket_id = str(uuid.uuid4())[:8]
            ticket = Ticket(ticket_id, user_name, source, destination, travel_date)
            self._save_ticket(ticket)
            
            print(f"Ticket booked successfully! ID: {ticket_id}")
            return ticket
        except ValueError as e:
            print(f"Error booking ticket: {e}")
            return None
        except Exception as e:
            print(f"Unexpected error: {e}")
            return None
    
    @handle_file_operations
    def _save_ticket(self, ticket):
        """Save ticket to file"""
        ticket_path = os.path.join(TICKET_DIR, f"ticket_{ticket.ticket_id}.json")
        with open(ticket_path, "w") as f:
            json.dump(ticket.to_dict(), f, indent=4)
        print(f"Ticket saved at: {ticket_path}")
    
    @handle_file_operations
    def download_ticket(self, ticket_id):
        """Download a ticket by ID"""
        try:
            file_path = os.path.join(TICKET_DIR, f"ticket_{ticket_id}.json")
            if not os.path.exists(file_path):
                raise FileNotFoundError("Ticket not found")
            
            with open(file_path, "r") as f:
                ticket_data = json.load(f)
            
            required_fields = ["ticket_id", "user_name", "source", "destination", "travel_date"]
            for field in required_fields:
                if field not in ticket_data:
                    raise ValueError(f"Invalid ticket format: missing {field}")
            
            print(f"Ticket file available at: {file_path}")
            return Ticket.from_dict(ticket_data)
        except FileNotFoundError as e:
            print(e)
            return None
        except json.JSONDecodeError:
            print("Corrupted ticket file")
            return None
        except ValueError as e:
            print(e)
            return None
    
    def list_routes(self):
        """List all available routes"""
        if not self.routes:
            print("No routes available.")
        else:
            for route in self.routes:
                print(route)
    
    def search_route(self, source, destination):
        """Search for a specific route"""
        route = self.find_route(source, destination)
        if route:
            if route.vehicle_available:
                print("Vehicle available. You can proceed to booking.")
            else:
                print("No vehicles found on this route.")
        else:
            print("Route not found.")
        return route

# ==================== CLI INTERFACE ====================
def showcli():
    """Command-line interface for the travel booking system"""
    system = TravelBookingSystem()
    
    while True:
        print("\n===== Travel Booking Menu =====")
        print("1. List All Routes")
        print("2. Search Route")
        print("3. Add New Route")
        print("4. Book Ticket")
        print("5. Download Ticket")
        print("6. Exit")
        
        try:
            choice = input("Please select an option: ")
            
            if choice == "1":
                system.list_routes()
            elif choice == "2":
                source = input("Enter Source: ").strip()
                destination = input("Enter Destination: ").strip()
                system.search_route(source, destination)
            elif choice == "3":
                source = input("Enter Source City: ").strip()
                destination = input("Enter Destination City: ").strip()
                availability = input("Is vehicle available? (yes/no): ").strip().lower()
                vehicle_available = availability in ["yes", "y"]
                system.add_route(source, destination, vehicle_available)
            elif choice == "4":
                user_name = input("Enter Your Name: ").strip()
                source = input("Enter Source: ").strip()
                destination = input("Enter Destination: ").strip()
                travel_date = input("Enter Travel Date (DD-MM-YYYY): ").strip()
                system.book_ticket(user_name, source, destination, travel_date)
            elif choice == "5":
                ticket_id = input("Enter Ticket ID: ").strip()
                system.download_ticket(ticket_id)
            elif choice == "6":
                print("Exiting application. Goodbye!")
                break
            else:
                print("Invalid choice, please enter a number between 1–6")
        except KeyboardInterrupt:
            print("\nExiting application. Goodbye!")
            break
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    showcli()
