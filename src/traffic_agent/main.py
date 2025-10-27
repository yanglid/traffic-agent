"""
My Traffic Agent - Main Entry Point
Handles command-line interface and coordinates between agent and scheduler.
"""

import datetime
import dotenv
import os
import sys
import argparse

from .agent import TrafficAgent
from .scheduler import start_scheduler
from .utils import get_prompt_path, log_print

dotenv.load_dotenv()
myhome = os.getenv("ORIGIN_ADDRESS")
mywork = os.getenv("DESTINATION_ADDRESS")

def run_daily_traffic_report(prompt_file='daily_traffic_report.txt'):
    """Function to run the daily traffic report."""
    log_print(f"🚗 Running daily traffic report at {datetime.datetime.now()}")
    
    # Load prompt from file
    prompt_path = get_prompt_path(prompt_file)
    with open(prompt_path, 'r') as f:
        prompt = f.read().strip()
    
    agent = TrafficAgent(myhome, mywork)
    agent.run(prompt)
    log_print("✅ Daily traffic report completed")

def main():
    """Main entry point for the traffic agent."""
    
    # Set up argument parser
    parser = argparse.ArgumentParser(description='Traffic Agent - Smart commute assistant')
    parser.add_argument('--schedule', action='store_true', 
                       help='Run in scheduler mode (weekdays only)')
    parser.add_argument('--test-now', action='store_true',
                       help='Run the daily report immediately (for testing)')
    parser.add_argument('--hour', type=int, default=8, 
                       help='Hour to run scheduler (0-23), default: 8')
    parser.add_argument('--minute', type=int, default=45, 
                       help='Minute to run scheduler (0-59), default: 45')
    parser.add_argument('--timezone', type=str, default='America/Los_Angeles',
                       help='Timezone for scheduler, default: America/Los_Angeles')
    parser.add_argument('prompt', nargs='*', 
                       help='Custom prompt for one-time run')
    
    args = parser.parse_args()
    
    # Validate time arguments
    if not (0 <= args.hour <= 23):
        print("Error: Hour must be between 0 and 23")
        sys.exit(1)
    if not (0 <= args.minute <= 59):
        print("Error: Minute must be between 0 and 59")
        sys.exit(1)
    
    # Check if running in scheduler mode, test mode, or one-time mode
    if args.schedule:
        # Start scheduler with the daily report function
        start_scheduler(run_daily_traffic_report, hour=args.hour, minute=args.minute, timezone=args.timezone)
    elif args.test_now:
        log_print("🧪 Running daily traffic report test...")
        run_daily_traffic_report()
    else:
        # One-time run mode
        user_prompt = None
        if args.prompt:
            user_prompt = " ".join(args.prompt)
        
        # Create and run the traffic agent
        agent = TrafficAgent(myhome, mywork)
        agent.run(user_prompt)

def run_with_prompt(prompt: str, return_raw_response: bool = False):
    """
    Helper function to run the traffic agent with a specific prompt.
    Useful for programmatic access (e.g., from schedulers).
    
    Args:
        prompt (str): The prompt to send to the agent
        return_raw_response (bool): If True, returns dict with raw response and tool calls
        
    Returns:
        str or dict: The agent's response, or dict with detailed info if return_raw_response=True
    """
    agent = TrafficAgent(myhome, mywork)
    return agent.run(prompt, return_raw_response=return_raw_response)

if __name__ == "__main__":
    main()