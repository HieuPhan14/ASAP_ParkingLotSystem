class Gate:
    def __init__(self, gate_id: str, level: int, x: float, y: float):
        self.gate_id = gate_id
        self.level = level
        self.x = x
        self.y = y

    def get_location(self):
        return (self.x, self.y)


if __name__ == "__main__":
    gate_a = Gate("A", 3, 2, 8)
    print(f"Gate: {gate_a.gate_id}, Level: {gate_a.level}, Location: {gate_a.get_location()}")
