"""
Traffic Agent Scheduler Utilities
Simple utilities for scheduling traffic reports.
"""

import datetime
import signal
import sys
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

from .utils import log_print

def start_scheduler(job_function, hour=8, minute=45, timezone='America/Los_Angeles'):
    """
    Start the weekday scheduler using BlockingScheduler directly.
    
    Args:
        job_function: Function to run on schedule
        hour (int): Hour to run (0-23), default: 8
        minute (int): Minute to run (0-59), default: 45
        timezone (str): Timezone string, default: 'America/Los_Angeles'
    """
    # Set up timezone
    tz = pytz.timezone(timezone)
    
    # Create scheduler
    scheduler = BlockingScheduler(timezone=tz)
    
    # Add job for weekdays (Monday=0 to Friday=4)
    scheduler.add_job(
        job_function,
        CronTrigger(
            day_of_week='mon-fri',
            hour=hour,
            minute=minute,
            timezone=tz
        ),
        id='weekday_traffic_report'
    )
    
    log_print(f"📅 Traffic agent scheduled to run weekdays at {hour:02d}:{minute:02d} {timezone}")
    log_print("🛑 Press Ctrl+C to stop the scheduler")
    
    # Handle graceful shutdown
    def signal_handler(signum, frame):
        log_print("\n🛑 Shutting down scheduler...")
        scheduler.shutdown()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        log_print(f"🚀 Scheduler starting at {datetime.datetime.now()}")
        scheduler.start()
    except KeyboardInterrupt:
        log_print("\n🛑 Scheduler stopped by user")
        scheduler.shutdown()