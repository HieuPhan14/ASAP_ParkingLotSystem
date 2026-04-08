import importlib

_gate = importlib.import_module("class.gate")
Gate = _gate.Gate

__all__ = ["Gate"]
