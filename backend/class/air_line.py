class Airline:
    def __init__(self, name: str, gate_id: str):
        self.name = name
        self.gate_id = gate_id


if __name__ == "__main__":
    korean_air = Airline("Korean Air", "A")
    air_canada = Airline("Air Canada", "B")
    print(f"Airline: {korean_air.name}, Gate: {korean_air.gate_id}")
    print(f"Airline: {air_canada.name}, Gate: {air_canada.gate_id}")
