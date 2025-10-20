#!/bin/bash

# Email Service Runner Script
# This script runs the email service in the background

# Initialize conda and activate environment
eval "$(conda shell.bash hook)"
conda activate slackagent

# Change to project directory
cd /Users/limyng/workplaces/SlackAgent

# Run the email service
echo "Starting email service..."
python email_service.py
