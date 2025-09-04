from .database import Base
from sqlalchemy import Column, String, Integer, Boolean, ForeignKey, DateTime, Date
from sqlalchemy.orm import relationship
from datetime import datetime

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, index=True, unique=True)
    hashed_password = Column(String, nullable=False)
    time_registration = Column(DateTime, default=datetime.utcnow)
    activities = relationship('Activity', back_populates='user')


class Activity(Base):
    __tablename__ = 'activities'
    id = Column(Integer, primary_key=True, index=True)
    type_activity = Column(String, nullable=False)
    activity_time_goal = Column(Integer, nullable=False)
    owner_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    user = relationship('User', back_populates='activities')
    test_sessions = relationship('TestSession', back_populates='activity')
    sessions = relationship('SessionDay', back_populates='activity')

class SessionDay(Base):
    __tablename__ = 'sessions'
    id = Column(Integer, primary_key=True, index=True)
    day = Column(Date, default=lambda: datetime.utcnow().date())
    goal_time = Column(Integer, nullable=False)
    count_session = Column(Integer, nullable=False)
    session_duration = Column(Integer, nullable=False)
    total_duration_day = Column(Integer, nullable=False)
    progress_time = Column(Integer, nullable=False)
    progress_sessions = Column(Integer, nullable=False)
    activity_id = Column(Integer, ForeignKey('activities.id'), nullable=False)
    activity = relationship('Activity', back_populates='sessions')



class TestSession(Base):
    __tablename__ = 'test_session'
    id = Column(Integer, primary_key=True, index=True)
    duration = Column(Integer, nullable=False)
    start_session = Column(DateTime)
    stop_session = Column(DateTime)
    time_left = Column(Integer, default=None)
    used_paused = Column(Boolean, nullable=False)
    is_ongoing = Column(Boolean, default=False)
    is_done = Column(Boolean, nullable=False)
    activity_id = Column(Integer, ForeignKey('activities.id'), nullable=False)
    activity = relationship('Activity', back_populates='test_sessions')