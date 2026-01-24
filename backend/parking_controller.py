from parking_lot import ParkingLot

class ParkingController:
    def __init__(self):
        self.parking_lots = []
        
    def generate_parking_lots(self, num_lots: int, lot_size: tuple):
        for _ in range(num_lots):
            lot = ParkingLot(lot_size[0], lot_size[1])
            self.parking_lots.append(lot)

    def add_parking_lot(self, parking_lot_size: tuple, is_available: bool = True):
        lot = ParkingLot(parking_lot_size[0], parking_lot_size[1], is_available)
        self.parking_lots.append(lot)

    def get_available_lots(self):
        return [lot for lot in self.parking_lots if lot.is_available]