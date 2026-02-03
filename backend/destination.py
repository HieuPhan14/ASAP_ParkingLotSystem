import importlib

_destination = importlib.import_module("class.destination")
Destination = _destination.Destination

__all__ = ["Destination"]
