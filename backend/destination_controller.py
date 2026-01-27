from destination import Destination

class DestinationController:
    def __init__(self):
        self.destinations = []

    def add_destination(self, name:str, x:float, y:float, config:dict):
        destination = Destination(name, x, y, config)
        self.destinations.append(destination)

    def get_destinations(self):
        return self.destinations

    def find_destination_by_name(self, name:str):
        for destination in self.destinations:
            if destination.name == name:
                return destination
        return None
    
    
    


# if __name__ == "__main__":
    #