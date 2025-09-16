from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, JSON, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

Base = declarative_base()

class Job(Base):
    __tablename__ = 'jobs'
    
    id = Column(Integer, primary_key=True)
    company = Column(String(200))
    title = Column(String(200))
    description = Column(Text)
    url = Column(String(500))
    location = Column(String(200))
    salary_range = Column(String(100))
    posted_date = Column(DateTime)
    scraped_date = Column(DateTime, default=datetime.utcnow)
    source = Column(String(50))  # LinkedIn, Indeed, etc.
    match_score = Column(Float)
    skills_required = Column(JSON)
    skills_matched = Column(JSON)
    skills_missing = Column(JSON)
    
class Application(Base):
    __tablename__ = 'applications'
    
    id = Column(Integer, primary_key=True)
    job_id = Column(Integer)
    company = Column(String(200))
    position = Column(String(200))
    date_applied = Column(DateTime, default=datetime.utcnow)
    status = Column(String(50))  # applied, interview, rejected, offer
    resume_version = Column(String(100))
    cover_letter_version = Column(String(100))
    contact_person = Column(String(200))
    contact_email = Column(String(200))
    follow_up_dates = Column(JSON)
    interview_notes = Column(Text)
    salary_offered = Column(Integer)
    response_received = Column(Boolean, default=False)
    
class Interaction(Base):
    __tablename__ = 'interactions'
    
    id = Column(Integer, primary_key=True)
    application_id = Column(Integer)
    company = Column(String(200))
    person_name = Column(String(200))
    person_title = Column(String(200))
    interaction_date = Column(DateTime, default=datetime.utcnow)
    interaction_type = Column(String(50))  # email, linkedin, phone
    notes = Column(Text)
    follow_up_required = Column(Boolean)
    sentiment = Column(String(20))  # positive, neutral, negative

# Create database
engine = create_engine('sqlite:///job_hunt.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)