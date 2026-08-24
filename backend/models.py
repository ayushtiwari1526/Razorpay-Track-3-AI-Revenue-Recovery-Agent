from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from datetime import datetime

from backend.database import Base


class Payment(Base):

    __tablename__ = "payments"


    id = Column(Integer, primary_key=True, index=True)

    payment_id = Column(String, unique=True, index=True)

    webhook_event_id = Column(String, unique=True, nullable=True, index=True)

    amount = Column(Float)

    payment_method = Column(String)

    failure_reason = Column(String)

    recovery_probability = Column(Float)

    prediction = Column(String)

    ai_action = Column(String)

    ai_confidence = Column(Float)

    ai_reason = Column(String)

    final_action = Column(String)

    policy_allowed = Column(Boolean)

    policy_reason = Column(String)

    payment_link_id = Column(String, nullable=True)

    payment_link = Column(String, nullable=True)

    status = Column(String, default="FAILED")

    recovered_amount = Column(Float, default=0)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    recovered_at = Column(
        DateTime,
        nullable=True
    )