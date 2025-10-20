#!/bin/bash

# Start Email Service in Background
# This will keep running even if you close the terminal

# Initialize conda and activate environment
eval "$(conda shell.bash hook)"
conda activate slackagent

# Change to project directory
cd /Users/limyng/workplaces/SlackAgent

# Start the service in background with output logging
nohup python email_service.py > email_service.log 2>&1 &

# Save the process ID
echo $! > email_service.pid

echo "Email service started in background"
echo "Process ID: $(cat email_service.pid)"
echo "Logs: tail -f email_service.log"
echo "Stop service: kill $(cat email_service.pid)"
