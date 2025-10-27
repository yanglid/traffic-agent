"""
Unified tools interface for the Traffic Agent.
Provides LLM-friendly access to all available tools including maps, calendar, and other utilities.
"""

import os
import dotenv
from typing import Dict, List, Any, Union, Optional
from .map import GoogleMapsClient
from .calendar import CalendarEmailClient

# Load environment variables
dotenv.load_dotenv()


class TrafficAgentTools:
    """
    Unified tools interface that provides easy access to all traffic agent capabilities.
    Designed to be LLM-friendly with clear method names and descriptions.
    """
    
    def __init__(self):
        """Initialize all tool clients."""
        self.maps_client = GoogleMapsClient()
        self.calendar_client = CalendarEmailClient()
    
    def get_traffic_details(self, origin: str, destination: str) -> Dict[str, Any]:
        """
        Get current traffic conditions between two locations.
        
        Args:
            origin (str): Starting location address
            destination (str): Destination address
            
        Returns:
            Dict containing traffic status, duration, distance, and delays
        """
        return self.maps_client.fetch_traffic_details(origin, destination)
    
    def get_directions(self, origin: str, destination: str, mode: str = "driving") -> Dict[str, Any]:
        """
        Get detailed directions between two locations.
        
        Args:
            origin (str): Starting location address
            destination (str): Destination address
            mode (str): Travel mode - "driving", "walking", "bicycling", or "transit"
            
        Returns:
            Dict containing detailed route information
        """
        return self.maps_client.get_directions(origin, destination, mode)
    
    def get_alternative_routes(self, origin: str, destination: str) -> List[Dict[str, Any]]:
        """
        Get alternative route options between two locations.
        
        Args:
            origin (str): Starting location address
            destination (str): Destination address
            
        Returns:
            List of alternative route options
        """
        return self.maps_client.get_alternative_routes(origin, destination)
    
    def get_calendar_events(self, date: str = None) -> List[Dict[str, Any]]:
        """
        Get calendar events for a specific date from email.
        
        Args:
            date (str, optional): Date in MM/DD/YY format. If None, uses today's date.
            
        Returns:
            List of calendar events found in emails
        """
        return self.calendar_client.get_events(date)
    
    def send_notification(self, title: str, message: str) -> str:
        """
        Send a notification email with traffic or calendar information.
        
        Args:
            title (str): Email subject/title
            message (str): Email content/message
            
        Returns:
            Success or error message
        """
        return self.calendar_client.send_suggestions(title, message)
    
    def search_emails(self, query: str) -> List[Dict[str, Any]]:
        """
        Search for emails matching a specific query.
        
        Args:
            query (str): Search query for email subjects
            
        Returns:
            List of matching emails with content
        """
        return self.calendar_client.search_and_read_email(query)
    
    def send_email(self, subject: str, content: str, recipient: str = "default") -> str:
        """
        Send an email with the given subject and content to the specified recipient.
        
        Args:
            subject (str): Email subject
            content (str): Email message content
            recipient (str): Recipient email address (use "default" for GMAIL_USER from environment)
            
        Returns:
            Success or error message
        """
        if recipient == "default":
            recipient = os.getenv("GMAIL_USER", "")
        return self.calendar_client.send_email(subject, content, recipient)
    
    def get_available_tools(self) -> List[str]:
        """
        Get a list of all available tool methods.
        
        Returns:
            List of available tool method names
        """
        return [
            "get_traffic_details",
            "get_directions", 
            "get_alternative_routes",
            "get_calendar_events",
            "send_notification",
            "search_emails",
            "send_email"
        ]
    
    def get_tool_description(self, tool_name: str) -> str:
        """
        Get a description of what a specific tool does.
        
        Args:
            tool_name (str): Name of the tool method
            
        Returns:
            Description of the tool's functionality
        """
        descriptions = {
            "get_traffic_details": "Get current traffic conditions, duration, and delays between two locations",
            "get_directions": "Get detailed turn-by-turn directions between locations",
            "get_alternative_routes": "Find alternative route options to avoid traffic",
            "get_calendar_events": "Retrieve calendar events from email for a specific date",
            "send_notification": "Send email notifications about traffic or schedule updates",
            "search_emails": "Search for specific emails by subject or content",
            "send_email": "Send an email with subject, content, and recipient (use 'default' for GMAIL_USER)"
        }
        return descriptions.get(tool_name, "Tool description not available")


# Create a default instance for easy importing
default_tools = TrafficAgentTools()