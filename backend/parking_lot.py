import importlib

_parking_lot = importlib.import_module("class.parking_lot")
ParkingLot = _parking_lot.ParkingLot

__all__ = ["ParkingLot"]
