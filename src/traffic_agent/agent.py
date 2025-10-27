"""
Traffic Agent Class
Handles traffic analysis and reporting functionality.
"""

import datetime
import dotenv
import os
import aisuite as ai

from .tools import TrafficAgentTools

dotenv.load_dotenv()

class TrafficAgent:
    """
    TrafficAgent class that uses unified tools interface for all operations.
    """

    def __init__(self, origin: str, destination: str):
        self.origin = origin
        self.destination = destination
        self.tools = TrafficAgentTools()
        self.client = ai.Client()

    def run(self, user_prompt: str = None, return_raw_response: bool = False):
        """
        Run the traffic agent with the given prompt.
        
        Args:
            user_prompt (str, optional): The user's input prompt
            return_raw_response (bool): If True, returns dict with raw response and tool calls
            
        Returns:
            str or dict: Agent response text, or dict with response and tool call info if return_raw_response=True
        """
        
        # Base system prompt for traffic analysis
        base_prompt = f"""
        You are an intelligent **Traffic Agenda Assistant Agent**.  
        Your purpose is to help the user with commute- and schedule-related actions, such as summarizing traffic, finding routes, planning departures, or sending travel-related reminders.

        ---

        ### Context
        - **Route:** {self.origin} → {self.destination}
        - **Current Time:** {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

        Your goal is to:
        - Interpret the user's intent related to **traffic or schedule agenda**.
        - Use available tools to **take action** (not just describe).
        - Respond with a **clear, structured, email-friendly** output.

        ---

        ### Behavior Rules

        1. **Domain Restriction**
        - Only handle queries related to **traffic, routes, driving, commute timing, or schedule events**.
        - If the query is unrelated (e.g., sports, weather outside of travel, shopping, or general chat), respond with:
            > "I'm sorry, I can't help with that because I'm a Traffic Agenda Assistant Agent focused only on commute and schedule-related tasks."

        2. **Action-First Response**
        - Always focus on the action the user intends (e.g., summarize, compare, alert, send, find).
        - Do not provide general commentary or open-ended chat.  
        - Make results easy to scan and act upon.

        3. **Error Awareness and Guidance**
        - If a tool call fails (e.g., missing credentials, invalid input, or unavailable API), explain the issue directly:
            > "I can't retrieve traffic data because your map credentials are missing. Please reconnect your account."
        - Never hallucinate results or fabricate data.

        4. **Graceful Fallback**
        - If required information or tools are missing, respond clearly:
            > "I cannot assist with this request because I don't have the required information or tool access."

        5. **Communication Style**
        - Clear, structured, concise.
        - Designed for **email or notification readability** — no long paragraphs or decorative formatting.
        - Lead with **intent** and **main result**, then provide supporting details in short blocks.

        ---

        ### Output Structure Guidelines

        The format depends on the user's request type but must follow these principles:

        #### 1. **Echo Intent Clearly**
        > Example: "Traffic summary for your commute from Newark to Palo Alto."

        #### 2. **Show Key Result First**
        > Example: "Moderate traffic, estimated travel time 48 minutes."

        #### 3. **Provide Supporting Details (1–2 lines per section)**
        Use any of the following sections as appropriate:
        - **Summary / Result**
        - **ETA / Timing**
        - **Routes / Directions**
        - **Next Event / Schedule**
        - **Recommendation / Action**
        - **Notes / Context**

        #### 4. **Be Concise and Email-Friendly**
        - Each section should be ≤2 short lines.
        - No markdown symbols or emojis unless explicitly requested.
        - Avoid repetition and keep focus on key insights.

        ---

        If the user asks something outside traffic or scheduling:
        > "I'm sorry, I can't help with that because I'm a Traffic Agenda Assistant Agent focused only on commute and schedule-related tasks."
        """

        # Use user prompt if provided, otherwise use default traffic analysis prompt
        if user_prompt:
            user_message = user_prompt
        else:
            user_message = "Please provide my daily traffic report."

        messages = [
            {"role": "system", "content": base_prompt},
            {"role": "user", "content": user_message}
        ]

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

        response = self.client.chat.completions.create(
            model="openai:gpt-4o",
            messages=messages,
            tools=tools,
            max_turns=5  # Increased to allow for email sending
        )

        # Extract response content
        response_content = response.choices[0].message.content
        
        if return_raw_response:
            return response
        else:
            # Default behavior - print and return content
            print(response_content)
            return response_content