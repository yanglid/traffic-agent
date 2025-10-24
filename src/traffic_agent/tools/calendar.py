"""
Calendar and Email integration module.
Provides functionality for calendar events retrieval and email notifications.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import dotenv
import schedule
import time
from datetime import datetime
import pytz
import imaplib
import email
from email.header import decode_header
import html2text
from typing import List, Dict, Any

# Load environment variables
dotenv.load_dotenv()


class CalendarEmailClient:
    """
    A client for calendar and email operations using Gmail.
    Handles both calendar event retrieval and email notifications.
    """
    
    def __init__(self):
        """Initialize the calendar email client with Gmail credentials."""
        self.gmail_user, self.app_password = self._get_gmail_credentials()
    
    def _get_gmail_credentials(self):
        """
        Get Gmail credentials from environment variables.
        
        Returns:
            tuple: (gmail_user, app_password)
            
        Raises:
            ValueError: If credentials are not found in environment variables
        """
        gmail_user = os.getenv("GMAIL_USER")
        app_password = os.getenv("GMAIL_APP_PASSWORD")
        
        if not gmail_user or not app_password:
            raise ValueError("GMAIL_USER and GMAIL_APP_PASSWORD must be set in environment variables")
        
        return gmail_user, app_password
    
    def _connect_gmail(self, protocol="smtp"):
        """
        Connect to Gmail using shared credentials.
        
        Args:
            protocol (str): Either "smtp" or "imap"
            
        Returns:
            tuple: (connection_object, gmail_user)
            
        Raises:
            ValueError: If protocol is not supported
        """
        if protocol == "smtp":  # Send protocol
            mail = smtplib.SMTP_SSL('smtp.gmail.com', 465)
            mail.login(self.gmail_user, self.app_password)
            return mail, self.gmail_user
        elif protocol == "imap":  # Read protocol
            mail = imaplib.IMAP4_SSL("imap.gmail.com", 993)
            mail.login(self.gmail_user, self.app_password)
            mail.select("inbox")
            return mail, self.gmail_user
        else:
            raise ValueError("Protocol must be 'smtp' or 'imap'")
    
    def _html_to_markdown(self, html_content):
        """
        Convert HTML email content to Markdown format using html2text library.
        
        Args:
            html_content (str): HTML content to convert
            
        Returns:
            str: Markdown formatted content
        """
        if not html_content:
            return ""
        
        # Configure html2text for better email conversion
        h = html2text.HTML2Text()
        h.ignore_links = False  # Keep links
        h.ignore_images = False  # Keep images
        h.ignore_tables = False  # Keep tables
        h.body_width = 0  # Don't wrap lines
        h.unicode_snob = True  # Use unicode characters
        h.escape_snob = False  # Don't escape special characters unnecessarily
        
        # Convert HTML to Markdown
        markdown_text = h.handle(html_content)
        
        # Clean up unnecessary backslashes that html2text adds
        import re
        markdown_text = re.sub(r'\\([()\[\]])', r'\1', markdown_text)  # Remove backslashes before ()[]
        markdown_text = re.sub(r'\\([!@#$%^&*])', r'\1', markdown_text)  # Remove backslashes before special chars
        
        # Clean up extra whitespace
        markdown_text = markdown_text.strip()
        
        return markdown_text
    
    def _extract_email_content(self, email_message):
        """
        Extract subject, from, date, and body from email message.
        
        Args:
            email_message: Email message object
            
        Returns:
            dict: Extracted email content
        """
        # Extract subject
        subject = ""
        if email_message["Subject"]:
            subject_header = decode_header(email_message["Subject"])[0]
            subject = subject_header[0]
            if isinstance(subject, bytes):
                subject = subject.decode()
        
        # Extract basic info
        from_addr = email_message.get("From", "")
        date = email_message.get("Date", "")
        
        # Extract body (both plain text and HTML)
        plain_body = ""
        html_body = ""
        
        if email_message.is_multipart():
            for part in email_message.walk():
                content_type = part.get_content_type()
                if content_type == "text/plain":
                    plain_body = part.get_payload(decode=True).decode()
                elif content_type == "text/html":
                    html_body = part.get_payload(decode=True).decode()
        else:
            content_type = email_message.get_content_type()
            if content_type == "text/plain":
                plain_body = email_message.get_payload(decode=True).decode()
            elif content_type == "text/html":
                html_body = email_message.get_payload(decode=True).decode()
        
        # Convert HTML to Markdown if HTML is available
        markdown_body = ""
        if html_body:
            markdown_body = self._html_to_markdown(html_body)
        
        # Use the best available body content
        body = markdown_body if markdown_body else plain_body
        
        return {
            "subject": subject,
            "from": from_addr,
            "date": date,
            "body": body,
            "body_plain": plain_body,
            "body_html": html_body,
            "body_markdown": markdown_body
        }
    
    def search_and_read_email(self, query: str) -> list[dict]:
        """
        Search and read emails from inbox based on the given query using IMAP.
        
        Args:
            query (str): Search query for emails
            
        Returns:
            list[dict]: List of email content dictionaries
        """
        mail = None
        try:
            # Connect to Gmail IMAP
            mail, _ = self._connect_gmail("imap")
            
            # Search for emails
            search_criteria = f'(SUBJECT "{query}")'
            print(f"🔍 Searching for: {search_criteria}")
            status, messages = mail.search(None, search_criteria)
            print(f"📧 Search status: {status}")
            print(f"📧 Found message IDs: {messages[0] if messages[0] else 'None'}")
            
            if status != "OK" or not messages[0]:
                print("❌ No emails found or search failed")
                return []
            
            # Process found emails
            email_list = []
            for msg_id in messages[0].split():
                status, msg_data = mail.fetch(msg_id, "(RFC822)")
                if status == "OK":
                    raw_email = msg_data[0][1]
                    email_message = email.message_from_bytes(raw_email)
                    email_content = self._extract_email_content(email_message)
                    email_list.append(email_content)
            
            return email_list
            
        except Exception as e:
            return [{"error": f"Error searching emails: {str(e)}"}]
        finally:
            # Always cleanup connection
            if mail:
                try:
                    mail.close()
                    mail.logout()
                except:
                    pass
    
    def send_email(self, subject: str, content: str, recipient: str = None) -> str:
        """
        Send an email with the given subject and content to the specified recipient.
        If no recipient is provided, sends to the configured Gmail user (self).
        
        Args:
            subject (str): Email subject
            content (str): Email message content
            recipient (str): Recipient email address (defaults to configured Gmail user)
            
        Returns:
            str: Success or error message
        """
        server = None
        try:
            # Use self as recipient if none provided
            to = recipient if recipient else self.gmail_user
            
            # Connect to Gmail SMTP
            server, gmail_user = self._connect_gmail("smtp")
            
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = gmail_user
            msg['To'] = to
            msg['Subject'] = subject
            msg.attach(MIMEText(content, 'plain'))
            
            # Send email
            server.send_message(msg)
            return f"Email sent successfully to {to}"
            
        except Exception as e:
            return f"Error sending email: {e}"
        finally:
            # Always cleanup connection
            if server:
                try:
                    server.quit()
                except:
                    pass
    
    def get_events(self, date: str = None) -> list[dict]:
        """
        Get calendar events for a specific date by searching emails.
        Uses pattern "My Calendar Today - MM/DD/YY" to search for calendar emails.
        
        Args:
            date (str): Date in MM/DD/YY format. If None, uses today's date.
            
        Returns:
            list[dict]: List of calendar events from emails
        """
        if date is None:
            date = datetime.now().strftime('%m/%d/%y')
        
        query = f"My Calendar Today - {date}"
        return self.search_and_read_email(query)
    
    def send_suggestions(self, title: str, content: str) -> str:
        """
        Send agent result content to the user's email.
        
        Args:
            title (str): Email subject/title
            content (str): Email content
            
        Returns:
            str: Success or error message
        """
        return self.send_email(title, content)
    
    def schedule_daily_email(self, time_str: str, timezone: str = "America/Los_Angeles"):
        """
        Schedule a daily email to be sent at a specific time.
        
        Args:
            time_str (str): Time in HH:MM format (e.g., "09:30", "14:00")
            timezone (str): Timezone string, defaults to "America/Los_Angeles"
        """
        def send_daily_report():
            """Send daily automated email"""
            tz = pytz.timezone(timezone)
            current_time = datetime.now(tz)
            message = f"This is your daily automated email sent at {current_time.strftime('%Y-%m-%d %H:%M:%S %Z')}"
            result = self.send_email(self.gmail_user, "Daily Report", message)
            print(f"Email result: {result}")
            print(f"Email sent at: {current_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        
        # Schedule the function to run at the specified time
        schedule.every().day.at(time_str).do(send_daily_report)
        
        print(f"Scheduled daily email to run at {time_str} {timezone}")
        
        # Keep the scheduler running
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute


# Create a default instance for easy importing
default_calendar_client = CalendarEmailClient()

# Convenience functions for backward compatibility
def get_events(date: str = None) -> list[dict]:
    """
    Get calendar events for a specific date.
    
    Args:
        date (str): Date in MM/DD/YY format. If None, uses today's date.
        
    Returns:
        list[dict]: List of calendar events
    """
    return default_calendar_client.get_events(date)

def send_suggestions(title: str, content: str) -> str:
    """
    Send agent result content to the user's email.
    
    Args:
        title (str): Email subject/title
        content (str): Email content
        
    Returns:
        str: Success or error message
    """
    return default_calendar_client.send_suggestions(title, content)


if __name__ == "__main__":
    # Example usage of the CalendarEmailClient class
    client = CalendarEmailClient()
    
    # Test getting today's calendar events
    print("Testing calendar events retrieval...")
    events = client.get_events()
    print(f"📧 Calendar events: {events}")
    
    # Test sending a suggestion email
    print("\nTesting suggestion email...")
    result = client.send_suggestions("Test Suggestion", "This is a test suggestion from the calendar client.")
    print(f"📧 Email result: {result}")