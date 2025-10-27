#!/bin/bash

# Traffic Agent Scheduler Startup Script
# Uses caffeinate to prevent computer sleep while running the scheduler

set -e

# Get project root directory
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_ROOT"

echo "🚗 Starting Traffic Agent Scheduler..."

# Check for .venv and .env
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found at .venv"
    exit 1
fi

if [ ! -f ".env" ]; then
    echo "❌ .env file not found"
    exit 1
fi

# Activate virtual environment and load .env
source .venv/bin/activate
set -a && source .env && set +a

# Verify required variables
if [ -z "$ORIGIN_ADDRESS" ] || [ -z "$DESTINATION_ADDRESS" ]; then
    echo "❌ ORIGIN_ADDRESS and DESTINATION_ADDRESS must be set in .env"
    exit 1
fi

# Create logs directory
mkdir -p logs

# Load schedule from .env with defaults
SCHEDULE_HOUR=${SCHEDULE_HOUR:-8}
SCHEDULE_MINUTE=${SCHEDULE_MINUTE:-45}
SCHEDULE_TIMEZONE=${SCHEDULE_TIMEZONE:-"America/Los_Angeles"}

echo "📍 Route: $ORIGIN_ADDRESS → $DESTINATION_ADDRESS"
echo "⏰ Schedule: ${SCHEDULE_HOUR}:${SCHEDULE_MINUTE} ${SCHEDULE_TIMEZONE}"
echo "📝 Logs: logs/traffic_agent_scheduler.log"
echo "🛑 Press Ctrl+C to stop"

# Start scheduler with caffeinate and unbuffered output
caffeinate -i -s python -u -m traffic_agent.main --schedule --hour "$SCHEDULE_HOUR" --minute "$SCHEDULE_MINUTE" --timezone "$SCHEDULE_TIMEZONE" 2>&1 | tee -a logs/traffic_agent_scheduler.log