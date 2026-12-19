"""Engine-independent reference simulation for LIFE SIMULATION WORLD.

This package validates core data and causality rules. It is not the game client.
"""

from .kernel import World, Person, Event, Transaction

__all__ = ["World", "Person", "Event", "Transaction"]
