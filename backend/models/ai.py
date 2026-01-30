import uuid
from sqlalchemy import Column, TIMESTAMP, ForeignKey, Float, Integer, JSON, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from database import Base


class AIPrioritization(Base):
    __tablename__ = "ai_prioritizations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    team_id = Column(UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"))
    generated_at = Column(TIMESTAMP, server_default=func.now())
    model_version = Column(String)
    reasoning = Column(JSON)

    scores = relationship("AITaskScore", back_populates="prioritization")


class AITaskScore(Base):
    __tablename__ = "ai_task_scores"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    prioritization_id = Column(
        UUID(as_uuid=True),
        ForeignKey("ai_prioritizations.id", ondelete="CASCADE")
    )
    task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.id", ondelete="CASCADE"))
    score = Column(Float, nullable=False)
    rank = Column(Integer, nullable=False)

    prioritization = relationship("AIPrioritization", back_populates="scores")
