from sqlalchemy.ext.asyncio import AsyncSession
from app.models.notification import Notification, RecipientType

# HR recipient_id convention: use job_id as recipient_id with type="hr"
# so HR can fetch notifications by job_id


async def notify_employee(db: AsyncSession, employee_id: int, job_id: int, message: str) -> Notification:
    n = Notification(
        recipient_id=employee_id,
        recipient_type=RecipientType.employee,
        job_id=job_id,
        message=message,
    )
    db.add(n)
    await db.commit()
    await db.refresh(n)
    return n


async def notify_hr(db: AsyncSession, job_id: int, message: str) -> Notification:
    n = Notification(
        recipient_id=job_id,  # HR notifications keyed by job_id
        recipient_type=RecipientType.hr,
        job_id=job_id,
        message=message,
    )
    db.add(n)
    await db.commit()
    await db.refresh(n)
    return n


async def create_notification(
    db: AsyncSession,
    recipient_id: int,
    recipient_type: RecipientType,
    job_id: int | None,
    message: str,
) -> Notification:
    n = Notification(
        recipient_id=recipient_id,
        recipient_type=recipient_type,
        job_id=job_id,
        message=message,
    )
    db.add(n)
    await db.commit()
    await db.refresh(n)
    return n
