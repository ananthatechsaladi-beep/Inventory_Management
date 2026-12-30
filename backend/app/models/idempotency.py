from app.extensions import db
from datetime import datetime, timezone


class IdempotencyKey(db.Model):
    __tablename__ = "idempotency_keys"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    key = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    request_hash = db.Column(
        db.String(64),
        nullable=False
    )

    response_data = db.Column(
        db.JSON,
        nullable=True
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="PROCESSING"
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )