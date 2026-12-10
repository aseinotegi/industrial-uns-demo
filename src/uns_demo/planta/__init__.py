"""Dominio planta: la ruta del robot y los dispositivos de config/planta.yaml."""

from .plant import Plant, Route, Stop, load_plant

__all__ = ["Plant", "Route", "Stop", "load_plant"]
