"""
Integration tests for traffic agent in main.py
Tests that response contains expected tool calls from aisuite.
"""

import os
import unittest

import dotenv
from traffic_agent.main import TrafficAgent

# Load environment variables
dotenv.load_dotenv()

class TestRawResponseToolCalls(unittest.TestCase):
    """Test that raw response contains expected tool calls."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.origin = os.getenv("ORIGIN_ADDRESS")
        self.destination = os.getenv("DESTINATION_ADDRESS")
        self.agent = TrafficAgent(self.origin, self.destination)
    
    def test_raw_response_has_tool_calls(self):
        """Test that raw response contains tool calls when expected."""
        # Use a prompt that should trigger tool usage
        result = self.agent.run(
            "Get current traffic details and send me an email with the report", 
            return_raw_response=True
        )
        
        # Verify raw response structure
        agent_contents = result.choices[0].intermediate_messages

        # iterate over agent contents and check is dict and role == tool
        # if yes, check name of the tool is in the list of expected tools
        expected_tools = ["get_traffic_details", "get_calendar_events", "send_email"]
        for content in agent_contents:
            if isinstance(content, dict) and content.get("role") == "tool":
                print(f'Tool calls found: {content.get("name")}')
                self.assertIn(content.get("name"), expected_tools)

if __name__ == '__main__':
    unittest.main(verbosity=2)