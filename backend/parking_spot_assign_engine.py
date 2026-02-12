from controller.parking_controller import ParkingController
from controller.destination_controller import DestinationController


class ParkingSpotAssignEngine:
    def __init__(self):
        self.parking_controller = ParkingController()
        self.destination_controller = DestinationController()
        
    def find_the_closest_parking_lot_to_the_destination(self, destination_name: str, flight_type: str):
        destination = self.destination_controller.find_destination_by_name(destination_name)
        if destination == "Not Found":
            print("Destination not found.")
            return None
        
        destination_location = destination.get_location()
        destination_x = destination_location[0]
        destination_y = destination_location[1]
        
        available_lots = self.parking_controller.get_available_lots()
        if not available_lots:
            print("No available parking lots.")
            return None
        else:
            parking_lot_zone = destination.config.get("zone")
            # parking_lot_zone = self.parking_controller.get_parking_lot_by_zone(zone)
            closest_spot = None
            min_distance = float('inf')
            for parking_spot in available_lots:
                if parking_spot.zone == parking_lot_zone and parking_spot.is_available:
                    lot_location = parking_spot.get_lot_location()
                    lot_x = lot_location[0]
                    lot_y = lot_location[1]
                    distance = ((lot_x - destination_x) ** 2 + (lot_y - destination_y) ** 2) ** 0.5
                    if distance < min_distance:
                        min_distance = distance
                        closest_spot = parking_spot
            return closest_spot
        

    def assign_spot_to_destination(self, destination_name: str, flight_type: str):
        destination = self.destination_controller.find_destination_by_name(destination_name)
        if destination == "Not Found":
            print("Destination not found.")
            return

        available_lots = self.parking_controller.get_available_lots()
        if not available_lots:
            print("No available parking lots.")
            return

        # Simple assignment logic: assign the first available lot
        assigned_lot = available_lots[0]
        self.parking_controller.update_a_spot_occupied(assigned_lot.location[0], assigned_lot.location[1], True)
        print(f"Assigned parking lot {assigned_lot.id} at location {assigned_lot.location} to destination {destination.name}.")



if __name__ == "__main__":
    engine = ParkingSpotAssignEngine()
    engine.parking_controller.generate_parking_lots(5, 5)
    engine.destination_controller.add_destination("Korean Air", 1, 2, {"flight_type": "International", "zone": "A"})
    engine.destination_controller.add_destination("Air Canada", 3, 4, {"flight_type": "Domestic", "zone": "B"})
    
    closest_lot = engine.find_the_closest_parking_lot_to_the_destination("Korean Air", "International")
    print(closest_lot.get_lot_location())
    if closest_lot:
        print(f"Closest parking lot to Korean Air: ID {closest_lot.id}, Location {closest_lot.location}")
    else:
        print("No parking lot found.")
    
    engine.assign_spot_to_destination("Air Canada", 3, 4)
