from datetime import datetime, timedelta, timezone

import app.models
from app.database import Base
from app.models.dataset import Dataset
from app.models.user import User
from app.api.deps import get_user_dataset
from app.workers.retention_reminders import send_due_dataset_reminders
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


def _session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


def _dataset(user_id: str, dataset_id: str, last_accessed_at: datetime) -> Dataset:
    return Dataset(
        id=dataset_id,
        user_id=user_id,
        name=dataset_id,
        original_filename=f"{dataset_id}.csv",
        format="csv",
        file_size_bytes=10,
        created_at=last_accessed_at,
        updated_at=last_accessed_at,
        last_accessed_at=last_accessed_at,
    )


def test_sends_one_reminder_for_inactive_datasets_and_keeps_data():
    db = _session()
    now = datetime.now(timezone.utc)
    user = User(id="user-1", email="owner@example.com", hashed_password="hash")
    stale = _dataset(user.id, "stale", now - timedelta(days=4))
    recent = _dataset(user.id, "recent", now - timedelta(days=1))
    db.add_all([user, stale, recent])
    db.commit()
    sent = []

    count = send_due_dataset_reminders(
        db,
        now=now,
        send_email=lambda email, dataset_count: sent.append((email, dataset_count)),
    )

    assert count == 1
    assert sent == [("owner@example.com", 1)]
    assert db.query(Dataset).count() == 2
    assert db.query(Dataset).filter_by(id="stale").one().retention_reminded_at is not None
    assert db.query(Dataset).filter_by(id="recent").one().retention_reminded_at is None

    assert send_due_dataset_reminders(db, now=now, send_email=lambda *_: sent.append("duplicate")) == 0
    assert len(sent) == 1
    db.close()


def test_failed_email_does_not_mark_dataset_as_reminded():
    db = _session()
    now = datetime.now(timezone.utc)
    user = User(id="user-2", email="owner@example.com", hashed_password="hash")
    db.add(user)
    db.add(_dataset(user.id, "stale", now - timedelta(days=4)))
    db.commit()

    def fail_to_send(*_):
        raise RuntimeError("SMTP unavailable")

    assert send_due_dataset_reminders(db, now=now, send_email=fail_to_send) == 0
    assert db.query(Dataset).one().retention_reminded_at is None
    db.close()


def test_accessing_dataset_clears_reminder_and_resets_activity():
    db = _session()
    now = datetime.now(timezone.utc)
    user = User(id="user-3", email="owner@example.com", hashed_password="hash")
    dataset = _dataset(user.id, "stale", now - timedelta(days=4))
    dataset.retention_reminded_at = now - timedelta(hours=1)
    db.add_all([user, dataset])
    db.commit()

    accessed = get_user_dataset(dataset.id, db, user)

    assert accessed.retention_reminded_at is None
    last_accessed_at = accessed.last_accessed_at
    if last_accessed_at.tzinfo is None:
        last_accessed_at = last_accessed_at.replace(tzinfo=timezone.utc)
    assert last_accessed_at > now - timedelta(minutes=1)
    db.close()
