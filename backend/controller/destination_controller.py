from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from destination import Destination
class DestinationController:
    def __init__(self):
        self.destinations = []

    def add_destination(self, name:str, x:float, y:float, config:dict):
        destination = Destination(name, x, y, config)
        self.destinations.append(destination)

    def get_all_destinations(self):
        return self.destinations

    def find_destination_by_name(self, name:str):
        for destination in self.destinations:
            if destination.name == name:
                return destination
        return "Not Found"
    
    def get_zone_by_destination_name(self, name:str):
        destination = self.find_destination_by_name(name)
        if destination != "Not Found":
            return destination.config.get("zone", "Zone not specified")
        return "Not Found"
    
    
    


if __name__ == "__main__":
    controller = DestinationController()
    controller.add_destination("Korean Air", 0, 1, {"flight_type": "International", "zone": "A"})
    controller.add_destination("Air Canada", 0, 10, {"flight_type": "Domestic", "zone": "B"})
    all_destinations = controller.get_all_destinations()
    for dest in all_destinations:
        print(f"Destination: {dest.name}, Coordinates: ({dest.x}, {dest.y}), Config: {dest.config}")
