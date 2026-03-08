from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(BACKEND_DIR / "class"))

from air_line import Airline
class AirlineController:
    def __init__(self):
        # airlines will be retrieved from the database in a real implementation, but for now we will just hardcode some airlines
        self.airlines = []

    def add_airline(self, name:str, x:float, y:float, zone:str):
        airline = Airline(name, x, y, zone)
        self.airlines.append(airline)

    def get_all_airlines(self):
        return self.airlines

    def find_airline_by_name(self, name:str):
        for airline in self.airlines:
            if airline.name == name:
                return airline
        return "Not Found"
    
    def get_zone_by_airline_name(self, name:str):
        airline = self.find_airline_by_name(name)
        if airline != "Not Found":
            return airline.zone
        return "Not Found"
    
    
    


if __name__ == "__main__":
    controller = AirlineController()
    controller.add_airline("Korean Air", 0, 1, "A")
    controller.add_airline("Air Canada", 0, 10, "B")
    all_airlines = controller.get_all_airlines()
    for airline in all_airlines:
        print(f"Airline: {airline.name}, Coordinates: ({airline.x}, {airline.y}), Zone: {airline.zone}")
