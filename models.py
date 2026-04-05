from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, Float
from datetime import datetime
from database import Base

class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    company = Column(String, nullable=False)
    location = Column(String, nullable=True)
    salary = Column(String, nullable=True)
    salary_min = Column(Float, nullable=True)
    salary_max = Column(Float, nullable=True)
    description = Column(Text, nullable=True)
    url = Column(String, nullable=False)
    source = Column(String, nullable=False)
    experience_level = Column(String, nullable=True, default="Mid-Level")
    language_requirement = Column(String, nullable=True, default="Japanese (preferred)")
    posted_date = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

class Favorite(Base):
    __tablename__ = "favorites"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, nullable=False)
    user_id = Column(String, default="default_user")
    saved_at = Column(DateTime, default=datetime.utcnow)