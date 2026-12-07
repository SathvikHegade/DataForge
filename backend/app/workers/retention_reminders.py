import logging
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Callable, Optional

from sqlalchemy.orm import Session

from app.core.celery_app import celery_app
from app.core.email import send_dataset_inactivity_reminder
from app.config import settings
from app.database import SessionLocal
from app.models.dataset import Dataset
from app.models.user import User

logger = logging.getLogger(__name__)


def send_due_dataset_reminders(
    db: Session,
    now: Optional[datetime] = None,
    send_email: Callable[[str, int], None] = send_dataset_inactivity_reminder,
) -> int:
    current_time = now or datetime.now(timezone.utc)
    cutoff = current_time - timedelta(days=3)
    due_datasets = (
        db.query(Dataset, User.email)
        .join(User, Dataset.user_id == User.id)
        .filter(
            Dataset.last_accessed_at.isnot(None),
            Dataset.last_accessed_at <= cutoff,
            Dataset.retention_reminded_at.is_(None),
        )
        .all()
    )

    datasets_by_email = defaultdict(list)
    for dataset, email in due_datasets:
        datasets_by_email[email].append(dataset)

    sent_count = 0
    for email, datasets in datasets_by_email.items():
        try:
            send_email(email, len(datasets))
        except Exception:
            logger.exception("Could not send dataset inactivity reminder for user %s", datasets[0].user_id)
            continue

        dataset_ids = [dataset.id for dataset in datasets]
        (
            db.query(Dataset)
            .filter(
                Dataset.id.in_(dataset_ids),
                Dataset.last_accessed_at <= cutoff,
                Dataset.retention_reminded_at.is_(None),
            )
            .update(
                {Dataset.retention_reminded_at: current_time},
                synchronize_session=False,
            )
        )
        db.commit()
        sent_count += 1

    return sent_count


@celery_app.task(name="app.workers.retention_reminders.send_due_dataset_reminders")
def send_due_dataset_reminders_task() -> int:
    if not settings.SMTP_HOST or not settings.SMTP_FROM_EMAIL:
        logger.warning("Dataset inactivity reminders are disabled: configure SMTP_HOST and SMTP_FROM_EMAIL.")
        return 0
    with SessionLocal() as db:
        return send_due_dataset_reminders(db)


if __name__ == "__main__":
    with SessionLocal() as session:
        print(f"Sent {send_due_dataset_reminders(session)} inactivity reminder email(s).")
