"""
Background Tasks for Finova

Scheduled tasks for:
- EMI overdue detection
- Payment reminders
- Auto-debit processing
- Analytics aggregation

Note: For production, use Celery with Redis/RabbitMQ
For now, FastAPI background tasks are used.
"""
from datetime import datetime, timedelta
from typing import Dict, Any
import logging

from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.services.emi_automation import EMIAutomationService, get_emi_automation_service

logger = logging.getLogger(__name__)


def run_daily_emi_tasks() -> Dict[str, Any]:
    """
    Run daily EMI automation tasks
    
    This should be scheduled to run once daily (preferably early morning)
    """
    logger.info("Starting daily EMI automation tasks")
    
    db = SessionLocal()
    try:
        service = get_emi_automation_service(db)
        results = {}
        
        # 1. Update overdue status and calculate penalties
        logger.info("Updating overdue status...")
        overdue_stats = service.update_overdue_status()
        results["overdue_update"] = overdue_stats
        
        # 2. Send payment reminders
        logger.info("Sending payment reminders...")
        reminder_stats = service.send_payment_reminders()
        results["reminders"] = reminder_stats
        
        # 3. Log completion
        logger.info("Daily EMI tasks completed successfully")
        results["completed_at"] = datetime.utcnow().isoformat()
        
        return results
        
    except Exception as e:
        logger.error(f"Daily EMI tasks failed: {e}")
        return {"error": str(e)}
        
    finally:
        db.close()


def run_auto_debit_batch() -> Dict[str, Any]:
    """
    Run auto-debit batch processing
    
    This should be scheduled to run on EMI due dates
    (Typically runs early morning on due date)
    """
    logger.info("Starting auto-debit batch processing")
    
    db = SessionLocal()
    try:
        from app.models.loan import EMI
        from sqlalchemy import func
        
        today = datetime.utcnow().date()
        
        # Get EMIs due today that are still pending
        emis_due_today = db.query(EMI).filter(
            func.date(EMI.due_date) == today,
            EMI.status == "pending"
        ).all()
        
        service = get_emi_automation_service(db)
        
        results = {
            "total": len(emis_due_today),
            "successful": 0,
            "failed": 0,
            "details": []
        }
        
        for emi in emis_due_today:
            try:
                success, payment = service.process_auto_debit(emi.id)
                
                if success:
                    results["successful"] += 1
                    results["details"].append({
                        "emi_id": emi.id,
                        "status": "success",
                        "transaction_id": payment.payment_reference if payment else None
                    })
                else:
                    results["failed"] += 1
                    results["details"].append({
                        "emi_id": emi.id,
                        "status": "failed"
                    })
                    
            except Exception as e:
                logger.error(f"Auto-debit failed for EMI {emi.id}: {e}")
                results["failed"] += 1
                results["details"].append({
                    "emi_id": emi.id,
                    "status": "error",
                    "error": str(e)
                })
        
        logger.info(f"Auto-debit batch completed: {results['successful']}/{results['total']} successful")
        return results
        
    except Exception as e:
        logger.error(f"Auto-debit batch failed: {e}")
        return {"error": str(e)}
        
    finally:
        db.close()


def generate_monthly_report() -> Dict[str, Any]:
    """
    Generate monthly EMI collection report
    
    Scheduled to run on the 1st of every month
    """
    logger.info("Generating monthly EMI report")
    
    db = SessionLocal()
    try:
        from app.models.loan import LoanPayment, EMI
        from sqlalchemy import func
        
        # Last month stats
        today = datetime.utcnow()
        month_start = today.replace(day=1) - timedelta(days=1)
        month_start = month_start.replace(day=1)
        month_end = today.replace(day=1) - timedelta(days=1)
        
        # Total collections
        total_collections = db.query(func.sum(LoanPayment.amount)).filter(
            LoanPayment.payment_date >= month_start,
            LoanPayment.payment_date <= month_end
        ).scalar() or 0
        
        # Total payments count
        payments_count = db.query(LoanPayment).filter(
            LoanPayment.payment_date >= month_start,
            LoanPayment.payment_date <= month_end
        ).count()
        
        # Overdue EMIs at month end
        overdue_count = db.query(EMI).filter(
            EMI.status == "overdue"
        ).count()
        
        # Penalties collected
        penalties_collected = db.query(func.sum(EMI.penalty_amount)).filter(
            EMI.paid_date >= month_start,
            EMI.paid_date <= month_end
        ).scalar() or 0
        
        report = {
            "period": f"{month_start.strftime('%Y-%m')}",
            "total_collections": float(total_collections),
            "payments_count": payments_count,
            "penalties_collected": float(penalties_collected),
            "overdue_emis": overdue_count,
            "generated_at": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Monthly report generated for {report['period']}")
        return report
        
    except Exception as e:
        logger.error(f"Monthly report generation failed: {e}")
        return {"error": str(e)}
        
    finally:
        db.close()


def cleanup_old_notifications(days: int = 30) -> Dict[str, Any]:
    """
    Clean up old notification logs
    
    Maintenance task to prevent log bloat
    """
    # In production, this would clean up database records
    # For now, just log the action
    logger.info(f"Cleaning up notifications older than {days} days")
    return {"cleaned": True, "days_threshold": days}


# Task schedule configuration (for reference)
# In production, use Celery beat or APScheduler
TASK_SCHEDULE = {
    "daily_emi_tasks": {
        "schedule": "0 6 * * *",  # 6 AM daily
        "function": run_daily_emi_tasks
    },
    "auto_debit_batch": {
        "schedule": "0 8 * * *",  # 8 AM daily (after NACH batch processing)
        "function": run_auto_debit_batch
    },
    "monthly_report": {
        "schedule": "0 9 1 * *",  # 9 AM on 1st of every month
        "function": generate_monthly_report
    },
    "cleanup_notifications": {
        "schedule": "0 2 * * 0",  # 2 AM every Sunday
        "function": cleanup_old_notifications
    }
}
