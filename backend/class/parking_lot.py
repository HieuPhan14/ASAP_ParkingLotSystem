class ParkingLot:
    def __init__(self, parking_floor_level: int, x: float, y: float, is_available: bool = True):
        self.parking_floor_level = parking_floor_level
        self.location = x, y
        self.is_available = is_available
        self.id = self.parking_lot_id_generator()

    def get_lot_location(self):
        return self.location

    def parking_lot_id_generator(self):
        str_id = f"{self.parking_floor_level}{self.location[0]}{self.location[1]}"
        int_id = int(str_id)
        return int_id

    def get_parking_id(self):
        return self.id


if __name__ == "__main__":
    lot = ParkingLot(2, 10, 10, True)
    print(f"Parking Lot Location: {lot.location}, Available: {lot.is_available}, Floor Level: {lot.parking_floor_level}")
