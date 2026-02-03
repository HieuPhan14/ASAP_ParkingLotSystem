class Destination:
    def __init__(self, name:str, x:float, y:float, config:dict):
        self.name = name
        self.x = x
        self.y = y
        self.config = config
    
    def get_location(self):
        return (self.x, self.y)
    


if __name__ == "__main__":
    korean_air = Destination("Korean Air", 0, 1, {"flight_type": "International", "zone": "A"})
    air_canada = Destination("Air Canada", 0, 10, {"flight_type": "Domestic", "zone": "B"})
    print(f"Destination: {korean_air.name}, Coordinates: ({korean_air.x}, {korean_air.y}), Config: {korean_air.config}")
    
    print(f"Destination: {air_canada.name}, Coordinates: ({air_canada.x}, {air_canada.y}), Config: {air_canada.config}")
    
    
