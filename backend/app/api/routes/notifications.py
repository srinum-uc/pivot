from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.core.database import get_db
from app.models.notification import Notification, RecipientType

router = APIRouter()


@router.get("/{recipient_id}")
async def get_notifications(
    recipient_id: int,
    type: str = "employee",
    db: AsyncSession = Depends(get_db),
):
    """Fetch notifications for an employee or HR (unread first)."""
    recipient_type = RecipientType.hr if type == "hr" else RecipientType.employee
    result = await db.execute(
        select(Notification)
        .where(
            Notification.recipient_id == recipient_id,
            Notification.recipient_type == recipient_type,
        )
        .order_by(Notification.is_read.asc(), Notification.created_at.desc())
        .limit(50)
    )
    notifications = result.scalars().all()
    return [
        {
            "id": n.id,
            "job_id": n.job_id,
            "message": n.message,
            "is_read": n.is_read,
            "created_at": n.created_at,
        }
        for n in notifications
    ]


@router.patch("/{notification_id}/read")
async def mark_as_read(notification_id: int, db: AsyncSession = Depends(get_db)):
    await db.execute(
        update(Notification)
        .where(Notification.id == notification_id)
        .values(is_read=True)
    )
    await db.commit()
    return {"message": "Marked as read"}
