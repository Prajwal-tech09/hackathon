from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from .database import Base

class Run(Base):
    """Database model for pipeline runs"""
    __tablename__ = "runs"
    
    id = Column(Integer, primary_key=True, index=True)
    repo_url = Column(String, nullable=False, index=True)
    branch_name = Column(String, nullable=False)
    iterations = Column(Integer, default=0)
    final_score = Column(Float, default=0.0)
    status = Column(String, default="PENDING")  # PENDING, RUNNING, PASSED, FAILED
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
