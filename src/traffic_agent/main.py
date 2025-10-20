"""
My Traffic Agent
Part 1 - This agent checks the traffic condition from origin to destination using Google Maps API.
Part 2 - It sends me a message in the morning about the traffic condition.
Part 3 - It notifies me if there is a significant delay.
Part 4 - It suggests an earlier departure time if there is a delay.
Part 5 - It learns my preferences over time and adjusts its notifications accordingly.
Part 6 - It integrates with my calendar to check for meetings and adjusts notifications based on meeting times.
Part 7 - It provides alternative routes if there is heavy traffic on the usual route.
"""

import datetime
import dotenv
import os
import aisuite as ai

from .tools import TrafficAgentTools

dotenv.load_dotenv()
myhome = "35664 Connestoga Place, Newark, CA 35664"
mywork = "101 Lytton Ave, Palo Alto, CA 94301"

client = ai.Client()

class TrafficAgent:
    """
    TrafficAgent class that uses unified tools interface for all operations.
    """

    def __init__(self, origin: str, destination: str):
        self.origin = origin
        self.destination = destination
        self.tools = TrafficAgentTools()

    def run(self):
        # Get available tools for the agent
        available_tools = self.tools.get_available_tools()
        tools_description = "\n".join([
            f"- {tool}: {self.tools.get_tool_description(tool)}" 
            for tool in available_tools
        ])
        
        prompt = f"""
        You are an intelligent traffic assistant that helps the user plan daily commutes efficiently.

        Route: {self.origin} → {self.destination}
        Current time: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

        Your goal is to analyze live and predicted traffic, reference upcoming calendar events, and recommend when to leave so the user arrives **10–15 minutes before the next relevant event starts**.

        Reasoning rules:
        - Always compare **current time** to each event’s start time.
        - If an event has already started, skip it and check the next one.
        - Never suggest a departure time **after** the event’s start.
        - When the next event is within one hour, provide a **precise departure time**; otherwise, give an **early-planning recommendation**.
        - Include traffic trend (e.g., worsening or easing) if relevant to timing.

        Output format (strict):

        ## Traffic Report

        **Current Time:** [Insert current local time to anchor reasoning]  
        **Traffic:** [1–2 sentence summary of current & upcoming conditions]  
        **ETA:** [Expected travel time if leaving now (and optionally in 30 min if traffic changing)]  
        **Next Event:** [Earliest relevant event with its start time]  
        **Recommendation:** [Best departure time ensuring arrival 10–15 min early + short reason]  
        **Routes:** [Primary route and 1 clear alternative if beneficial]  
        **Notes:** [Brief critical info—accidents, weather, tolls, etc.]

        ---

        Keep output concise and useful—like a travel assistant notification, not a paragraph summary.
        Focus on accurate timing relative to **current time** and event schedule.
        """

        messages = [{"role": "user", "content": prompt}]

        # Convert tools methods to a list that aisuite can use
        tools = [
            self.tools.get_traffic_details,
            self.tools.get_directions,
            self.tools.get_alternative_routes,
            self.tools.get_calendar_events,
            self.tools.send_notification,
            self.tools.search_emails,
            self.tools.send_email
        ]

        response = client.chat.completions.create(
            model="openai:gpt-4o",
            messages=messages,
            tools=tools,
            max_turns=3
        )

        print(response.choices[0].message.content)


def main():
    """Main entry point for the traffic agent."""
    # Create and run the traffic agent
    agent = TrafficAgent(myhome, mywork)
    agent.run()

if __name__ == "__main__":
    main()
