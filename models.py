from pydantic import BaseModel

class Route(BaseModel):
    id: int
    source: str
    destination: str
    vehicle_available: bool

class Booking(BaseModel):
    user_name: str
    source: str
    destination: str
    travel_date: str