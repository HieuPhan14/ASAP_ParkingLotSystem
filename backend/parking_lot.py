class ParkingLot:
    def __init__(self, x:float, y:float, is_available: bool = True):
        self.location = x,y
        self.is_available = is_available
    
    def get_lot_location(self):
        return self.location


if __name__ == "__main__":
    lot = ParkingLot(10,10, True)
    print(f"Parking Lot Location: {lot.location}, Available: {lot.is_available}")
    
