"""
Google Maps API integration module.
Provides functionality for fetching traffic details, directions, and other map-related data.
"""

import datetime
import googlemaps
import dotenv
import os

# Load environment variables
dotenv.load_dotenv()


class GoogleMapsClient:
    """
    A client for interacting with Google Maps API.
    """
    
    def __init__(self, api_key: str = None):
        """
        Initialize the Google Maps client.
        
        Args:
            api_key (str, optional): Google Maps API key. If not provided, 
                                   will try to get from environment variable.
        """
        if api_key is None:
            api_key = dotenv.get_key(dotenv.find_dotenv(), "GOOGLE_MAPS_API_KEY")
        
        if not api_key:
            raise ValueError("Google Maps API key is required. Set GOOGLE_MAPS_API_KEY environment variable or pass api_key parameter.")
        
        self.client = googlemaps.Client(key=api_key)
    
    def fetch_traffic_details(self, origin: str, destination: str) -> dict:
        """
        Fetch traffic details from Google Maps API.
        
        Args:
            origin (str): Origin address
            destination (str): Destination address
            
        Returns:
            dict: Traffic details including status, distance, duration, and duration in traffic.
        """
        response = self.client.distance_matrix(
            origins=origin,
            destinations=destination,
            mode="driving",
            departure_time=datetime.datetime.now(),
            traffic_model="best_guess"
        )
        
        rows = response.get("rows", [])
        elements = rows[0].get("elements", []) if rows else []
        
        if not elements:
            raise ValueError("No traffic data returned from Google Maps")
        
        element = elements[0]
        detail = {
            "status": element.get("status"),
            "distance": element.get("distance", {}).get("text"),
            "distance_meters": element.get("distance", {}).get("value"),
            "duration": element.get("duration", {}).get("text"),
            "duration_seconds": element.get("duration", {}).get("value"),
            "duration_in_traffic": element.get("duration_in_traffic", {}).get("text"),
            "duration_in_traffic_seconds": element.get("duration_in_traffic", {}).get("value"),
        }
        return detail
    
    def get_directions(self, origin: str, destination: str, mode: str = "driving") -> dict:
        """
        Get directions from origin to destination.
        
        Args:
            origin (str): Origin address
            destination (str): Destination address
            mode (str): Travel mode (driving, walking, bicycling, transit)
            
        Returns:
            dict: Directions data from Google Maps API
        """
        return self.client.directions(
            origin=origin,
            destination=destination,
            mode=mode,
            departure_time=datetime.datetime.now()
        )
    
    def get_alternative_routes(self, origin: str, destination: str) -> list:
        """
        Get alternative routes from origin to destination.
        
        Args:
            origin (str): Origin address
            destination (str): Destination address
            
        Returns:
            list: List of alternative routes
        """
        directions = self.client.directions(
            origin=origin,
            destination=destination,
            mode="driving",
            alternatives=True,
            departure_time=datetime.datetime.now()
        )
        return directions


# Create a default instance for easy importing
try:
    default_maps_client = GoogleMapsClient()
except ValueError:
    # If no API key is available, create a None placeholder
    default_maps_client = None