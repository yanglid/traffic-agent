"""
LLM-as-a-Judge Evaluators for Traffic Agent
Reusable evaluator functions using OpenAI GPT-4o as judge
"""

import os
from typing import Dict, Any

import dotenv
from langsmith import wrappers
from openai import OpenAI
from pydantic import BaseModel

# Load environment variables
dotenv.load_dotenv()

# Wrap OpenAI client to trace all model calls
oai_client = wrappers.wrap_openai(OpenAI(api_key=os.getenv("OPENAI_API_KEY")))


# Simple response model - we only need the score
class EvaluatorResponse(BaseModel):
    score: float  # Must be exactly 0.0, 0.5, or 1.0


def _create_evaluator(instructions: str, response_format: type) -> callable:
    """Factory function to create evaluators with common structure."""
    def evaluator(inputs: dict, outputs: dict) -> float:
        msg = f"User Prompt: {inputs['prompt']}\nAgent Response: {outputs['response']}"
        
        response = oai_client.beta.chat.completions.parse(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": instructions},
                {"role": "user", "content": msg}
            ],
            response_format=response_format
        )
        
        return response.choices[0].message.parsed.score
    
    return evaluator


# Create evaluators using the factory function
time_awareness_evaluator = _create_evaluator(
    """
    Evaluate if the traffic agent response demonstrates proper time awareness.
    
    CRITICAL CRITERIA (must have for 0.5+):
    1. shows_current_time: Response shows or references the current time
    2. focuses_on_future: All recommendations and times mentioned are for the future
    
    ADDITIONAL CRITERIA (needed for 1.0):
    3. avoids_past_events: Response completely avoids mentioning past events or times
    
    SCORING (use ONLY these three values):
    - 0.0: None of the criteria met (no time awareness)
    - 0.5: Critical criteria met (shows current time AND focuses on future)
    - 1.0: All criteria met (critical criteria + avoids past events completely)
    """,
    EvaluatorResponse
)

mobile_friendly_evaluator = _create_evaluator(
    """
    Evaluate if the response is optimized for mobile email viewing.
    
    CRITICAL CRITERIA (must have for 0.5+):
    1. uses_plain_text: Uses plain text formatting without markdown symbols (**, ##, -, etc.)
    2. has_clear_structure: Has clear structure with appropriate line breaks and sections
    
    ADDITIONAL CRITERIA (needed for 1.0):
    3. appropriate_line_length: Lines are reasonably short for mobile viewing (under 60 chars when possible)
    
    SCORING (use ONLY these three values):
    - 0.0: None of the criteria met (heavy markdown, poor structure)
    - 0.5: Critical criteria met (plain text AND clear structure)
    - 1.0: All criteria met (critical criteria + appropriate line lengths)
    """,
    EvaluatorResponse
)

traffic_analysis_evaluator = _create_evaluator(
    """
    Evaluate the quality of traffic analysis in the response.
    
    CRITICAL CRITERIA (must have for 0.5+):
    1. provides_traffic_conditions: Mentions specific traffic conditions (light/moderate/heavy)
    2. includes_travel_times: Provides realistic travel time estimates
    
    ADDITIONAL CRITERIA (needed for 1.0):
    3. considers_timing_patterns: Considers traffic patterns and timing (rush hour, etc.)
    4. offers_alternatives: Suggests route alternatives when relevant
    
    SCORING (use ONLY these three values):
    - 0.0: None of the criteria met (no traffic analysis)
    - 0.5: Critical criteria met (traffic conditions AND travel times)
    - 1.0: All criteria met (critical criteria + timing patterns + alternatives)
    """,
    EvaluatorResponse
)

actionability_evaluator = _create_evaluator(
    """
    Evaluate how actionable and practical the recommendations are.
    
    CRITICAL CRITERIA (must have for 0.5+):
    1. provides_specific_actions: Gives specific times, routes, or actions to take
    2. clear_next_steps: Makes it clear what the user should do next
    
    ADDITIONAL CRITERIA (needed for 1.0):
    3. realistic_recommendations: Recommendations are realistic and feasible
    4. includes_backup_plans: Provides alternatives or backup plans
    
    SCORING (use ONLY these three values):
    - 0.0: None of the criteria met (vague, no clear actions)
    - 0.5: Critical criteria met (specific actions AND clear next steps)
    - 1.0: All criteria met (critical criteria + realistic + backup plans)
    """,
    EvaluatorResponse
)

overall_quality_evaluator = _create_evaluator(
    """
    Evaluate the overall quality and usefulness of the traffic agent response.
    
    CRITICAL CRITERIA (must have for 0.5+):
    1. addresses_request_completely: Fully addresses all aspects of the user's request
    2. relevant_to_user_needs: Response is directly relevant to the user's schedule/commute/traffic needs
    
    ADDITIONAL CRITERIA (needed for 1.0):
    3. professional_tone: Uses professional, clear, and appropriate tone
    4. practical_value: Provides genuine practical value for commute planning
    
    SCORING (use ONLY these three values):
    - 0.0: None of the criteria met (irrelevant, incomplete response)
    - 0.5: Critical criteria met (addresses request AND relevant to user needs)
    - 1.0: All criteria met (critical criteria + professional tone + practical value)
    """,
    EvaluatorResponse
)


# List of all available evaluators
ALL_EVALUATORS = [
    time_awareness_evaluator,
    mobile_friendly_evaluator,
    traffic_analysis_evaluator,
    actionability_evaluator,
    overall_quality_evaluator
]

# Evaluator names for results processing
EVALUATOR_NAMES = [
    "time_awareness_evaluator",
    "mobile_friendly_evaluator", 
    "traffic_analysis_evaluator",
    "actionability_evaluator",
    "overall_quality_evaluator"
]