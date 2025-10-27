"""
Traffic Agent Package
A traffic monitoring agent using Google Maps API with calendar integration.
"""

__version__ = "0.0.1"

def __getattr__(name):
    if name == "TrafficAgent":
        from .agent import TrafficAgent
        return TrafficAgent
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")