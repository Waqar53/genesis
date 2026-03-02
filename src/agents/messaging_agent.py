"""
GENESIS Messaging Agent
Handle email, notifications, and messaging (conceptual - requires user credentials)
"""

import os
import smtplib
import imaplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, Dict, Any, List
from datetime import datetime
from loguru import logger


class EmailAgent:
    """
    Email handling agent
    Supports SMTP (sending) and IMAP (reading)
    
    Note: Requires email credentials to be configured
    """
    
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.imap_server = os.getenv("IMAP_SERVER", "imap.gmail.com")
        self.email_address = os.getenv("EMAIL_ADDRESS", "")
        self.email_password = os.getenv("EMAIL_PASSWORD", "")
        
        if not self.email_address:
            logger.warning("📧 Email not configured. Set EMAIL_ADDRESS and EMAIL_PASSWORD env vars.")
        else:
            logger.info("📧 Email agent initialized")
            
    def is_configured(self) -> bool:
        """Check if email is properly configured"""
        return bool(self.email_address and self.email_password)
        
    def send_email(
        self,
        to: str,
        subject: str,
        body: str,
        html: bool = False
    ) -> bool:
        """
        Send an email
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body
            html: Whether body is HTML
            
        Returns:
            True if successful
        """
        if not self.is_configured():
            logger.error("Email not configured")
            return False
            
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_address
            msg['To'] = to
            msg['Subject'] = subject
            
            content_type = 'html' if html else 'plain'
            msg.attach(MIMEText(body, content_type))
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.email_address, self.email_password)
                server.send_message(msg)
                
            logger.info(f"📧 Email sent to: {to}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
            
    def read_emails(
        self,
        folder: str = "INBOX",
        limit: int = 10,
        unread_only: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Read emails from inbox
        
        Args:
            folder: Email folder
            limit: Maximum emails to return
            unread_only: Only return unread emails
            
        Returns:
            List of email dicts
        """
        if not self.is_configured():
            return []
            
        emails = []
        
        try:
            with imaplib.IMAP4_SSL(self.imap_server) as mail:
                mail.login(self.email_address, self.email_password)
                mail.select(folder)
                
                # Search criteria
                criteria = 'UNSEEN' if unread_only else 'ALL'
                _, message_ids = mail.search(None, criteria)
                
                ids = message_ids[0].split()[-limit:]  # Get last N
                
                for mid in reversed(ids):
                    _, msg_data = mail.fetch(mid, '(RFC822)')
                    
                    for response_part in msg_data:
                        if isinstance(response_part, tuple):
                            msg = email.message_from_bytes(response_part[1])
                            
                            emails.append({
                                "id": mid.decode(),
                                "from": msg['From'],
                                "to": msg['To'],
                                "subject": msg['Subject'],
                                "date": msg['Date'],
                                "body": self._get_email_body(msg)
                            })
                            
            logger.info(f"📧 Read {len(emails)} emails from {folder}")
            return emails
            
        except Exception as e:
            logger.error(f"Failed to read emails: {e}")
            return []
            
    def _get_email_body(self, msg) -> str:
        """Extract email body from message"""
        body = ""
        
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                if content_type == "text/plain":
                    try:
                        body = part.get_payload(decode=True).decode()
                        break
                    except:
                        pass
        else:
            try:
                body = msg.get_payload(decode=True).decode()
            except:
                body = str(msg.get_payload())
                
        return body[:1000]  # Truncate for safety
        
    def search_emails(
        self,
        query: str,
        folder: str = "INBOX",
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Search emails by subject or body"""
        all_emails = self.read_emails(folder, limit=100)
        
        matches = []
        query_lower = query.lower()
        
        for email_data in all_emails:
            if (query_lower in email_data.get('subject', '').lower() or
                query_lower in email_data.get('body', '').lower()):
                matches.append(email_data)
                if len(matches) >= limit:
                    break
                    
        return matches


class NotificationAgent:
    """
    System notification agent
    Sends desktop notifications (no external services needed)
    """
    
    def __init__(self):
        import platform
        self.system = platform.system()
        logger.info("🔔 Notification agent initialized")
        
    def send_notification(
        self,
        title: str,
        message: str,
        sound: bool = True
    ) -> bool:
        """
        Send a desktop notification
        
        Args:
            title: Notification title
            message: Notification body
            sound: Play notification sound
            
        Returns:
            True if successful
        """
        try:
            if self.system == "Darwin":  # macOS
                import subprocess
                sound_opt = 'sound name "default"' if sound else ""
                script = f'display notification "{message}" with title "{title}" {sound_opt}'
                subprocess.run(["osascript", "-e", script])
                
            elif self.system == "Windows":
                try:
                    from win10toast import ToastNotifier
                    toaster = ToastNotifier()
                    toaster.show_toast(title, message, duration=5)
                except ImportError:
                    # Fallback to PowerShell
                    import subprocess
                    subprocess.run([
                        'powershell', '-Command',
                        f'[System.Reflection.Assembly]::LoadWithPartialName("System.Windows.Forms"); '
                        f'[System.Windows.Forms.MessageBox]::Show("{message}", "{title}")'
                    ])
                    
            elif self.system == "Linux":
                import subprocess
                subprocess.run(["notify-send", title, message])
                
            logger.info(f"🔔 Notification sent: {title}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send notification: {e}")
            return False
            
    def schedule_reminder(
        self,
        message: str,
        delay_seconds: int
    ) -> bool:
        """Schedule a reminder notification"""
        import threading
        
        def remind():
            self.send_notification("⏰ Reminder", message)
            
        timer = threading.Timer(delay_seconds, remind)
        timer.start()
        
        logger.info(f"⏰ Reminder scheduled in {delay_seconds}s: {message}")
        return True
