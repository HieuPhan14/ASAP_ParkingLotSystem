from parking_lot import ParkingLot

class ParkingController:
    def __init__(self):
        self.parking_lots = []

    def generate_parking_lots(self, row: int, column: int):
        for _ in range(row):
            for _ in range(column):
                lot = ParkingLot(_,_)
                self.parking_lots.append(lot)

    def get_available_lots(self):
        return [lot for lot in self.parking_lots if lot.is_available]
    
    def display_lots(self):
        for lot in self.parking_lots:
            status = "Available" if lot.is_available else "Occupied"
            print(f"Location: {lot.location}, Status: {status}")
            print(f"Location from method: {lot.get_lot_location()}, Status: {status}")
    
    

if __name__ == "__main__":
    controller = ParkingController()
    controller.generate_parking_lots(2, 3)
    available_lots = controller.get_available_lots()
    print(f"Total Available Lots: {len(available_lots)}")
    controller.display_lots()