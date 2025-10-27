"""
Traffic Agent Scheduler
Handles scheduling and automation of traffic reports.
"""

import datetime
import signal
import sys
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

from .agent import TrafficAgent

def log_print(*args, **kwargs):
    """Print with automatic flush for real-time logging."""
    print(*args, **kwargs)
    sys.stdout.flush()

class TrafficScheduler:
    """
    Handles scheduling of traffic reports on weekdays.
    """
    
    def __init__(self, origin: str, destination: str):
        self.origin = origin
        self.destination = destination
        self.agent = TrafficAgent(origin, destination)
        self.scheduler = None
    
    def run_daily_traffic_report(self):
        """Function to run the daily traffic report."""
        log_print(f"🚗 Running daily traffic report at {datetime.datetime.now()}")
        self.agent.run("Please provide my daily traffic report and send it via email.")
        log_print("✅ Daily traffic report completed")
    
    def start_scheduler(self, hour=8, minute=45, timezone='America/Los_Angeles'):
        """
        Start the weekday scheduler.
        
        Args:
            hour (int): Hour to run (0-23), default: 8
            minute (int): Minute to run (0-59), default: 45
            timezone (str): Timezone string, default: 'America/Los_Angeles'
        """
        # Set up timezone
        tz = pytz.timezone(timezone)
        
        # Create scheduler
        self.scheduler = BlockingScheduler(timezone=tz)
        
        # Add job for weekdays (Monday=0 to Friday=4)
        self.scheduler.add_job(
            self.run_daily_traffic_report,
            CronTrigger(
                day_of_week='mon-fri',
                hour=hour,
                minute=minute,
                timezone=tz
            ),
            id='weekday_traffic_report'
        )
        
        # Add a heartbeat job to show scheduler is alive (every 5 minutes)
        def heartbeat():
            current_time = datetime.datetime.now(tz)
            log_print(f"💓 Scheduler alive at {current_time.strftime('%H:%M:%S')} - Next run: weekdays at {hour:02d}:{minute:02d}")
        
        self.scheduler.add_job(
            heartbeat,
            CronTrigger(minute='*/5', timezone=tz),
            id='heartbeat'
        )
        
        log_print(f"📅 Traffic agent scheduled to run weekdays at {hour:02d}:{minute:02d} {timezone}")
        log_print("🛑 Press Ctrl+C to stop the scheduler")
        
        # Handle graceful shutdown
        def signal_handler(signum, frame):
            log_print("\n🛑 Shutting down scheduler...")
            if self.scheduler:
                self.scheduler.shutdown()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        try:
            log_print(f"🚀 Scheduler starting at {datetime.datetime.now()}")
            self.scheduler.start()
        except KeyboardInterrupt:
            log_print("\n🛑 Scheduler stopped by user")
            if self.scheduler:
                self.scheduler.shutdown()