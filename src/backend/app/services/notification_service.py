"""
Notification Service

Handles multi-channel notifications:
- Email (via SMTP/SES)
- SMS (via Twilio/simulated)
- Push notifications (via FCM/simulated)
- In-app notifications

For Phase 6, this is a simulated implementation.
In production, integrate with actual providers.
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class NotificationChannel(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"
    IN_APP = "in_app"


class NotificationType(str, Enum):
    PAYMENT_REMINDER = "payment_reminder"
    PAYMENT_CONFIRMATION = "payment_confirmation"
    PAYMENT_FAILED = "payment_failed"
    OVERDUE_ALERT = "overdue_alert"
    OVERDUE_REMINDER = "overdue_reminder"
    LOAN_APPROVED = "loan_approved"
    LOAN_REJECTED = "loan_rejected"
    SYSTEM = "system"


class NotificationService:
    """
    Multi-channel notification service
    
    Simulated for development - logs notifications instead of sending.
    Production: Integrate with AWS SES, Twilio, Firebase, etc.
    """
    
    def __init__(self):
        self.enabled = True
        self.notification_log = []
    
    def send_notification(
        self,
        user_id: int,
        title: str,
        message: str,
        type: NotificationType,
        channels: Optional[List[str]] = None,
        data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, bool]:
        """
        Send notification through specified channels
        
        Args:
            user_id: Target user ID
            title: Notification title
            message: Notification body
            type: Notification type
            channels: List of channels (email, sms, push)
            data: Additional data payload
            
        Returns:
            Dict of channel -> success status
        """
        channels = channels or [NotificationChannel.IN_APP]
        results = {}
        
        for channel in channels:
            try:
                if channel == NotificationChannel.EMAIL:
                    results[channel] = self._send_email(user_id, title, message)
                elif channel == NotificationChannel.SMS:
                    results[channel] = self._send_sms(user_id, message)
                elif channel == NotificationChannel.PUSH:
                    results[channel] = self._send_push(user_id, title, message, data)
                elif channel == NotificationChannel.IN_APP:
                    results[channel] = self._save_in_app(user_id, title, message, type)
            except Exception as e:
                logger.error(f"Failed to send {channel} notification to user {user_id}: {e}")
                results[channel] = False
        
        return results
    
    def _send_email(self, user_id: int, subject: str, body: str) -> bool:
        """Send email notification (simulated)"""
        # TODO: Integrate with AWS SES or SMTP
        logger.info(f"[EMAIL] To: User {user_id}, Subject: {subject}")
        
        self.notification_log.append({
            "channel": "email",
            "user_id": user_id,
            "subject": subject,
            "body": body[:100] + "..." if len(body) > 100 else body,
            "sent_at": datetime.utcnow()
        })
        
        return True
    
    def _send_sms(self, user_id: int, message: str) -> bool:
        """Send SMS notification (simulated)"""
        # TODO: Integrate with Twilio
        logger.info(f"[SMS] To: User {user_id}, Message: {message[:50]}...")
        
        self.notification_log.append({
            "channel": "sms",
            "user_id": user_id,
            "message": message[:100],
            "sent_at": datetime.utcnow()
        })
        
        return True
    
    def _send_push(
        self, 
        user_id: int, 
        title: str, 
        body: str, 
        data: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Send push notification (simulated)"""
        # TODO: Integrate with Firebase Cloud Messaging
        logger.info(f"[PUSH] To: User {user_id}, Title: {title}")
        
        self.notification_log.append({
            "channel": "push",
            "user_id": user_id,
            "title": title,
            "body": body[:50],
            "sent_at": datetime.utcnow()
        })
        
        return True
    
    def _save_in_app(
        self, 
        user_id: int, 
        title: str, 
        message: str, 
        type: NotificationType
    ) -> bool:
        """Save in-app notification"""
        # TODO: Save to database for in-app notification center
        logger.info(f"[IN_APP] To: User {user_id}, Type: {type}, Title: {title}")
        return True
    
    def get_notification_log(
        self, 
        user_id: Optional[int] = None,
        channel: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get notification log (for debugging)"""
        logs = self.notification_log
        
        if user_id:
            logs = [l for l in logs if l["user_id"] == user_id]
        
        if channel:
            logs = [l for l in logs if l["channel"] == channel]
        
        return logs
    
    def send_bulk_notifications(
        self,
        user_ids: List[int],
        title: str,
        message: str,
        type: NotificationType,
        channels: Optional[List[str]] = None
    ) -> Dict[int, Dict[str, bool]]:
        """
        Send notifications to multiple users
        
        Args:
            user_ids: List of target user IDs
            title: Notification title
            message: Notification body
            type: Notification type
            channels: List of channels
            
        Returns:
            Dict of user_id -> channel results
        """
        results = {}
        
        for user_id in user_ids:
            results[user_id] = self.send_notification(
                user_id=user_id,
                title=title,
                message=message,
                type=type,
                channels=channels
            )
        
        return results
    
    def send_payment_reminder(
        self,
        user_id: int,
        emi_amount: float,
        due_date: datetime,
        loan_number: str,
        days_until_due: int
    ) -> Dict[str, bool]:
        """Send payment reminder notification"""
        title = f"EMI Payment Due in {days_until_due} Day{'s' if days_until_due > 1 else ''}"
        
        message = (
            f"Your EMI of ₹{emi_amount:,.2f} is due on {due_date.strftime('%d-%b-%Y')}. "
            f"Please ensure sufficient balance for auto-debit or make manual payment.\n\n"
            f"Loan Reference: {loan_number}"
        )
        
        return self.send_notification(
            user_id=user_id,
            title=title,
            message=message,
            type=NotificationType.PAYMENT_REMINDER,
            channels=["email", "sms"]
        )
    
    def send_payment_confirmation(
        self,
        user_id: int,
        amount: float,
        emi_number: int,
        transaction_id: str,
        loan_number: str
    ) -> Dict[str, bool]:
        """Send payment confirmation"""
        title = "EMI Payment Received"
        
        message = (
            f"We have received your EMI payment of ₹{amount:,.2f}.\n\n"
            f"EMI Number: {emi_number}\n"
            f"Transaction ID: {transaction_id}\n"
            f"Loan Reference: {loan_number}\n\n"
            f"Thank you for your payment!"
        )
        
        return self.send_notification(
            user_id=user_id,
            title=title,
            message=message,
            type=NotificationType.PAYMENT_CONFIRMATION,
            channels=["email", "push"]
        )


# Singleton instance
_notification_service = None


def get_notification_service() -> NotificationService:
    """Get notification service instance"""
    global _notification_service
    if _notification_service is None:
        _notification_service = NotificationService()
    return _notification_service
