from controller.parking_controller import ParkingController
from controller.airline_controller import AirlineController


class ParkingSpotAssignEngine:
    def __init__(self):
        self.parking_controller = ParkingController()
        self.airline_controller = AirlineController()
        
    def find_the_closest_parking_lot_to_the_destination(self, destination_name: str, floor_level: int):
        airline = self.airline_controller.find_airline_by_name(destination_name)
        if airline == "Not Found":
            print("Airline not found.")
            return None
        
        airline_location = airline.get_location()
        airline_location_x = airline_location[0]
        airline_location_y = airline_location[1]
        
        # getting the available parking lots from the parking controller, and finding the closest one to the destination
        available_lots = self.parking_controller.get_available_lots()
        if not available_lots:
            print("No available parking lots. All parking lots are occupied.")
            return None
        else:
            parking_lot_zone = airline.zone
            # parking_lot_zone = self.parking_controller.get_parking_lot_by_zone(zone)
            closest_spot = None
            # find the closest parking lot in the same zone as the airline
            parking_lots_in_same_zone = [lot for lot in available_lots if lot.zone == parking_lot_zone and lot.is_available]
            closest_spot = None
            min_distance = float('inf')
            for parking_spot in parking_lots_in_same_zone:
                lot_location = parking_spot.get_lot_location()
                lot_x = lot_location[0]
                lot_y = lot_location[1]
                distance = ((lot_x - airline_location_x) ** 2 + (lot_y - airline_location_y) ** 2) ** 0.5
                if distance < min_distance:
                    min_distance = distance
                    closest_spot = parking_spot
            return closest_spot
        

    def assign_spot_to_destination(self, airline_name: str, floor_level: int):
        closest_spot = self.find_the_closest_parking_lot_to_the_destination(airline_name, floor_level)
        if closest_spot is None:
            print("No available parking spot found for the destination.")
            return
        else:
            print(f"Closest parking spot to {airline_name} is at location {closest_spot.get_lot_location()} with ID {closest_spot.id}")
            self.parking_controller.update_a_spot_occupied(closest_spot.location[0], closest_spot.location[1], True)
        


if __name__ == "__main__":
    engine = ParkingSpotAssignEngine()
    engine.parking_controller.generate_parking_lots(5, 5)
    engine.airline_controller.add_airline("Korean Air", 1, 2, "A")
    engine.airline_controller.add_airline("Air Canada", 3, 4, "B")
    closest_lot = engine.find_the_closest_parking_lot_to_the_destination("Korean Air", 1)
    if closest_lot:
        print(f"Closest parking lot to Korean Air: ID {closest_lot.id}, Location {closest_lot.location}")
    else:
        print("No parking lot found.")
