"""
EMI Automation Service

Handles:
- EMI payment processing
- Overdue detection and penalty calculation
- Payment reminders
- Auto-debit (simulated)
- EMI analytics
"""
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Dict, Any, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
import logging

from app.models.loan import Loan, EMI, LoanPayment, LoanStatus
from app.models.user import User
from app.services.notification_service import NotificationService, get_notification_service

logger = logging.getLogger(__name__)


class EMIAutomationService:
    """
    Comprehensive EMI Automation Service
    
    Automates the entire EMI lifecycle:
    - Payment processing
    - Overdue management
    - Penalty calculation
    - Reminder notifications
    """
    
    # Penalty configuration
    PENALTY_DAILY_RATE = 0.001  # 0.1% per day
    PENALTY_MAX_DAYS = 90
    PENALTY_GRACE_PERIOD_DAYS = 3
    
    # Reminder schedule (days before/after due date)
    REMINDER_SCHEDULE = {
        'before_due': [7, 3, 1],  # Days before
        'after_due': [1, 3, 7, 15, 30]  # Days after (overdue reminders)
    }
    
    def __init__(self, db: Session, notification_service: Optional[NotificationService] = None):
        self.db = db
        self.notification = notification_service or get_notification_service()
    
    # ========================================================================
    # Payment Processing
    # ========================================================================
    
    def process_payment(
        self,
        emi_id: int,
        amount: float,
        payment_mode: str,
        payment_reference: str,
        paid_date: Optional[datetime] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> Tuple[EMI, LoanPayment, Dict[str, Any]]:
        """
        Process an EMI payment
        
        Args:
            emi_id: EMI ID
            amount: Payment amount
            payment_mode: Payment method (upi, bank_transfer, etc.)
            payment_reference: Transaction reference
            paid_date: Payment date (default: now)
            ip_address: User IP for logging
            user_agent: User agent for logging
            
        Returns:
            Tuple of (updated EMI, payment record, result info)
        """
        emi = self.db.query(EMI).filter(EMI.id == emi_id).first()
        if not emi:
            raise ValueError(f"EMI not found: {emi_id}")
        
        if emi.status == "paid":
            raise ValueError("EMI already paid")
        
        paid_date = paid_date or datetime.utcnow()
        amount_decimal = Decimal(str(amount))
        
        # Calculate total due (EMI + penalty)
        total_due = emi.amount + emi.penalty_amount
        
        # Determine payment status
        if amount_decimal >= total_due:
            emi.status = "paid"
            emi.paid_amount = amount_decimal
            payment_status = "completed"
        elif amount_decimal >= emi.amount:
            # Partial penalty payment
            emi.status = "paid"
            emi.paid_amount = amount_decimal
            payment_status = "completed"
        elif amount_decimal > 0:
            # Partial payment
            emi.status = "partial"
            emi.paid_amount = amount_decimal
            payment_status = "partial"
        else:
            raise ValueError("Invalid payment amount")
        
        emi.paid_date = paid_date
        emi.payment_mode = payment_mode
        emi.payment_reference = payment_reference
        emi.updated_at = datetime.utcnow()
        
        # Create payment record
        payment = LoanPayment(
            loan_id=emi.loan_id,
            emi_id=emi.id,
            amount=amount_decimal,
            payment_date=paid_date,
            payment_mode=payment_mode,
            payment_reference=payment_reference,
            status=payment_status,
            ip_address=ip_address,
            user_agent=user_agent,
            notes=f"EMI #{emi.emi_number} payment"
        )
        
        self.db.add(payment)
        self.db.commit()
        self.db.refresh(emi)
        self.db.refresh(payment)
        
        # Send payment confirmation
        self._send_payment_confirmation(emi, payment)
        
        # Update loan status if all EMIs paid
        self._update_loan_status(emi.loan_id)
        
        result = {
            "status": "success",
            "emi_status": emi.status,
            "amount_paid": float(amount_decimal),
            "penalty_paid": float(emi.penalty_amount) if amount_decimal >= total_due else 0,
            "balance_remaining": float(total_due - amount_decimal) if amount_decimal < total_due else 0
        }
        
        logger.info(f"Payment processed for EMI {emi_id}: {amount}")
        return emi, payment, result
    
    def process_auto_debit(self, emi_id: int) -> Tuple[bool, Optional[LoanPayment]]:
        """
        Process auto-debit for an EMI (simulated)
        
        In production, this would integrate with:
        - NACH/ECS
        - UPI AutoPay
        - Bank APIs
        """
        emi = self.db.query(EMI).filter(EMI.id == emi_id).first()
        if not emi or emi.status != "pending":
            return False, None
        
        # Get user and loan info
        loan = self.db.query(Loan).filter(Loan.id == emi.loan_id).first()
        user = self.db.query(User).filter(User.id == loan.user_id).first()
        
        # Simulate auto-debit (95% success rate)
        import random
        success = random.random() < 0.95
        
        if success:
            try:
                emi, payment, _ = self.process_payment(
                    emi_id=emi_id,
                    amount=float(emi.amount + emi.penalty_amount),
                    payment_mode="auto_debit",
                    payment_reference=f"AD{datetime.utcnow().strftime('%Y%m%d%H%M%S')}{emi_id}"
                )
                
                self.notification.send_notification(
                    user_id=user.id,
                    title="EMI Auto-Debit Successful",
                    message=f"Your EMI of ₹{emi.amount} has been auto-debited successfully.",
                    type="payment_success"
                )
                
                return True, payment
            except Exception as e:
                logger.error(f"Auto-debit failed for EMI {emi_id}: {e}")
        
        # Auto-debit failed - send notification
        self.notification.send_notification(
            user_id=user.id,
            title="EMI Auto-Debit Failed",
            message=f"Your auto-debit for EMI #{emi.emi_number} failed. Please pay manually to avoid penalties.",
            type="payment_failed"
        )
        
        return False, None
    
    # ========================================================================
    # Overdue & Penalty Management
    # ========================================================================
    
    def detect_overdue_emis(self) -> List[EMI]:
        """Find all EMIs that are now overdue"""
        today = datetime.utcnow()
        
        overdue_emis = self.db.query(EMI).filter(
            and_(
                EMI.status.in_(["pending", "partial"]),
                EMI.due_date < today,
                EMI.days_overdue < self.PENALTY_MAX_DAYS
            )
        ).all()
        
        return overdue_emis
    
    def update_overdue_status(self) -> Dict[str, int]:
        """
        Update overdue status for all pending EMIs
        Calculate penalties
        
        Returns:
            Statistics dict
        """
        today = datetime.utcnow()
        overdue_emis = self.detect_overdue_emis()
        
        stats = {
            "newly_overdue": 0,
            "penalty_updated": 0,
            "total_penalty": 0.0
        }
        
        for emi in overdue_emis:
            days_overdue = (today - emi.due_date).days
            
            # Check if this is a new overdue
            was_overdue = emi.days_overdue > 0
            
            emi.days_overdue = days_overdue
            
            # Calculate penalty (after grace period)
            if days_overdue > self.PENALTY_GRACE_PERIOD_DAYS:
                penalty_days = days_overdue - self.PENALTY_GRACE_PERIOD_DAYS
                penalty = float(emi.amount) * self.PENALTY_DAILY_RATE * penalty_days
                emi.penalty_amount = Decimal(str(min(penalty, float(emi.amount) * 0.5)))  # Max 50% penalty
            
            if not was_overdue:
                emi.status = "overdue"
                stats["newly_overdue"] += 1
                
                # Send first overdue notification
                self._send_overdue_notification(emi)
            
            stats["penalty_updated"] += 1
            stats["total_penalty"] += float(emi.penalty_amount)
        
        self.db.commit()
        logger.info(f"Updated {stats['penalty_updated']} overdue EMIs")
        return stats
    
    def waive_penalty(self, emi_id: int, waived_by: str, reason: str) -> EMI:
        """
        Waive penalty for an EMI (Admin only)
        
        Args:
            emi_id: EMI ID
            waived_by: Admin user ID/name
            reason: Reason for waiver
            
        Returns:
            Updated EMI
        """
        emi = self.db.query(EMI).filter(EMI.id == emi_id).first()
        if not emi:
            raise ValueError(f"EMI not found: {emi_id}")
        
        old_penalty = emi.penalty_amount
        emi.penalty_amount = Decimal('0')
        emi.updated_at = datetime.utcnow()
        
        # Create waiver record
        payment = LoanPayment(
            loan_id=emi.loan_id,
            emi_id=emi.id,
            amount=Decimal('0'),
            payment_mode="penalty_waiver",
            payment_reference=f"WAIVER-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
            status="completed",
            notes=f"Penalty of ₹{old_penalty} waived by {waived_by}. Reason: {reason}"
        )
        
        self.db.add(payment)
        self.db.commit()
        self.db.refresh(emi)
        
        logger.info(f"Penalty waived for EMI {emi_id} by {waived_by}")
        return emi
    
    # ========================================================================
    # Reminders & Notifications
    # ========================================================================
    
    def send_payment_reminders(self) -> Dict[str, int]:
        """
        Send payment reminders based on schedule
        
        Returns:
            Statistics dict
        """
        today = datetime.utcnow()
        stats = {"sent": 0, "errors": 0}
        
        # Pre-due reminders
        for days_before in self.REMINDER_SCHEDULE['before_due']:
            target_date = today + timedelta(days=days_before)
            emis = self.db.query(EMI).filter(
                and_(
                    EMI.status == "pending",
                    func.date(EMI.due_date) == target_date.date()
                )
            ).all()
            
            for emi in emis:
                try:
                    self._send_upcoming_reminder(emi, days_before)
                    stats["sent"] += 1
                except Exception as e:
                    logger.error(f"Failed to send reminder for EMI {emi.id}: {e}")
                    stats["errors"] += 1
        
        # Post-due reminders
        for days_after in self.REMINDER_SCHEDULE['after_due']:
            target_date = today - timedelta(days=days_after)
            emis = self.db.query(EMI).filter(
                and_(
                    EMI.status.in_(["overdue", "partial"]),
                    func.date(EMI.due_date) == target_date.date(),
                    or_(
                        EMI.reminder_sent_at < today - timedelta(days=1),
                        EMI.reminder_sent_at.is_(None)
                    )
                )
            ).all()
            
            for emi in emis:
                try:
                    self._send_overdue_reminder(emi, days_after)
                    emi.reminder_sent = True
                    emi.reminder_sent_at = today
                    stats["sent"] += 1
                except Exception as e:
                    logger.error(f"Failed to send overdue reminder for EMI {emi.id}: {e}")
                    stats["errors"] += 1
        
        self.db.commit()
        logger.info(f"Sent {stats['sent']} payment reminders")
        return stats
    
    def _send_upcoming_reminder(self, emi: EMI, days_before: int):
        """Send upcoming payment reminder"""
        loan = self.db.query(Loan).filter(Loan.id == emi.loan_id).first()
        user = self.db.query(User).filter(User.id == loan.user_id).first()
        
        title = f"EMI Due in {days_before} Day{'s' if days_before > 1 else ''}"
        message = (
            f"Dear {user.full_name or 'Customer'},\n\n"
            f"Your EMI of ₹{emi.amount} is due on {emi.due_date.strftime('%d-%b-%Y')}.\n"
            f"Please ensure sufficient balance for auto-debit or make manual payment.\n\n"
            f"Loan: {loan.application_number}\n"
            f"EMI Number: {emi.emi_number}/{loan.term_months}"
        )
        
        self.notification.send_notification(
            user_id=user.id,
            title=title,
            message=message,
            type="payment_reminder",
            channels=["email", "sms", "push"]
        )
    
    def _send_overdue_reminder(self, emi: EMI, days_overdue: int):
        """Send overdue payment reminder"""
        loan = self.db.query(Loan).filter(Loan.id == emi.loan_id).first()
        user = self.db.query(User).filter(User.id == loan.user_id).first()
        
        total_due = emi.amount + emi.penalty_amount
        
        title = f"Overdue EMI - {days_overdue} Day{'s' if days_overdue > 1 else ''}"
        message = (
            f"Dear {user.full_name or 'Customer'},\n\n"
            f"Your EMI of ₹{emi.amount} is overdue by {days_overdue} day{'s' if days_overdue > 1 else ''}.\n"
            f"Penalty accrued: ₹{emi.penalty_amount}\n"
            f"Total Amount Due: ₹{total_due}\n\n"
            f"Please make the payment immediately to avoid further penalties.\n"
            f"Loan: {loan.application_number}"
        )
        
        self.notification.send_notification(
            user_id=user.id,
            title=title,
            message=message,
            type="overdue_reminder",
            channels=["email", "sms"]
        )
    
    def _send_payment_confirmation(self, emi: EMI, payment: LoanPayment):
        """Send payment confirmation"""
        loan = self.db.query(Loan).filter(Loan.id == emi.loan_id).first()
        user = self.db.query(User).filter(User.id == loan.user_id).first()
        
        self.notification.send_notification(
            user_id=user.id,
            title="EMI Payment Received",
            message=(
                f"Dear {user.full_name or 'Customer'},\n\n"
                f"We have received your EMI payment.\n\n"
                f"Amount: ₹{payment.amount}\n"
                f"EMI Number: {emi.emi_number}\n"
                f"Transaction ID: {payment.payment_reference}\n"
                f"Date: {payment.payment_date.strftime('%d-%b-%Y')}\n\n"
                f"Thank you for your payment!"
            ),
            type="payment_confirmation",
            channels=["email", "push"]
        )
    
    def _send_overdue_notification(self, emi: EMI):
        """Send first overdue notification"""
        loan = self.db.query(Loan).filter(Loan.id == emi.loan_id).first()
        user = self.db.query(User).filter(User.id == loan.user_id).first()
        
        self.notification.send_notification(
            user_id=user.id,
            title="EMI Overdue - Immediate Action Required",
            message=(
                f"Dear {user.full_name or 'Customer'},\n\n"
                f"Your EMI of ₹{emi.amount} is now overdue.\n"
                f"Due Date: {emi.due_date.strftime('%d-%b-%Y')}\n\n"
                f"Please make the payment immediately to avoid penalties.\n"
                f"After {self.PENALTY_GRACE_PERIOD_DAYS} days, penalties will be applied."
            ),
            type="overdue_alert",
            channels=["email", "sms", "push"]
        )
    
    # ========================================================================
    # Loan Status Management
    # ========================================================================
    
    def _update_loan_status(self, loan_id: int):
        """Update loan status based on EMI payments"""
        loan = self.db.query(Loan).filter(Loan.id == loan_id).first()
        if not loan:
            return
        
        total_emis = self.db.query(EMI).filter(EMI.loan_id == loan_id).count()
        paid_emis = self.db.query(EMI).filter(
            and_(EMI.loan_id == loan_id, EMI.status == "paid")
        ).count()
        
        if paid_emis == total_emis and total_emis > 0:
            loan.status = LoanStatus.CLOSED
            loan.updated_at = datetime.utcnow()
            self.db.commit()
            logger.info(f"Loan {loan_id} marked as CLOSED")
    
    # ========================================================================
    # Analytics & Reports
    # ========================================================================
    
    def get_emi_analytics(self, user_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Get EMI analytics
        
        Args:
            user_id: Optional user filter
            
        Returns:
            Analytics data
        """
        query = self.db.query(EMI)
        
        if user_id:
            query = query.join(Loan).filter(Loan.user_id == user_id)
        
        # Status distribution
        status_counts = self.db.query(
            EMI.status,
            func.count(EMI.id).label('count')
        ).group_by(EMI.status).all()
        
        # Total amounts
        total_pending = self.db.query(func.sum(EMI.amount)).filter(
            EMI.status.in_(["pending", "overdue"])
        ).scalar() or 0
        
        total_paid = self.db.query(func.sum(EMI.amount)).filter(
            EMI.status == "paid"
        ).scalar() or 0
        
        total_penalty = self.db.query(func.sum(EMI.penalty_amount)).scalar() or 0
        
        # Overdue stats
        overdue_count = self.db.query(EMI).filter(
            EMI.status == "overdue"
        ).count()
        
        overdue_amount = self.db.query(func.sum(EMI.amount)).filter(
            EMI.status == "overdue"
        ).scalar() or 0
        
        return {
            "status_distribution": {s.status: s.count for s in status_counts},
            "total_pending": float(total_pending),
            "total_paid": float(total_paid),
            "total_penalty": float(total_penalty),
            "overdue": {
                "count": overdue_count,
                "amount": float(overdue_amount)
            }
        }
    
    def get_upcoming_emis(self, user_id: int, days: int = 30) -> List[EMI]:
        """Get upcoming EMIs for a user"""
        today = datetime.utcnow()
        end_date = today + timedelta(days=days)
        
        emis = self.db.query(EMI).join(Loan).filter(
            and_(
                Loan.user_id == user_id,
                EMI.status == "pending",
                EMI.due_date >= today,
                EMI.due_date <= end_date
            )
        ).order_by(EMI.due_date).all()
        
        return emis
    
    def get_overdue_emis(self, user_id: Optional[int] = None) -> List[EMI]:
        """Get overdue EMIs"""
        query = self.db.query(EMI).filter(EMI.status == "overdue")
        
        if user_id:
            query = query.join(Loan).filter(Loan.user_id == user_id)
        
        return query.order_by(EMI.due_date).all()


# Factory function
def get_emi_automation_service(db: Session) -> EMIAutomationService:
    """Get EMI automation service instance"""
    return EMIAutomationService(db)
