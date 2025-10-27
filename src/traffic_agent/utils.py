"""
Traffic Agent Utilities
Common utility functions for the traffic agent.
"""

import os
import sys

def log_print(*args, **kwargs):
    """Print with automatic flush for real-time logging."""
    print(*args, **kwargs)
    sys.stdout.flush()

def get_prompt_path(prompt_file):
    """
    Get the full path to a prompt file.
    
    Args:
        prompt_file (str): Name of the prompt file
        
    Returns:
        str: Full path to the prompt file
    """
    return os.path.join(os.path.dirname(__file__), 'prompts', prompt_file)