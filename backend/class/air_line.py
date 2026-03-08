class Airline:
    def __init__(self, name:str, x:float, y:float, zone:str):
        self.name = name
        self.x = x
        self.y = y
        self.zone = zone
    
    def get_location(self):
        return (self.x, self.y)
    


if __name__ == "__main__":
    korean_air = Airline("Korean Air", 0, 1, "A")
    air_canada = Airline("Air Canada", 0, 10, "B")
    print(f"Airline: {korean_air.name}, Coordinates: ({korean_air.x}, {korean_air.y}), Zone: {korean_air.zone}")
    
    print(f"Airline: {air_canada.name}, Coordinates: ({air_canada.x}, {air_canada.y}), Zone: {air_canada.zone}")
    
    
