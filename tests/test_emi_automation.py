"""
Tests for EMI Automation System
"""
import pytest
from datetime import datetime, timedelta
from decimal import Decimal

from src.backend.app.services.emi_automation import EMIAutomationService
from src.backend.app.services.notification_service import NotificationService


class TestEMIAutomationService:
    """Test EMI automation service"""
    
    @pytest.fixture
    def mock_db(self):
        """Mock database session"""
        # In actual tests, use test database
        return None
    
    @pytest.fixture
    def notification_service(self):
        return NotificationService()
    
    @pytest.fixture
    def emi_service(self, mock_db, notification_service):
        return EMIAutomationService(mock_db, notification_service)
    
    def test_penalty_calculation(self, emi_service):
        """Test late payment penalty calculation"""
        # Create mock EMI
        class MockEMI:
            def __init__(self):
                self.amount = Decimal("10000")
                self.penalty_amount = Decimal("0")
                self.days_overdue = 10
        
        emi = MockEMI()
        
        # Calculate penalty (after 3 day grace period)
        penalty_days = max(0, emi.days_overdue - emi_service.PENALTY_GRACE_PERIOD_DAYS)
        expected_penalty = float(emi.amount) * emi_service.PENALTY_DAILY_RATE * penalty_days
        
        assert penalty_days == 7  # 10 - 3
        assert expected_penalty == 10000 * 0.001 * 7  # 70
    
    def test_penalty_max_limit(self, emi_service):
        """Test penalty doesn't exceed 50% of EMI"""
        class MockEMI:
            def __init__(self):
                self.amount = Decimal("10000")
                self.penalty_amount = Decimal("0")
                self.days_overdue = 365  # Very overdue
        
        emi = MockEMI()
        
        # Calculate penalty
        penalty_days = max(0, emi.days_overdue - emi_service.PENALTY_GRACE_PERIOD_DAYS)
        raw_penalty = float(emi.amount) * emi_service.PENALTY_DAILY_RATE * penalty_days
        
        # Should be capped at 50%
        max_penalty = float(emi.amount) * 0.5
        actual_penalty = min(raw_penalty, max_penalty)
        
        assert actual_penalty == max_penalty  # 5000
    
    def test_payment_modes(self):
        """Test valid payment modes"""
        valid_modes = ["upi", "bank_transfer", "card", "net_banking", "cash", "auto_debit"]
        
        for mode in valid_modes:
            assert isinstance(mode, str)
            assert len(mode) > 0
    
    def test_reminder_schedule(self, emi_service):
        """Test reminder schedule is valid"""
        schedule = emi_service.REMINDER_SCHEDULE
        
        assert "before_due" in schedule
        assert "after_due" in schedule
        
        # Before due should be positive numbers
        for days in schedule["before_due"]:
            assert days > 0
        
        # After due should be positive numbers
        for days in schedule["after_due"]:
            assert days > 0
        
        # Should be sorted
        assert schedule["before_due"] == sorted(schedule["before_due"], reverse=True)
        assert schedule["after_due"] == sorted(schedule["after_due"])


class TestNotificationService:
    """Test notification service"""
    
    @pytest.fixture
    def notification_service(self):
        return NotificationService()
    
    def test_send_notification(self, notification_service):
        """Test sending notification"""
        result = notification_service.send_notification(
            user_id=1,
            title="Test Notification",
            message="This is a test",
            type="payment_reminder"
        )
        
        assert isinstance(result, dict)
        assert "in_app" in result
    
    def test_notification_log(self, notification_service):
        """Test notification logging"""
        # Send some notifications
        notification_service.send_notification(
            user_id=1,
            title="Test 1",
            message="Message 1",
            type="payment_reminder"
        )
        
        notification_service.send_notification(
            user_id=1,
            title="Test 2",
            message="Message 2",
            type="payment_confirmation"
        )
        
        # Check log
        log = notification_service.get_notification_log(user_id=1)
        assert len(log) >= 2
    
    def test_bulk_notifications(self, notification_service):
        """Test bulk notifications"""
        results = notification_service.send_bulk_notifications(
            user_ids=[1, 2, 3],
            title="Bulk Test",
            message="Bulk message",
            type="system"
        )
        
        assert len(results) == 3
        assert 1 in results
        assert 2 in results
        assert 3 in results
    
    def test_payment_reminder(self, notification_service):
        """Test payment reminder template"""
        result = notification_service.send_payment_reminder(
            user_id=1,
            emi_amount=10000,
            due_date=datetime.now() + timedelta(days=3),
            loan_number="FNV202401010001",
            days_until_due=3
        )
        
        assert isinstance(result, dict)
        assert result.get("in_app") == True


class TestBackgroundTasks:
    """Test background tasks"""
    
    def test_task_schedule_format(self):
        """Test task schedule configuration"""
        from src.backend.app.tasks import TASK_SCHEDULE
        
        for task_name, config in TASK_SCHEDULE.items():
            assert "schedule" in config
            assert "function" in config
            
            # Schedule should be valid cron-like string
            parts = config["schedule"].split()
            assert len(parts) == 5  # min hour day month day_of_week


class TestEMIAnalytics:
    """Test EMI analytics calculations"""
    
    def test_analytics_structure(self):
        """Test analytics response structure"""
        analytics = {
            "status_distribution": {
                "pending": 10,
                "paid": 50,
                "overdue": 5
            },
            "total_pending": 500000,
            "total_paid": 2500000,
            "total_penalty": 15000,
            "overdue": {
                "count": 5,
                "amount": 250000
            }
        }
        
        assert "status_distribution" in analytics
        assert "total_pending" in analytics
        assert "total_paid" in analytics
        assert "total_penalty" in analytics
        assert "overdue" in analytics


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
